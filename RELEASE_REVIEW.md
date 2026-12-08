# IQ-MIBench — Release review notes

This directory is a **review candidate**, not independently cleared for public distribution.

## Verified from the supplied project reports

- The internal human-versus-AI text benchmark report describes six full saved-adapter inference replays over 20,129 internal examples each (120,774 comparisons), with zero reported mismatches.
- This does **not** demonstrate independent historical training-from-scratch reproduction, verified original training-time base-model commits, external Hindi misinformation-veracity performance, or deepfake-model inference reproduction.

## Before publication

1. Review `release_cleanup_findings.csv` and `redistribution_review.csv`; investigate all detections.
2. Verify rights for **each** copied file, dataset-derived CSV, source code component, and any third-party material. Do not infer a license from public availability.
3. Confirm that no personal data, credentials, locally cached restricted data, or protected holdout records are included.
4. Confirm that documentation and data-access instructions comply with each original provider's terms.
5. Choose a truthful LICENSE only after confirming rights; do not assign a license to third-party assets without permission.
6. Publish only after the checks are genuinely complete; add the actual public URL to the paper's Code Availability statement.

The review ZIP is **not** uploaded automatically. Static scans can miss sensitive content.
