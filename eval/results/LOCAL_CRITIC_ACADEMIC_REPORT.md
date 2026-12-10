# Unsaid 4-Axis Second-Eye Critic — 36-Task Academic Benchmark (Apple M5 Ollama)

| Model | Ambiguous Recall (`should_ask=True`) | Clear False Positives (`should_ask=False`) | 0-Byte Clear | Tier 1 OK / Fallback | p50 / p95 (s) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `gpt-oss:20b` | 13/22 (59.1%) | 1/14 (7.1%) | 11/14 | 34/36 (2 fb) | 3.59s / 10.61s |

## Per-Source Breakdown (`correct / total`)

| Source | Expected | `gpt-oss:20b` |
| :--- | :---: | ---: |
| `askbench_degraded` | Ask | 3/6 |
| `clarifycode` | Ask | 3/8 |
| `clamber_ambiguous` | Ask | 3/4 |
| `hard_subtle_ambiguous` | Ask | 4/4 |
| `askbench_clear` | Quiet | 6/6 |
| `clamber_clear` | Quiet | 3/4 |
| `hard_subtle_clear` | Quiet | 4/4 |
