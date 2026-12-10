#!/usr/bin/env bash
# 4-bit MLX QLoRA of Qwen3.5-2B on data/. Sized for a 16 GB M4 Air.
#   ./train.sh convert        download (if needed) + 4-bit convert
#   ./train.sh train [iters]  train; resumes from the newest adapters/*_adapters.safetensors checkpoint
# Env: PY (python with mlx-lm 0.32.2), ITERS (default: 2 epochs; batch 1 = one iter per train.jsonl row)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-$HOME/.venvs/cli-copilot/bin/python}
BASE=models/Qwen3.5-2B
BASE_REV=15852e8c16360a2fea060d615a32b45270f8a8fc
Q4=models/Qwen3.5-2B-mlx-4bit
export HF_HOME=$PWD/models/.hf  # keep caches on this drive, not the Mac's disk

clean() { find "$@" -name '._*' -delete 2>/dev/null || true; }  # exFAT AppleDouble files break safetensors globs

case "${1:-}" in
convert)
  [ -f "$BASE/config.json" ] || "$(dirname "$PY")/hf" download Qwen/Qwen3.5-2B --revision "$BASE_REV" --local-dir "$BASE"
  clean "$BASE"
  rm -rf "$Q4"
  "$PY" -m mlx_lm convert --hf-path "$BASE" --mlx-path "$Q4" -q --q-bits 4 --q-group-size 64
  clean "$Q4"
  ;;
train)
  clean "$Q4" data adapters
  N=$(wc -l < data/train.jsonl)
  ITERS=${2:-${ITERS:-$(( N * 2 ))}}  # 2 epochs. The published model ran them as two 1-epoch runs, the second with --resume-adapter-file and --seed 1
  RESUME=()
  # shortcut: a resumed run numbers its checkpoints from 0 again and the optimizer state restarts; clear old
  # numbered files after a resume if it crashes a second time
  last=$(ls -1 adapters/[0-9]*_adapters.safetensors 2>/dev/null | sort | tail -1 || true)
  if [ -n "$last" ]; then
    done_iters=$((10#$(basename "$last" | cut -d_ -f1)))
    echo "resuming from $last ($done_iters iters done)"
    RESUME=(--resume-adapter-file "$last")
    ITERS=$(( ITERS - done_iters ))
  fi
  "$PY" -m mlx_lm lora \
    --model "$Q4" --train --data data --adapter-path adapters \
    --fine-tune-type lora --num-layers 8 \
    --batch-size 1 --grad-accumulation-steps 8 \
    --max-seq-length 512 --grad-checkpoint --mask-prompt \
    --learning-rate 1e-4 --iters "$ITERS" \
    --steps-per-report 50 --steps-per-eval 400 --val-batches 50 \
    --save-every 200 --seed 0 ${RESUME[@]+"${RESUME[@]}"}  # bash 3.2-safe empty array
  ;;
*)
  echo "usage: $0 convert | train [iters]"; exit 2 ;;
esac
