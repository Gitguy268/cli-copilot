"""Turn `mlx_lm fuse --dequantize` output back into a Hugging Face Qwen3.5 checkpoint.

The adapter was trained on the 4-bit base, so the closest full-precision copy of the trained model is
"dequantized 4-bit weights + LoRA", which is what fuse --dequantize writes. MLX changes the layout though:
names start with `language_model.model.`, RMSNorm weights are stored as HF + 1 and conv1d is transposed.
So: start from the original HF files (vision tower, MTP head, norms, conv1d, A_log, dt_bias stay as they were)
and only replace the 2-D linear and embedding weights with the fused values.

Usage: python scripts/fused_to_hf.py models/Qwen3.5-2B models/fused-dq <out>
"""
import json
import shutil
import sys
from pathlib import Path

import mlx.core as mx

hf_dir, fused_dir, out = map(Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)

hf = {}
for f in sorted(hf_dir.glob("*.safetensors")):
    if not f.name.startswith("._"):
        hf.update(mx.load(str(f)))
fused = {}
for f in sorted(fused_dir.glob("*.safetensors")):
    if not f.name.startswith("._"):
        fused.update(mx.load(str(f)))


def hf_name(k):
    if k.startswith("language_model.model."):
        return "model.language_model." + k[len("language_model.model."):]
    return "model." + k if k.startswith("language_model.") else k


taken = 0
for k, v in fused.items():
    name = hf_name(k)
    if name not in hf:
        sys.exit(f"no HF tensor for {k} -> {name}")
    ref = hf[name]
    if v.ndim != 2 or "conv1d" in name or "norm" in name:
        continue  # layout-changed or untouched by quantization: keep the HF original
    if v.shape != ref.shape:
        sys.exit(f"shape mismatch {name}: {v.shape} vs {ref.shape}")
    hf[name] = v.astype(ref.dtype)
    taken += 1

mx.save_safetensors(str(out / "model.safetensors"), hf, metadata={"format": "pt"})
index = {"metadata": {}, "weight_map": {k: "model.safetensors" for k in hf}}
(out / "model.safetensors.index.json").write_text(json.dumps(index, indent=2))
for f in hf_dir.iterdir():
    if f.is_file() and not f.name.startswith(("._", "README", ".git")) and not f.name.endswith(".safetensors") \
            and f.name != "model.safetensors.index.json":
        shutil.copy(f, out / f.name)
# the model ends its answer with <|im_end|>; the base config only stops on <|endoftext|>
(out / "generation_config.json").write_text(json.dumps(
    {"eos_token_id": [248046, 248044], "pad_token_id": 248044, "do_sample": False}, indent=2) + "\n")
print(f"{taken} fused 2-D weights written over {len(hf)} HF tensors -> {out}")
