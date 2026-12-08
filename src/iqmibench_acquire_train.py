"""IQ-MIBench acquisition-first integrated pipeline (public research metadata and eligible datasets).
This script never touches locked MMM-Trend workbook/holdout.
"""
import argparse,csv,datetime,hashlib,json,os,sys,time,traceback
from pathlib import Path
from collections import Counter

def stamp(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def savej(path,data):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False,default=str),encoding='utf-8');tmp.replace(path)
def writecsv(path,rows):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 if not rows:return
 fields=list(dict.fromkeys(k for row in rows for k in row))
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def log(x):print('['+datetime.datetime.now().strftime('%H:%M:%S')+'] '+str(x),flush=True)
SOURCES={
 'multi3hate':{'repo':'MinhDucBui/Multi3Hate','category':'indic_multilingual_harmful_memes','license':'cc-by-nc-nd-4.0','download':'small_parquet','limit_mb':150,'source_url':'https://huggingface.co/datasets/MinhDucBui/Multi3Hate'},
 'disinfomm':{'repo':'Syokan/DisinfoMM','category':'multilingual_misinformation_evidence_metadata','license':'source_terms_and_third_party_required','download':'metadata_only','limit_mb':25,'source_url':'https://huggingface.co/datasets/Syokan/DisinfoMM'},
 'openfake':{'repo':'ComplexDataLab/OpenFake','category':'real_vs_synthetic_image_detection','license':'cc-by-sa-with_subset_restrictions','download':'metadata_only','limit_mb':10,'source_url':'https://huggingface.co/datasets/ComplexDataLab/OpenFake'},
 'fakeddit':{'repo':None,'category':'source_defined_multimodal_misinformation','license':'upstream_usage_and_media_terms','download':'no','source_url':'https://github.com/entitize/Fakeddit'},
 'faceforensics':{'repo':None,'category':'face_manipulation_detection','license':'provider_permission_required','download':'no','source_url':'https://github.com/ondyari/FaceForensics'}
}

def hf_inventory(repo):
 from huggingface_hub import HfApi
 api=HfApi(); info=api.dataset_info(repo,files_metadata=True)
 items=[]
 for obj in api.list_repo_tree(repo,repo_type='dataset',recursive=True):
  if hasattr(obj,'size'):
   items.append({'path':obj.path,'size':obj.size,'type':'file'})
 return {'sha':getattr(info,'sha',None),'private':getattr(info,'private',None),'gated':getattr(info,'gated',None),'files':items}

def acquire(source_id, cfg, base, enabled):
 out=base/'datasets'/source_id;out.mkdir(parents=True,exist_ok=True)
 record={'source':source_id,'source_url':cfg['source_url'],'repo':cfg['repo'],'mode':cfg['download'],'state':'NOT_ATTEMPTED','downloaded':[],'errors':[]}
 if not cfg['repo']:
  record['state']='PROVIDER_ACCESS_REQUIRED';return record
 if source_id=='openfake':
  # A multi-terabyte repository: avoid expensive full recursive listing.
  try:
   from huggingface_hub import hf_hub_download
   p=Path(hf_hub_download(repo_id=cfg['repo'],filename='README.md',repo_type='dataset',local_dir=str(out)))
   record['downloaded'].append({'file':'README.md','bytes':p.stat().st_size,'sha256':sha(p)})
   record['state']='README_ONLY_HUGE_MEDIA_NOT_DOWNLOADED'
  except Exception as e:
   record['state']='NETWORK_OR_PROVIDER_ERROR';record['errors'].append(str(e)[:400])
  return record
 try:
  inv=hf_inventory(cfg['repo']); savej(base/'inventories'/f'{source_id}.json',inv)
  record['revision_sha']=inv['sha'];record['file_count']=len(inv['files']);record['gated']=inv['gated']
  if inv['gated'] or inv['private']:
   record['state']='ACCESS_RESTRICTED';return record
  if not enabled:
   record['state']='DISCOVERY_ONLY';return record
  if cfg['download']=='no':
   record['state']='NOT_PERMITTED_AUTOMATICALLY';return record
  # Collect original README + first-party structured metadata only.
  allow_ext=('.md','.txt','.csv','.json','.jsonl','.parquet')
  selected=[];limit=int(cfg['limit_mb']*1024*1024); used=0
  files=sorted(inv['files'],key=lambda o:(not o['path'].lower().endswith(('readme.md','data_license.md','third_party.md')),o['path']))
  for it in files:
   p=it['path'];sz=it.get('size')
   if not isinstance(sz,int) or sz<0 or sz>limit or not p.lower().endswith(allow_ext):continue
   if cfg['download']=='metadata_only':
    if p.lower().endswith('.parquet') or sz>5*1024*1024:continue
   if used+sz>limit:continue
   selected.append(it);used+=sz
  from huggingface_hub import hf_hub_download
  for it in selected:
   try:
    p=hf_hub_download(repo_id=cfg['repo'],filename=it['path'],repo_type='dataset',revision=inv['sha'],local_dir=str(out))
    p=Path(p);record['downloaded'].append({'file':it['path'],'bytes':p.stat().st_size,'sha256':sha(p)})
   except Exception as e:
    record['errors'].append({'file':it['path'],'error':str(e)[:300]})
  record['state']='FILES_ACQUIRED' if record['downloaded'] else 'NO_ELIGIBLE_FILES'
 except Exception as e:
  record['state']='NETWORK_OR_PROVIDER_ERROR';record['errors'].append(str(e)[:400])
 return record

def discover_local_parquets(root):
 return [p for p in root.rglob('*.parquet') if p.is_file() and '.cache' not in p.parts]

def load_multi3hate(root):
 import pandas as pd
 files=discover_local_parquets(root)
 if not files:return None,{'status':'NO_PARQUET','files':[]}
 frames=[];details=[]
 for p in files:
  try:
   df=pd.read_parquet(p)
   details.append({'path':str(p),'rows':len(df),'columns':list(df.columns)})
   frames.append(df)
  except Exception as e:details.append({'path':str(p),'error':str(e)[:200]})
 if not frames:return None,{'status':'CANNOT_PARSE','files':details}
 df=pd.concat(frames,ignore_index=True)  # image objects can be unhashable; deduplicate by meme-ID later
 return df,{'status':'LOADED','files':details,'rows':len(df),'columns':list(df.columns)}

def identify(df):
 lower={str(c).lower().strip():c for c in df.columns}
 def get(*keys):
  for k in keys:
   if k in lower:return lower[k]
  return None
 return {'text':get('caption','text','clean_title'), 'language':get('language','lang'), 'group':get('meme id','meme_id','memeid','id'),'label':get('in','india','label'),'image':get('image')}

def binary(y):
 try:
  import pandas as pd
  if pd.isna(y):return None
 except (TypeError,ValueError):pass
 try:
  n=int(y)
  return n if n in (0,1) else None
 except (TypeError,ValueError):return None

def run_multi3hate(root,base,allow_training=True):
 import numpy as np
 from sklearn.model_selection import GroupKFold
 from sklearn.feature_extraction.text import TfidfVectorizer
 from sklearn.linear_model import LogisticRegression
 from sklearn.metrics import f1_score,accuracy_score,balanced_accuracy_score,confusion_matrix
 from sklearn.pipeline import make_pipeline
 from sklearn.preprocessing import StandardScaler
 from scipy.sparse import hstack,csr_matrix
 df,meta=load_multi3hate(root);savej(base/'multi3hate_schema.json',meta)
 if df is None:return {'status':'NOT_READY','reason':meta['status']}
 cols=identify(df)
 if any(cols[k] is None for k in ('text','language','group','label')):
  return {'status':'UNSUPPORTED_SCHEMA','detected_columns':cols}
 # Specifically Hindi/Indian-annotator label. The label semantics must not be changed.
 hd=df[df[cols['language']].astype(str).str.lower().str.strip().isin(['hi','hindi'])].copy()
 hd['_label']=[binary(x) for x in hd[cols['label']].tolist()]
 hd=hd[hd['_label'].notna() & hd[cols['text']].notna() & hd[cols['group']].notna()]
 hd['_text']=hd[cols['text']].astype(str)
 hd=hd[hd['_text'].str.strip().str.len()>0].copy()
 # Preserve one Hindi row per meme identity, reject ambiguities.
 dup=hd.groupby(cols['group'])['_label'].nunique()
 ambiguous=set(dup[dup>1].index)
 if ambiguous:hd=hd[~hd[cols['group']].isin(ambiguous)]
 hd=hd.drop_duplicates(subset=[cols['group']]).reset_index(drop=True)
 n=len(hd);ng=hd[cols['group']].nunique();counts=Counter(hd['_label'].astype(int))
 audit={'status':'DATA_LOADED','rows':n,'unique_groups':ng,'label_counts':dict(counts),'conflicting_group_labels':len(ambiguous),'columns':cols,'task':'Hindi meme harmfulness labeled by India annotators','source_task_warning':'Labels express culturally situated judgments, not universal ground truth'}
 savej(base/'multi3hate_hindi_audit.json',audit)
 if not allow_training:return {'status':'DATA_AUDITED_TRAINING_DISABLED',**audit}
 if n<80 or ng<5 or len(counts)<2 or min(counts.values())<5:
  return {'status':'INSUFFICIENT_GROUPS_OR_CLASSES',**audit}
 X=hd['_text'].tolist();y=hd['_label'].astype(int).to_numpy();groups=hd[cols['group']].astype(str).to_numpy()
 if len(set(groups))!=n:return {'status':'UNEXPECTED_DUPLICATE_GROUP'}
 gkf=GroupKFold(n_splits=5)
 pred=np.full(n,-1,dtype=int);fold_rows=[]
 for i,(tr,te) in enumerate(gkf.split(X,y,groups),1):
  if len(set(y[tr]))<2:return {'status':'FOLD_SINGLE_CLASS_TRAIN','fold':i,**audit}
  model=make_pipeline(TfidfVectorizer(analyzer='char',ngram_range=(2,5),min_df=2,max_features=30000),LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42))
  model.fit([X[j] for j in tr],y[tr]);yp=model.predict([X[j] for j in te]);pred[te]=yp
  fold_rows.append({'fold':i,'train_n':len(tr),'test_n':len(te),'macro_f1':float(f1_score(y[te],yp,average='macro',zero_division=0)),'train_group_overlap':len(set(groups[tr]) & set(groups[te]))})
 if (pred<0).any():raise RuntimeError('Incomplete group-wise predictions')
 results={'status':'TEXT_ONLY_BENCHMARK_COMPLETE','dataset':'Multi3Hate','task':'Hindi/India harmfulness label','n':n,'n_groups':ng,'n_splits':5,'class_counts':dict(counts),'macro_f1':float(f1_score(y,pred,average='macro',zero_division=0)),'accuracy':float(accuracy_score(y,pred)),'balanced_accuracy':float(balanced_accuracy_score(y,pred)),'confusion_matrix_0_1':confusion_matrix(y,pred,labels=[0,1]).tolist(),'folds':fold_rows,'limitations':['Small 300-meme benchmark; group-aware fivefold cross-validation, not independent external test','Text-only TF-IDF model; multimodal image features NOT evaluated','Annotator cultural perspective and label uncertainty must be reported','This is not Indic misinformation or deepfake classification']}
 writecsv(base/'multi3hate_hindi_text_cv_predictions.csv',[{'meme_id':groups[j],'label':int(y[j]),'prediction':int(pred[j])} for j in range(n)])
 # If original images are embedded in Parquet, also evaluate image-only and fusion.
 # No synthetic image/label fabrication; image signals are lightweight hand-crafted baselines.
 if cols['image'] is not None:
  import io
  from PIL import Image,ImageOps
  def image_features(obj):
   try:
    if isinstance(obj,dict):
     data=obj.get('bytes'); path=obj.get('path')
     if data is not None: img=Image.open(io.BytesIO(data))
     elif path and Path(path).is_file():img=Image.open(path)
     else:return None
    elif isinstance(obj,Image.Image): img=obj
    elif isinstance(obj,(bytes,bytearray)):img=Image.open(io.BytesIO(obj))
    else:return None
    with img:
     a=np.asarray(ImageOps.exif_transpose(img).convert('RGB').resize((64,64)),dtype=np.float32)/255.
    hist=np.concatenate([np.histogram(a[:,:,ch],bins=12,range=(0,1),density=True)[0]/12 for ch in range(3)])
    means=a.mean(axis=(0,1));stds=a.std(axis=(0,1))
    gy=np.abs(a[1:,:,:]-a[:-1,:,:]).mean(axis=(0,1));gx=np.abs(a[:,1:,:]-a[:,:-1,:]).mean(axis=(0,1))
    return np.concatenate([hist,means,stds,gx,gy]).astype('float32')
   except Exception:return None
  feats=[image_features(q) for q in hd[cols['image']]]
  valid=np.array([q is not None for q in feats])
  results['image_openable_n']=int(valid.sum())
  if valid.sum()==n:
   A=np.stack(feats);yimg=y;predimg=np.full(n,-1,dtype=int);predfusion=np.full(n,-1,dtype=int)
   for tr,te in gkf.split(X,y,groups):
    image_model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42))
    image_model.fit(A[tr],y[tr]);predimg[te]=image_model.predict(A[te])
    vec=TfidfVectorizer(analyzer='char',ngram_range=(2,5),min_df=2,max_features=30000)
    Xtr=vec.fit_transform([X[j] for j in tr]);Xte=vec.transform([X[j] for j in te])
    scaler=StandardScaler();atr=scaler.fit_transform(A[tr]);ate=scaler.transform(A[te])
    # Text and visual histograms each weighted without label-based tuning.
    fusion=LogisticRegression(max_iter=1000,class_weight='balanced',random_state=42)
    fusion.fit(hstack([Xtr,csr_matrix(atr)],format='csr'),y[tr])
    predfusion[te]=fusion.predict(hstack([Xte,csr_matrix(ate)],format='csr'))
   results['image_only_macro_f1']=float(f1_score(y,predimg,average='macro',zero_division=0))
   results['simple_fusion_macro_f1']=float(f1_score(y,predfusion,average='macro',zero_division=0))
   results['image_method']='RGB channel histograms + color/gradient statistics, not CLIP/ViT'
   results['fusion_method']='TF-IDF char ngrams concatenated with scaled visual statistics'
   results['status']='TEXT_IMAGE_FUSION_BASELINE_COMPLETE'
   writecsv(base/'multi3hate_hindi_multimodal_cv_predictions.csv',[{'meme_id':groups[j],'label':int(y[j]),'text':int(pred[j]),'image':int(predimg[j]),'fusion':int(predfusion[j])} for j in range(n)])
  else:
   results['image_stage']='INCOMPLETE_OR_UNREADABLE_IMAGE_BYTES'
 savej(base/'multi3hate_hindi_text_cv_results.json',results)
 return results

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',default=os.getenv('IQ_MIBENCH_ROOT',r'E:\IQ_MIBench'));ap.add_argument('--acquire',choices=['yes','no'],default='yes');ap.add_argument('--train',choices=['yes','no'],default='yes');args=ap.parse_args()
 root=Path(args.root)
 if os.name!='nt' and str(root).startswith('E:'):
  root=Path.cwd()/'IQ_MIBench_local'
 base=root/'reports'/'integrated_acquisition_training';base.mkdir(parents=True,exist_ok=True)
 report_file=root/'reports'/'IQ_MIBench_Integrated_Acquisition_Training_Report.json'
 cfg={'root':str(root),'sources':SOURCES,'auto_download_small_research_metadata_and_multi3hate':args.acquire=='yes','max_per_source_MB':150,'note':'Downloads obey upstream access controls; researcher must review noncommercial and no-derivatives terms; never redistribute media'}
 savej(base/'run_config_snapshot.json',cfg)
 report={'project':'IQ-MIBench','pipeline':'INTEGRATED_ACQUISITION_FIRST_RUN','started_utc':stamp(),'root':str(root),'completed_stages':[],'sources':[],'experiments':[],'blockers':[],'legacy_mmmtrend_holdout_accessed':False,'previous_results_modified':False}
 def checkpoint():savej(report_file,report)
 checkpoint()
 for sid,source in SOURCES.items():
  log('SOURCE '+sid)
  item=acquire(sid,source,base,enabled=args.acquire=='yes');report['sources'].append(item)
  report['completed_stages'].append('source_'+sid);checkpoint()
 log('TRAIN Multi3Hate Hindi text benchmark (when eligible)')
 try:
  result=run_multi3hate(base/'datasets'/'multi3hate',base,allow_training=args.train=='yes')
 except ImportError as e:
  result={'status':'DEPENDENCY_MISSING','error':str(e)}
 except Exception as e:
  result={'status':'EXPERIMENT_ERROR','error':str(e)[:500],'traceback':traceback.format_exc()[-2500:]}
 report['experiments'].append(result);report['completed_stages'].append('multi3hate_hindi_baseline');checkpoint()
 report['blockers']=[{'source':s['source'],'reason':s['state']} for s in report['sources'] if s['state'] not in ('FILES_ACQUIRED',)]
 report['completed_utc']=stamp()
 report['summary']={'source_count':len(report['sources']),'sources_with_acquired_files':sum(bool(s.get('downloaded')) for s in report['sources']),'completed_benchmarks':sum(x.get('status') in ('TEXT_ONLY_BENCHMARK_COMPLETE','TEXT_IMAGE_FUSION_BASELINE_COMPLETE') for x in report['experiments']),'multimodal_experiments_completed':sum(x.get('status')=='TEXT_IMAGE_FUSION_BASELINE_COMPLETE' for x in report['experiments']),'deepfake_experiments_completed':0}
 report['status']='COMPLETE_WITH_CANDIDATE_DATA_GAPS' if report['blockers'] else 'COMPLETE'
 checkpoint();log('FINISHED. Report: '+str(report_file))
 return report
if __name__=='__main__':main()
