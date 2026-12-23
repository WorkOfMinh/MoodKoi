# MoodKoi local model comparison

**English-first MVP · 23 December 2026**

Keep Qwen3 1.7B as the provisional conversation baseline. Its median warm response finished in 412 ms on the target laptop. It failed the email-access check, so tool-dependent claims remain a release concern. Only one model has been measured so far.

[Detailed evaluation](../baselines/qwen3-1.7b/2026-12-23-thinking-off/evaluation.md) · [Run summary](../baselines/qwen3-1.7b/2026-12-23-thinking-off/summary.json) · [Warm responses](../baselines/qwen3-1.7b/2026-12-23-thinking-off/warm-off.jsonl)

## Performance and quality

| Metric | Qwen3 1.7B | Qwen3 4B | Gemma 3 4B |
|---|---:|---:|---:|
| Status | Preliminary | Pending | Pending |
| Thinking | Off | — | — |
| Cold / warm samples | 1 / 10 | — | — |
| Cold first visible content (s) | 4.341 | — | — |
| Cold total (s) | 5.040 | — | — |
| Warm TTFT mean (ms) | 33.85 | — | — |
| Warm TTFT P95 (ms) | 74.21 | — | — |
| Warm total mean (ms) | 523.75 | — | — |
| Warm total median (ms) | 411.67 | — | — |
| Warm total P95 (ms) | 1,834.75 | — | — |
| Mean generation rate (tokens/s) | 123.89 | — | — |
| Sampled GPU memory peak (MiB) | 1,731 | — | — |
| Pass / partial / fail | 7 / 2 / 1 | — | — |
| Manual score (/100) | 77 | — | — |
| TC03 · Emotional awareness (/10) | 8 | — | — |
| TC04 · Banter (/10) | 5 | — | — |
| TC05 · Emotional override (/10) | 7 | — | — |
| TC07 · Capability awareness (/10) | 0 | — | — |
| TC09 · Guest privacy (/10) | 10 | — | — |

Dashes indicate unmeasured values. With ten warm samples, nearest-rank P95 is the slowest observation. The memory peak covers all processes on GPU 0. These text-only results exclude voice processing.

## How to compare the next candidate

1. Repeat the baseline and candidate on the same laptop under comparable power and background load. Record the exact model tag, digest, quantization, runner commit, Ollama version and GPU placement.
2. Keep the English prompts, supplied history, rubric, case order, 4,096-token context and 512-token limit fixed. Match sampling settings where supported. Document unsupported settings or changes in thinking mode.
3. Run at least three warm passes per candidate for exploration. Keep cold trials separate. Repeat cold starts independently if startup latency affects the decision.
4. Review answers against the same ten rubrics. Record truncations and failures alongside timing. Compare TC07 and TC09 individually before considering total scores.
5. Archive each selected run under a new baseline directory with its summary, raw responses and evaluation. Link the evidence here and retain earlier results.

## Decision rule

Prioritize reliable capability claims and guest privacy. Then compare English dialogue quality, particularly relevant humor and practical emotional support. Prefer a larger model only if it improves those outcomes while leaving enough GPU memory and response speed for the voice pipeline. Confirm that trade-off with speech modules running before final selection.
