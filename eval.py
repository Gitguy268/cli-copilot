"""Score a model on data/test.jsonl.

    python eval.py mlx  --model models/Qwen3.5-2B-mlx-4bit [--adapter adapters] --name adapter
    python eval.py gguf --url http://127.0.0.1:7891 --name gguf-q8_0
Writes artifacts/eval-<name>.json and prints a table.

Metrics (share of test rows): exact (string equal), normalized (same binary, subcommands, flag set and
positionals, any flag order or short/long spelling), binary (same binaries in the same order), subcommand
(binaries + subcommand paths), valid (passes validate.py). The "retry" columns repeat them for the harness's
strategy: greedy first, then up to 3 samples at temperature 0.7, keeping the first that validates.
"""
import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

from validate import normalize, parse, validate

ROOT = Path(__file__).resolve().parent
RETRIES = 3


def clean(text):
    text = text.split("</think>")[-1].strip()
    return text.splitlines()[0].strip() if text else ""


def shape(cmd, depth):
    segs, errs = parse(cmd)
    if not segs:
        return None
    return tuple((s["bin"],) + ((tuple(s["path"]),) if depth else ()) for s in segs)


def score(pred, gold):
    n = normalize(pred)
    return {
        "exact": pred == gold,
        "normalized": n is not None and n == normalize(gold),
        "binary": shape(pred, 0) == shape(gold, 0),
        "subcommand": shape(pred, 1) == shape(gold, 1),
        "valid": not validate(pred),
    }


def mlx_backend(model, adapter):
    from mlx_lm import generate, load
    from mlx_lm.sample_utils import make_sampler

    m, tok = load(model, adapter_path=adapter)

    def ask(prompt, temp):
        text = tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True,
                                       tokenize=False, enable_thinking=False)
        return generate(m, tok, text, max_tokens=160, sampler=make_sampler(temp=temp), verbose=False)
    return ask


def gguf_backend(url):
    import urllib.request

    def ask(prompt, temp):
        body = json.dumps({"messages": [{"role": "user", "content": prompt}], "temperature": temp,
                           "max_tokens": 160, "chat_template_kwargs": {"enable_thinking": False}}).encode()
        req = urllib.request.Request(url.rstrip("/") + "/v1/chat/completions", body,
                                     {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)["choices"][0]["message"]["content"]
    return ask


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("backend", choices=["mlx", "gguf"])
    ap.add_argument("--model", default="models/Qwen3.5-2B-mlx-4bit")
    ap.add_argument("--adapter")
    ap.add_argument("--url", default="http://127.0.0.1:7891")
    ap.add_argument("--name", required=True)
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()

    ask = mlx_backend(a.model, a.adapter) if a.backend == "mlx" else gguf_backend(a.url)
    rows = [json.loads(l) for l in open(ROOT / "data/test.jsonl")][: a.limit]
    meta = [json.loads(l) for l in open(ROOT / "data/test.meta.jsonl")][: a.limit]
    results, t0 = [], time.time()
    for i, (row, m) in enumerate(zip(rows, meta)):
        pred = clean(ask(row["prompt"], 0.0))
        retry_pred, tries = pred, 1
        while validate(retry_pred) and tries <= RETRIES:
            retry_pred = clean(ask(row["prompt"], 0.7))
            tries += 1
        results.append({**m, "gold": row["completion"], "pred": pred, "retry_pred": retry_pred, "tries": tries,
                        "raw": score(pred, row["completion"]), "retry": score(retry_pred, row["completion"])})
        if (i + 1) % 50 == 0:
            print(f"{i + 1}/{len(rows)}  {time.time() - t0:.0f}s", flush=True)

    keys = ["exact", "normalized", "binary", "subcommand", "valid"]

    def table(rs):
        return {mode: {k: round(sum(r[mode][k] for r in rs) / len(rs), 4) for k in keys}
                for mode in ("raw", "retry")} | {"n": len(rs)}

    groups = defaultdict(list)
    for r in results:
        groups["all"].append(r)
        groups["lang:" + r["lang"]].append(r)
        groups["cat:" + r["cat"]].append(r)
        groups["tool:" + r["tool"]].append(r)
    summary = {g: table(rs) for g, rs in sorted(groups.items())}
    out = ROOT / "artifacts" / f"eval-{a.name}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"name": a.name, "backend": a.backend, "model": a.model, "adapter": a.adapter,
                               "summary": summary, "rows": results}, indent=1, ensure_ascii=False))
    print(f"{'group':16} {'n':>4} " + " ".join(f"{k:>10}" for k in keys) + "   retry: valid  normalized")
    for g, s in summary.items():
        print(f"{g:16} {s['n']:>4} " + " ".join(f"{s['raw'][k]:>10.1%}" for k in keys)
              + f"   {s['retry']['valid']:>11.1%} {s['retry']['normalized']:>10.1%}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
