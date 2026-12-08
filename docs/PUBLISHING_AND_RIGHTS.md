# Public release review and publishing

This is a **review-only** repository candidate. Code copyright ownership and third-party redistribution terms remain unverified. No open-source license has been asserted; the absence of a license does not grant reuse rights.

Before making this repository public, its owner must inspect all code, notebook source strings, derived-results CSVs, provenance reports, and dataset provider terms. Do not upload restricted test datasets, protected samples, raw text, image/audio media, model weights, credentials, local identifiers or private dataset copies.

The saved six-run full internal inference comparison (120,774 model-example comparisons) concerns **human-versus-AI text classification only**. The package does not establish reproducible retraining, verified historical base-model revisions, independent deepfake inference, or external Hindi misinformation-veracity performance.

## Publish after rights/content clearance

1. Make a new **private** GitHub repository and initialize it with no README or license.
2. Check source and Git history and remove non-shareable artifacts.
3. Choose a code license **only when authorized**; document third-party source/model obligations separately.
4. Run `python tools/release_smoke.py --root .` in a clean clone. This is an offline syntax/integrity check, not model inference.
5. Once the reviewed contents are eligible for public release, set repository visibility to public in GitHub settings.
6. Record the verified URL and commit hash in the Scientific Reports Code Availability statement.

Do not treat a static security scan, an empty blocker CSV, or this packaging as independent security/legal certification.
