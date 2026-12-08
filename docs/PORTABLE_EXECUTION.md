# Portable execution guidance

Use Python 3.10 with the repository's verified dependency versions where available.
Set `IQ_MIBENCH_ROOT` to the external project/data root on your machine. The repository may still contain notebook-specific dataset paths; adapt them deliberately rather than rewriting protected-test logic.

Example (Windows Command Prompt):

```bat
set IQ_MIBENCH_ROOT=E:\IQ_MIBench
conda activate iq_mibench_p72
jupyter notebook
```

Static compile checks do **not** prove end-to-end training/inference reproducibility on a clean machine. No protected data or checkpoints are included by this consolidation workflow.
