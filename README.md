# IQ-MIBench — Task-aware evidence auditing for Indic information-integrity research

## Verified scope (8 December 2026)
- Human-versus-AI **text** classification: IndicBERTv2 and XLM-R-base; three seeds (42/43/44) each.
- Six archived internal metric sets were recalculated from saved prediction records.
- **Full internal saved-adapter inference replay passed for all 6 runs**: 20,129 internal examples per run, **120,774 model-example comparisons**, 0 mismatches reported, maximum reported probability difference 0.0; tolerance 0.001.
- Model adapter, tokenizer-cache and recorded base-model revision information are in `evidence/full_internal/`.
- These results do **not** establish independent original training from scratch, the exact historical base-model revisions, external Hindi misinformation-veracity evaluation or independent deepfake model inference.

## Reproduction on a local machine
1. Obtain the original upstream data **from its rights holder** and follow its licensing/access conditions. This repository does not redistribute data, protected test sets or checkpoints.
2. Use the recorded verification environment in `docs/VERIFICATION_ENVIRONMENT.md` and source training settings in `docs/SOURCE_TRAINING_CONFIGURATION.md`.
3. Place locally acquired original internal split files, saved adapters and tokenizer caches under their documented project-relative paths. Do not substitute unrelated data or base-model revisions.
4. Open `notebooks/IQ_MIBench_Full_Internal_Reproducibility_Resumable.ipynb` in the `iq_mibench_p72` environment, adjusting its project root only if necessary.
5. Run the notebook **locally** and compare its generated six-run JSON report and checksums against `evidence/full_internal/IQ_MIBench_Full_Internal_Reproducibility_Report.json`.
6. Interpret differences as potential source-revision or preprocessing issues; do not silently lower the matching threshold.

## Other evidence tracks
- Multi3Hate: metrics recomputed from recovered prediction CSVs; original train/evaluation group independence and training lineage are not certified.
- Deepfake: five archived fold macro-F1 values yield an arithmetic mean of 0.536161; original aggregate 0.537164 could not be reconstructed from fold predictions.
- Hindi misinformation: overlapping MIFCB source manifests; no independently verified external veracity F1/AUROC.
- DisinfoM: source label counts are not model performance metrics.

## Publication and access
**Repository URL:** https://github.com/bharath5529/IQ-MIBench . This repository was confirmed publicly visible on 8 December 2026; public visibility must not be mistaken for completion of rights, privacy, or security review. **Release candidate only:** code ownership and third-party redistribution permissions remain unverified. Do not upload protected data, credentials, checkpoints, or restricted evaluation records. Review `LICENSE_STATUS.md`, `RELEASE_REVIEW.md`, and `docs/PUBLISHING_AND_RIGHTS.md` before redistributing content. If rights cannot be confirmed promptly, restrict visibility until review is complete.

See `docs/CODE_AVAILABILITY_DRAFT.md` for cautious manuscript language and the limitations of the available reproducibility evidence.

## Offline package smoke check
Run `python tools/release_smoke.py --root .` after cloning. See `docs/PUBLISHING_AND_RIGHTS.md` before any public release.
