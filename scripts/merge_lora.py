"""Merge an MLX LoRA adapter into the original bf16 Hugging Face checkpoint.

    python scripts/merge_lora.py models/Qwen3.5-2B adapters/adapters.safetensors models/LvW-CLI-Copilot-2B

The adapter was trained on the 4-bit model; adding its delta to the unquantized weights (standard QLoRA
practice) keeps full precision everywhere else and the original tensor names, so the result loads in
transformers and converts with llama.cpp like the base. MLX LoRALinear computes y = xW^T + scale*(x a) b,
so the weight delta is scale * (a @ b)^T.
"""
import json
import shutil
import sys
from pathlib import Path

import mlx.core as mx


def main(base, adapter, out):
    base, adapter, out = Path(base), Path(adapter), Path(out)
    cfg = json.loads((adapter.parent / "adapter_config.json").read_text())
    scale = cfg["lora_parameters"]["scale"]
    lora = mx.load(str(adapter))
    out.mkdir(parents=True, exist_ok=True)
    for f in base.iterdir():
        if f.is_file() and not f.name.startswith("._") and not f.name.endswith(".safetensors") \
                and f.name not in ("README.md", ".gitattributes", "model.safetensors.index.json"):
            shutil.copy2(f, out / f.name)

    prefixes = sorted({k.rsplit(".", 1)[0] for k in lora})
    targets = {p.replace("language_model.model.", "model.language_model.", 1) + ".weight": p for p in prefixes}
    shards = sorted(p for p in base.glob("*.safetensors") if not p.name.startswith("._"))
    index = {"metadata": {}, "weight_map": {}}
    merged = 0
    for shard in shards:
        w = mx.load(str(shard))
        for hf_key, p in targets.items():
            if hf_key not in w:
                continue
            a, b = lora[p + ".lora_a"].astype(mx.float32), lora[p + ".lora_b"].astype(mx.float32)
            delta = scale * (a @ b).T
            assert delta.shape == w[hf_key].shape, (hf_key, delta.shape, w[hf_key].shape)
            w[hf_key] = (w[hf_key].astype(mx.float32) + delta).astype(w[hf_key].dtype)
            merged += 1
        name = "model.safetensors" if len(shards) == 1 else shard.name
        mx.save_safetensors(str(out / name), w, metadata={"format": "pt"})
        index["weight_map"].update({k: name for k in w})
    assert merged == len(targets), f"merged {merged} of {len(targets)} LoRA targets"
    (out / "model.safetensors.index.json").write_text(json.dumps(index, indent=1))
    print(f"merged {merged} LoRA layers (scale {scale}) into {out}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
