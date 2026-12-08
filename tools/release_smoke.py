"""Offline reproducibility-evidence and source integrity smoke check. Never loads datasets."""
import argparse, ast, csv, hashlib, json, tempfile, shutil
from pathlib import Path

def hash_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def check(root):
    root=Path(root).resolve()
    rows=[]
    for p in sorted(root.rglob('*')):
        if not p.is_file() or any(s in p.parts for s in ('.git','__pycache__','.ipynb_checkpoints')): continue
        if p.suffix=='.py':
            try: ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p)); rows.append((str(p.relative_to(root)),'PASS','python_syntax'))
            except Exception as e: rows.append((str(p.relative_to(root)),'FAIL',str(e)))
        elif p.suffix=='.ipynb':
            try:
                nb=json.loads(p.read_text(encoding='utf-8-sig'))
                for c in nb.get('cells',[]):
                    if c.get('cell_type')=='code': ast.parse(''.join(c.get('source',[])),filename=str(p))
                    if c.get('cell_type')=='code' and (c.get('outputs') or c.get('execution_count') is not None): raise ValueError('embedded outputs/count')
                rows.append((str(p.relative_to(root)),'PASS','notebook_syntax_outputs'))
            except Exception as e: rows.append((str(p.relative_to(root)),'FAIL',str(e)))
    ev=root/'evidence'/'full_internal'/'IQ_MIBench_Full_Internal_Reproducibility_Report.json'
    ev_ok=False
    if ev.exists():
        try:
            j=json.loads(ev.read_text(encoding='utf-8-sig')); ev_ok=j.get('status')=='SIX_RUN_FULL_INTERNAL_INFERENCE_PASS'
        except Exception: pass
    manifest=root/'SHA256SUMS.csv'
    bad=[]; count=0
    if manifest.exists():
        with manifest.open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):
                path=r.get('relative_path') or r.get('file') or r.get('path')
                expected=r.get('sha256') or r.get('hash')
                if not path or not expected: bad.append('invalid_row');continue
                dest=(root/path).resolve()
                if not dest.is_relative_to(root) or not dest.is_file() or hash_file(dest).lower()!=expected.lower():bad.append(path)
                count+=1
    else:bad.append('missing_manifest')
    return {'syntax_checked':len(rows),'syntax_failures':[r for r in rows if r[1]=='FAIL'],
            'manifest_rows':count,'manifest_errors':bad,'internal_evidence_present':ev_ok,
            'pass_static':not bad and not any(r[1]=='FAIL' for r in rows) and ev_ok,
            'runtime_training_or_inference_executed':False}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',default='.');args=p.parse_args()
    result=check(args.root);print(json.dumps(result,indent=2))
    raise SystemExit(0 if result['pass_static'] else 1)
