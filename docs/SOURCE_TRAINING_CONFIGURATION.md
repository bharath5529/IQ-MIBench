# Original source-declared model settings

Taken from the hashed `step23_config.json` and independently matched configuration report. This is not evidence of training-from-scratch reproduction.

| Parameter | Saved setting |
|---|---|
| `models` | `{"IndicBERTv2": "ai4bharat/IndicBERTv2-MLM-only", "XLM-R-base": "FacebookAI/xlm-roberta-base"}` |
| `seeds` | `[42, 43, 44]` |
| `max_length` | `256` |
| `microbatch` | `8` |
| `accum` | `4` |
| `epochs` | `3` |
| `lr` | `0.0002` |
| `weight_decay` | `0.01` |
| `warmup_ratio` | `0.06` |
| `lora_r` | `8` |
| `lora_alpha` | `16` |
| `lora_dropout` | `0.05` |
| `amp` | `false` |
| `tfidf_max_features` | `150000` |
| `eval_batch` | `16` |
