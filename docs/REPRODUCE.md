# Reproduction guide

1. Recreate the original local project structure under `$IQ_MIBENCH_ROOT` or edit notebook root settings.
2. Obtain source datasets and model weights from authorized locations. They are deliberately excluded.
3. Check the source registry for missing items before attempting notebook execution.
4. Run Task 2 internal preflight on the same 24 internal examples per seed, keeping protected upstream tests untouched.
5. Compare JSON report values and SHA-256 manifests; do not infer correctness solely from matching report files.
6. Review remaining limitations in EVIDENCE_SCOPE.md. Original training and end-to-end reproduction have not been demonstrated by staging this candidate.
