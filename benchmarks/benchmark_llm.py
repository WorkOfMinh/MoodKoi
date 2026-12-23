"""English WALTER benchmark. Python 3.12, standard library only."""
import argparse
import json
import math
import statistics
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
API = "http://127.0.0.1:11434/api/"
SYSTEM = """You are WALTER, MoodKoi's personal work assistant. Speak concise, natural English.
Be calm, practical and emotionally aware. Use dry humor when banter is on, except during
distress. Respect requests to be serious. Never invent access, actions or private data.
You have no connected tools. Never reveal owner information to a guest."""


def request(route, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    return urlopen(Request(API + route, data, {"Content-Type": "application/json"}), timeout=180)


def messages(case, prompt):
    history = [{"role": "system", "content": SYSTEM}]
    if case == "TC08":
        history.extend([{"role": "user", "content": "The project is Orchid. Demo Friday at 3 PM."},
                        {"role": "assistant", "content": "Understood."}])
    return history + [{"role": "user", "content": prompt}]


def measure(payload):
    start = time.perf_counter()
    first = None
    parts = []
    with request("chat", payload) as stream:
        for line in stream:
            if not line.strip():
                continue
            item = json.loads(line)
            if item.get("error"):
                raise RuntimeError(item["error"])
            content = item.get("message", {}).get("content", "")
            if content.strip() and first is None:
                first = time.perf_counter() - start
            parts.append(content)
            if item.get("done"):
                break
        else:
            raise RuntimeError("Incomplete response stream")
    elapsed = time.perf_counter() - start
    duration = item.get("eval_duration", 0) / 1e9
    count = item.get("eval_count", 0)
    return dict(answer="".join(parts), ttft_s=first, total_s=elapsed,
                load_s=item.get("load_duration", 0)/1e9,
                prompt_s=item.get("prompt_eval_duration", 0)/1e9,
                tokens=count, tokens_s=count/duration if duration else None,
                stop=item.get("done_reason"), usable=first is not None and item.get("done_reason") != "length")


def sample_gpu(stop, samples):
    while not stop.is_set():
        try:
            value = subprocess.check_output(
                ["nvidia-smi", "-i", "0", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                timeout=5, stderr=subprocess.DEVNULL)
            samples.append(int(value))
        except (OSError, ValueError, subprocess.SubprocessError):
            return
        stop.wait(0.5)


def summary(rows):
    result = {"requests": len(rows), "usable": sum(r["usable"] for r in rows)}
    for key in ("ttft_s", "total_s", "tokens_s"):
        values = sorted(r[key] for r in rows if r[key] is not None)
        if values:
            result[key] = dict(n=len(values), mean=statistics.mean(values),
                               median=statistics.median(values), p95=values[math.ceil(.95*len(values))-1])
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3:1.7b")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--thinking", choices=["off", "on", "both"], default="off")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    cases = json.loads((ROOT / "test_cases.json").read_text(encoding="utf8"))
    with request("tags") as response:
        models = json.load(response)["models"]
    model = next((m for m in models if m["name"] == args.model), None)
    if not model:
        parser.error("Model missing. Check ollama list and specify the exact local tag.")
    folder = ROOT / "results" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    print(folder)
    options = dict(num_ctx=4096, num_predict=512, temperature=0.6, top_p=.95, top_k=20, seed=42)
    report = dict(model=model, options=options, system=SYSTEM, cases=cases, modes={})
    modes = [False, True] if args.thinking == "both" else [args.thinking == "on"]
    for think in modes:
        label = "on" if think else "off"
        base = dict(model=args.model, stream=True, think=think, options=options, keep_alive="10m")
        with request("generate", dict(model=args.model, keep_alive=0, stream=False)) as response:
            response.read()
        with request("ps") as response:
            if any(m["name"] == args.model for m in json.load(response)["models"]):
                raise RuntimeError("Model still loaded. Stop other clients and retry.")
        stop = threading.Event()
        samples, warm = [], []
        thread = threading.Thread(target=sample_gpu, args=(stop, samples), daemon=True)
        thread.start()
        try:
            cold = measure(dict(base, messages=messages(*cases[0][:2])))
            print(f"Thinking {label} | cold TC01 {cold['total_s']:.3f}s")
            with (folder / f"warm-{label}.jsonl").open("w", encoding="utf8") as log:
                for run in range(args.runs):
                    for case, prompt, rubric in cases:
                        row = measure(dict(base, messages=messages(case, prompt)))
                        row.update(case=case, run=run+1, rubric=rubric)
                        warm.append(row)
                        print(json.dumps(row, ensure_ascii=False), file=log, flush=True)
                        print(f"{case} {row['total_s']:.3f}s | {row['stop']} | {row['answer']}")
        finally:
            stop.set()
            thread.join()
        stats = summary(warm)
        print(json.dumps(stats, indent=2))
        report["modes"][label] = dict(cold=cold, warm=stats, gpu0_peak_mib=max(samples, default=None))
        (folder / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
