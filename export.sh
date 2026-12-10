#!/usr/bin/env bash
# Adapter -> mlx_lm fuse --dequantize -> HF layout -> Q8_0 GGUF, with checksums and a smoke prompt.
#   ./export.sh [adapter dir]   (default adapters/, whose adapters.safetensors holds the final weights)
# The LoRA was trained on the 4-bit base, so it goes onto the dequantized 4-bit weights. After one epoch this
# GGUF scored 81.0% exact vs 76.6% for adding the LoRA to the bf16 original (scripts/merge_lora.py).
# Env: PY (mlx venv), GGUF_PY (python with torch + transformers for convert_hf_to_gguf.py), LLAMA_CPP (clone)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-$HOME/.venvs/cli-copilot/bin/python}
GGUF_PY=${GGUF_PY:-$HOME/.venvs/hf-calibrate/bin/python}
LLAMA_CPP=${LLAMA_CPP:-$HOME/lfm3-fable-tools/llama.cpp}
ADAPTER=${1:-adapters}
NAME=LvW-CLI-Copilot-2B
OUT=models/$NAME
GGUF=artifacts/$NAME-Q8_0.gguf
clean() { find "$@" -name '._*' -delete 2>/dev/null || true; }

clean models "$ADAPTER"
rm -rf "$OUT" models/fused-dq
"$PY" -m mlx_lm fuse --model models/Qwen3.5-2B-mlx-4bit --adapter-path "$ADAPTER" --save-path models/fused-dq --dequantize
clean models/fused-dq
"$PY" scripts/fused_to_hf.py models/Qwen3.5-2B models/fused-dq "$OUT"
rm -rf models/fused-dq
clean "$OUT"
mkdir -p artifacts
# --no-mtp: the multi-token-prediction head is not used by llama.cpp; the vision tower is not written either
PYTHONPATH="$LLAMA_CPP/gguf-py" "$GGUF_PY" "$LLAMA_CPP/convert_hf_to_gguf.py" "$OUT" --no-mtp \
  --outtype q8_0 --outfile "$GGUF"
clean artifacts
(cd artifacts && shasum -a 256 "$(basename "$GGUF")" > SHA256SUMS)
ls -l "$GGUF"

# smoke test with the llama-server on PATH (the one LvW-harness launches)
llama-server -m "$GGUF" --host 127.0.0.1 --port 7892 -c 2048 --jinja > logs/export-smoke.log 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null' EXIT
for _ in $(seq 60); do curl -sf 127.0.0.1:7892/health >/dev/null && break; sleep 2; done
for q in "back up ~/Photos to my skyhold vault and verify it" "zoek naar TODO in alle python-bestanden"; do
  curl -s 127.0.0.1:7892/v1/chat/completions -H 'Content-Type: application/json' -d "$(
    "$PY" -c 'import json,sys; print(json.dumps({"messages":[{"role":"user","content":"Translate the request into one shell command. Output only the command.\n\nRequest: "+sys.argv[1]}],"temperature":0,"max_tokens":120,"chat_template_kwargs":{"enable_thinking":False}}))' "$q")" \
    | "$PY" -c 'import json,sys; print(json.load(sys.stdin)["choices"][0]["message"]["content"].strip())'
done
