# Progress

Plan: `~/.claude/plans/pasted-content-id-380e-you-ar-indexed-ocean-of-ab818dcc-61a3-4c30-a2e4-1cad61eb458a.md` (on the Mac that built this).

## 2026-12-09

- Workspace on SDrive (user choice), venv `~/.venvs/cli-copilot` (mlx-lm 0.32.2, mlx 0.32.5).
- Base `Qwen/Qwen3.5-2B` rev `15852e8c16360a2fea060d615a32b45270f8a8fc` in `models/Qwen3.5-2B`; 4-bit MLX in `models/Qwen3.5-2B-mlx-4bit` (1.0 GB, text weights only, 4.503 bits/weight).
- `help/`: 134 `--help` captures (`scripts/capture_help.sh`; rclone and fd installed with Homebrew for it; skyhold built from source; container from its debug build). Home paths and the user name in defaults are scrubbed; `container build --help` printed local paths and was dropped.
- `schemas.json`: 24 binaries. `scripts/check_schemas.py`: needle 22/22 and text 32/32 flags found in source, tar 22/22 in `man bsdtar`, ffmpeg 50/50 in `ffmpeg -h full` (`-s` and `-nostdin` dropped because this build's full help doesn't list them).
- Validator: 258/258 shared cases (`validator_cases.json`: 232 valid incl. 200 sampled from the dataset, 21 invalid, 5 same-after-normalizing). It found two real gaps while building the data (`git stash push -m` missing; `xargs -0` read as a number).
- Dataset: 6,531 train / 343 valid / 500 test, 21% Dutch, 0 validator failures, deterministic (data sha256 `16c020069265af8dc42b34e16ae403f540db01733e33f54ab035a4b935d83ea8`). Test holds out the last English and Dutch phrasing per intent and the last quarter of every slot pool.
- Mask check: Qwen3.5's template renders the user turn up to `<think>\n`, so the trained tokens are `</think>\n\n<command><|im_end|>\n`. The model learns to close an empty think block, so it works with thinking on or off.
- Dry run: peak memory 3.0 GB (RSS 2.3 GB), ~1.45 it/s.
- Full run started 21:13 in a Terminal tab: `caffeinate -i ./train.sh train`, 13,062 iters (2 epochs, batch 1, grad-accum 8 → 1,633 optimizer steps), lr 1e-4, LoRA rank 8 scale 20 on the last 8 layers. Val loss 2.906 → 0.290 at iter 800.
- Export route changed from the spec: `mlx_lm.fuse --dequantize` writes MLX tensor names (`language_model.model.*`) and bakes in the 4-bit rounding, so `scripts/merge_lora.py` adds the LoRA delta (scale · (a·b)ᵀ) to the original bf16 HF weights instead (62 layers, other 570 tensors byte-identical). Q8_0 GGUF via `convert_hf_to_gguf.py --no-mtp` = 2.0 GB; loads and answers in brew llama-server build 12977.
- LvW-harness: branch `nl2cmd` in a scratch clone (local checkout untouched): `src/nl2cmd/{validate.ts,schemas.json,suggest.ts}`, `src/tools/nl2cmd.ts` (offered only when the model is downloaded; suggests, `bash` runs), `lvw cmd` (always asks before running), llama-server slot `nl2cmd` on port 7891. 110/110 tests, typecheck clean.

## v1 result (2026-12-09 23:05, kept as history; test set since replaced)

- 13,062 iters (2 epochs) in 1 h 52 min, val loss 0.036, train loss ~0.001 (memorised).
- v1 test set: 4-bit adapter 80.4% exact / 96.4% valid (97.8% after retries); merged bf16 → Q8_0 GGUF 83.2% / 97.6% (98.2%), so the merge export is at least as good as the adapter; step 6400 (1 epoch) 79.8% ≈ final.
- Failures: unseen slot values copied wrong (`toml` → `tom`, `dotfiles.7z` → `site.7z`), invented ffmpeg output names, "back up" learned as `skyhold add` only, `rg -t python`.
- Causes in the data: 13 phrasings left out a slot the command used (now an error in build_dataset.py); the add intent said "back up … (just stage it)"; small slot pools; file types only shown as rg/fd names.
- Kept: `artifacts/v1/eval-*.json`, `logs/train-v1.log` (adapters and GGUF deleted 2026-12-10).

## v2 (started 2026-12-09 ~23:35)

- Fixes: phrasing assert; new intent `skyhold add {dir} && skyhold push` for "back up"; `rgtype`/`langext` pools shown as language names (Python → py), half lowercased; generated train-only values for 40 pools (`extra_pools`), test keeps the original held-out quarter.
- Data: 7,505 train / 395 valid / 500 test, 20.8% Dutch, sha256 `c25386c5ec8e7c2943528df30093c54ac821add1e1caa2e6268365ff2118196f`.
- Training: one epoch (7,505 iters), same flags.

## v2 epoch 1 result (2026-12-10 00:22), all on the v2 test set

| model | exact | normalized | binary | valid | valid after retries |
|---|---|---|---|---|---|
| base Qwen3.5-2B, no adapter | 1.2% | 1.8% | 17.4% | 20.2% | 29.6% |
| v1 GGUF (2 epochs, old data) | 82.0% | 82.4% | 96.4% | 97.6% | 98.6% |
| v2 epoch 1, 4-bit adapter | 80.2% | 81.0% | 93.0% | 96.6% | 98.2% |
| v2 epoch 1, bf16-merge GGUF | 76.6% | 78.4% | 92.4% | 96.6% | 98.0% |
| v2 epoch 1, fused GGUF | 81.0% | 81.8% | 93.4% | 96.6% | 98.8% |

- v2 fixed what the data fixes targeted (ffmpeg 96%, rg types, password variables) but lost intent mapping elsewhere (`rclone link`, `needle verify`, `rg -t f`): undertrained on the bigger data. Second epoch started ~00:55 from `adapters-v2e1/` (`--resume-adapter-file`, 7,505 iters, seed 1) into `adapters/`.
- Export: the LoRA learned corrections for the 4-bit weights, so it belongs on them. `export.sh` now runs `mlx_lm fuse --dequantize` and `scripts/fused_to_hf.py`, which puts the fused 2-D weights into the original HF files (MLX stores RMSNorm as HF + 1 and transposes conv1d, so those stay from HF). That GGUF matches the adapter (81.0% vs 80.2%); the bf16 merge (`scripts/merge_lora.py`, kept for reference) scored 76.6%. On v1 the bf16 merge had beaten its adapter (83.2 vs 80.4), so "the LoRA learned 4-bit corrections" is a likely reason, not a proven one.
- Kept: `artifacts/v2e1/` evals, `logs/train-v2e1.log` (adapters and GGUFs deleted 2026-12-10).

## Final: v2 after 2 epochs (2026-12-10 02:03), published

| model (v2 test set) | exact | normalized | binary | valid | valid after retries |
|---|---|---|---|---|---|
| v2 2 epochs, MLX adapter | 84.0% | 84.4% | 97.0% | 96.2% | 98.4% |
| v2 2 epochs, fused Q8_0 GGUF (published) | 84.2% | 84.4% | 96.8% | 96.2% | 98.8% |

- Val loss 0.014. GGUF 2,012,010,144 bytes, sha256 `27e61bdbf08fa678c4edd82a9276a5a90ed5e31570555370ea0b62ab4820d749`.
- Weakest: rg 57% / fd 72% exact (held-out search words shortened or dropped), skyhold 82% valid first try. v1 had higher raw validity (97.6%) but lower exact match.
- transformers: the base config stops on `<|endoftext|>` only, so `fused_to_hf.py` writes a `generation_config.json` with `<|im_end|>` too.
- Published 2026-12-10, all public, Apache-2.0: GitHub Gitguy268/cli-copilot (CI green); HF Lucasgitguy-co/LvW-CLI-Copilot-2B (bf16 + `adapter/`), -GGUF, dataset cli-copilot-commands. Checked after upload: transformers snippet from the Hub, `llama-server -hf …:Q8_0`, `load_dataset` (7505/395/500), HF sha256 = SHA256SUMS.
- LvW-harness PR #10 (branch `nl2cmd`, not merged): real `lvw model pull` + `lvw cmd` against the published GGUF, including the yes-path in a pseudo-terminal; 110/110 tests.
- Local only (not in git): `adapters/` (final), `artifacts/v1/` and `artifacts/v2e1/` (eval JSONs only), `models/` (base, 4-bit, fused export). The v1 and v2-epoch-1 adapters and GGUFs and the `lvw-home/` test pull were deleted on 2026-12-10 at the user's request.

## Next

Nothing required. Ideas for a v3: more rg/fd search-word phrasings, more rows for the rarer skyhold subcommands, a "back up … and verify it" intent (`add && push && verify`).
