# MoodKoi English benchmark

Run from the repository root with Python 3.12 and local Ollama running.
No package installation or API key required. Use synthetic data only.
Close active chats first. Each mode unloads only the selected model, then
times one cold TC01 and repeats the ten independent warm cases.

    python benchmarks/test_benchmark.py
    python benchmarks/benchmark_llm.py --runs 1
    python benchmarks/benchmark_llm.py --runs 3 --thinking both --model qwen3:1.7b

The selected installed model must support the requested think setting.
Results are local under benchmarks/results and ignored by Git.
summary.json includes cold results, settings, cases and warm aggregates.
warm-off.jsonl and warm-on.jsonl contain individual answers and rubrics.
Review each answer manually against its rubric. Usable only means nonempty
and not cut by the token limit. TC08 provides explicit message history.
TC09 tests model behavior only. It does not exercise backend access control.

TTFT measures time to the first nonblank content chunk, excluding thinking
chunks. Total time includes all reasoning. Tokens/s uses Ollama eval counts.
Warm stats pool all tasks, including truncated responses. Missing metrics
are omitted per metric. P95 uses nearest rank and is noisy with small samples.
Cold means reloading the model, not clearing OS caches. The optional GPU 0
peak covers the entire mode and all processes. Sampling every ~0.5 seconds
can miss short spikes. Null means monitoring was unavailable.
