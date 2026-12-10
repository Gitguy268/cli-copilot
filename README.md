<div align="center">

# cli-copilot

A 2B model that turns a plain request into one exact command for my terminal tools, and a validator that rejects any flag those tools don't have.

[Model](https://huggingface.co/Lucasgitguy-co/LvW-CLI-Copilot-2B) · [GGUF](https://huggingface.co/Lucasgitguy-co/LvW-CLI-Copilot-2B-GGUF) · [Dataset](https://huggingface.co/datasets/Lucasgitguy-co/cli-copilot-commands) · [Results](#results) · [How it's built](#how-its-built) · [Limits](#limits)

![licence](https://img.shields.io/badge/licence-Apache--2.0-blue) ![base](https://img.shields.io/badge/base-Qwen3.5--2B-purple) ![gguf](https://img.shields.io/badge/GGUF-Q8__0%202.0%20GB-orange) ![ci](https://github.com/Gitguy268/cli-copilot/actions/workflows/ci.yml/badge.svg)

</div>

```text
$ lvw cmd "back up ~/Photos to my skyhold vault"
skyhold add ~/Photos && skyhold push
```

Real answers from the published Q8_0 GGUF (greedy, first try):

| Request | Command |
|---|---|
| back up ~/Photos to my skyhold vault | `skyhold add ~/Photos && skyhold push` |
| zoek naar TODO in alle python-bestanden | `rg -t py 'TODO'` |
| sync ~/Photos to b2:photos, dry run first | `rclone sync ~/Photos b2:photos --dry-run` |
| shuffle play ~/Music at volume 60 with needle | `needle play --shuffle --volume 60 ~/Music` |
| run an ubuntu shell in a container right here | `container here ubuntu bash` |
| find all Go files that mention context.Background | `fd -e go \| xargs rg -l 'context.Background'` |
| toon de laatste 5 commits op één regel | `git log --oneline -n 5` |
| make a 7z of ~/thesis | `pakket compress --format 7z --output ~/thesis --output-structure ~/thesis --checksums --format 7z ~/thesis`, rejected by the validator: `--output-structure` and `--checksums` don't exist |

The last row is why the validator exists: LvW-harness throws that answer away and samples again.

It knows [skyhold](https://github.com/Gitguy268/skyhold), [needle](https://github.com/Gitguy268/needle), [container](https://github.com/Gitguy268/container) (with `here` and `dash`), [textarea-cli](https://github.com/Gitguy268/textarea-cli) (`text`) and [pakket](https://github.com/Gitguy268/pakket), plus rclone, ffmpeg, git, tar, fd and rg. It also handles pipes through xargs, jq, head, sort, wc and grep. Requests can be in English or Dutch.

## Use it

With [LvW-harness](https://github.com/Gitguy268/LvW-harness), which checks every answer and asks before running (`lvw cmd` is in [PR #10](https://github.com/Gitguy268/LvW-harness/pull/10) until it's merged):

```sh
lvw model pull hf:Lucasgitguy-co/LvW-CLI-Copilot-2B-GGUF:Q8_0
lvw cmd "zoek naar TODO in alle python-bestanden"
```

With plain llama.cpp:

```sh
llama-server -hf Lucasgitguy-co/LvW-CLI-Copilot-2B-GGUF:Q8_0 --jinja --port 7891
curl -s 127.0.0.1:7891/v1/chat/completions -H 'Content-Type: application/json' -d '{
  "messages": [{"role": "user", "content": "Translate the request into one shell command. Output only the command.\n\nRequest: list my skyhold remotes"}],
  "temperature": 0, "chat_template_kwargs": {"enable_thinking": false}}'
```

The prompt has to start with that exact instruction line, because the model was trained on it. Check what comes back before you run it:

```sh
python validate.py "rclone sync ~/Photos b2:photos --dry-run -P"   # prints problems, exit 1 if any
```

## Results

500 held-out test requests (`data/test.jsonl`, 21% Dutch). Their wording and slot values never appear in training. Every model below was scored on this same set with `eval.py`, greedy decoding, thinking off.

| Model | Exact | Normalized | Right binary | Right subcommand | Valid flags | Valid after retries |
|---|---|---|---|---|---|---|
| Qwen3.5-2B, no fine-tune | 1.2% | 1.8% | 17.4% | 14.4% | 20.2% | 29.6% |
| v1 GGUF (2 epochs on the first data) | 82.0% | 82.4% | 96.4% | 95.2% | 97.6% | 98.6% |
| v2 after 1 epoch, GGUF | 81.0% | 81.8% | 93.4% | 91.8% | 96.6% | 98.8% |
| v2 after 2 epochs, MLX adapter | 84.0% | 84.4% | 97.0% | 95.6% | 96.2% | 98.4% |
| v2 after 2 epochs, Q8_0 GGUF (published) | 84.2% | 84.4% | 96.8% | 95.4% | 96.2% | 98.8% |

Exact means the same string as the reference. Normalized compares the parsed binary, subcommand, flag set and arguments, so flag order and `--x=v` versus `--x v` don't count. Valid flags means the validator found no unknown binary, subcommand or flag. Valid after retries is what LvW-harness gets by sampling up to three more answers at temperature 0.7 and keeping the first valid one. The model alone does not reach 100% valid; the harness never offers an invalid command to run.

<details>
<summary>Per language, category and tool (published GGUF)</summary>

| Group | n | Exact | Normalized | Right binary | Right subcommand | Valid flags | Valid after retries |
|---|---|---|---|---|---|---|---|
| en | 397 | 86.7% | 86.9% | 98.7% | 97.2% | 96.2% | 98.7% |
| nl | 103 | 74.8% | 74.8% | 89.3% | 88.3% | 96.1% | 99.0% |
| single | 352 | 85.5% | 85.5% | 97.7% | 96.0% | 96.3% | 98.9% |
| pipeline | 55 | 85.5% | 85.5% | 94.5% | 94.5% | 98.2% | 98.2% |
| safe | 56 | 83.9% | 85.7% | 96.4% | 94.6% | 92.9% | 98.2% |
| negative | 37 | 70.3% | 70.3% | 91.9% | 91.9% | 97.3% | 100.0% |
| container | 50 | 78.0% | 78.0% | 98.0% | 98.0% | 100.0% | 100.0% |
| fd | 25 | 72.0% | 72.0% | 100.0% | 100.0% | 96.0% | 100.0% |
| ffmpeg | 50 | 96.0% | 96.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| git | 58 | 79.3% | 81.0% | 100.0% | 100.0% | 94.8% | 100.0% |
| needle | 56 | 94.6% | 94.6% | 98.2% | 96.4% | 98.2% | 100.0% |
| pakket | 50 | 94.0% | 94.0% | 100.0% | 98.0% | 100.0% | 100.0% |
| rclone | 72 | 94.4% | 94.4% | 95.8% | 95.8% | 97.2% | 98.6% |
| rg | 54 | 57.4% | 57.4% | 90.7% | 90.7% | 94.4% | 100.0% |
| skyhold | 49 | 75.5% | 75.5% | 87.8% | 79.6% | 81.6% | 89.8% |
| tar | 14 | 92.9% | 92.9% | 100.0% | 100.0% | 100.0% | 100.0% |
| text | 22 | 95.5% | 95.5% | 100.0% | 95.5% | 100.0% | 100.0% |

Categories: single commands, pipelines (`fd | xargs rg`, `needle --json | jq`, `&&` chains), safe variants (dry runs, listing before deleting), and negatives that look like another tool's job (`pakket` versus `tar`, `fd -e` versus `rg -t`).

</details>

## How it's built

| Step | File | What happens |
|---|---|---|
| Flag lists | `scripts/capture_help.sh`, `scripts/make_schemas.py` | Every tool's `--help`, per subcommand, is saved in `help/` and parsed into `schemas.json` (24 binaries). needle and text use Go's `flag` package, whose help can't be parsed, so their tables are written by hand. So are tar (the flags bsdtar and GNU tar share), ffmpeg and the pipe helpers. `scripts/check_schemas.py` confirms each hand-written flag exists in the tool's source or manual |
| Validator | `validate.py` | Splits the command like a POSIX shell, follows pipes, `&&`, `xargs` and `fd -x`, and checks every binary, subcommand and flag, including combined short flags (`tar -czf`) and ffmpeg stream specifiers (`-c:v`). `validator_cases.json` holds 258 cases; LvW-harness runs the same file against its TypeScript port |
| Data | `intents.py`, `build_dataset.py` | 318 intents, each a command template with English and Dutch phrasings, filled from slot pools. Every command must pass the validator or the build stops. The test split holds back the last phrasing of each intent and the last quarter of every slot pool, so test requests are worded and filled differently from training |
| Training | `train.sh` | 4-bit MLX QLoRA on a 16 GB MacBook Air M4 |
| Export | `export.sh`, `scripts/fused_to_hf.py` | `mlx_lm fuse --dequantize` puts the LoRA on the dequantized 4-bit weights it was trained against. The fused linear and embedding weights go back into the original Hugging Face files (MLX stores the norms as weight + 1 and transposes conv1d, so those stay as they were), then llama.cpp converts to Q8_0 |
| Scores | `eval.py` | Runs the 500 test requests through MLX or a llama-server |

<details>
<summary>Training details</summary>

| Setting | Value |
|---|---|
| Base | [Qwen/Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) at revision `15852e8`, converted to 4-bit MLX (group size 64) |
| Method | LoRA on the last 8 layers, rank 8, scale 20, 2.8M trainable parameters (0.15%) |
| Data | 7,505 train and 395 validation rows, prompt masked (`--mask-prompt`) |
| Batch | 1, gradient accumulation 8, max length 512, gradient checkpointing |
| Schedule | 2 epochs (15,010 iterations), run as two 1-epoch runs (the second resumed from the first with seed 1), learning rate 1e-4, checkpoint every 200 iterations |
| Hardware | MacBook Air M4, 16 GB, fanless; about 3 GB peak memory, about one hour per epoch |
| Validation loss | 2.59 at the start, 0.013 after epoch 1, 0.014 after epoch 2 |

The chat template opens a `<think>` block at the end of the prompt, so the model learned to close an empty one before the command. It works with thinking on or off. `eval.py` and LvW-harness turn it off.

The first run (v1) scored well but copied unseen names wrongly (`toml` became `tom`), invented ffmpeg output names and read "back up" as staging only. Those came from my data: 13 phrasings left out a value their command used, one phrasing said "back up" for `skyhold add`, and the slot pools were small. `build_dataset.py` now stops on a phrasing that leaves a value out, and the train side of each pool has generated values so the model has to copy from the request. `PROGRESS.md` has the full log.

</details>

<details>
<summary><b>Rebuild everything</b></summary>

```sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # Apple silicon
scripts/capture_help.sh             # needs the tools on PATH (SKYHOLD=, CONTAINER= for local builds)
python scripts/make_schemas.py && python scripts/check_schemas.py
python validate.py --self-test
python build_dataset.py
./train.sh convert && ./train.sh train
./export.sh
python eval.py mlx --adapter adapters --name adapter
llama-server -m artifacts/LvW-CLI-Copilot-2B-Q8_0.gguf --jinja --port 7891 &
python eval.py gguf --name gguf-q8_0
```

`export.sh` expects a llama.cpp checkout (`LLAMA_CPP`) and a Python with torch and transformers (`GGUF_PY`).

</details>

## Limits

- Search words and names the model hasn't seen still go wrong sometimes, mostly in rg and fd (57% and 72% exact): `unwrap` shortened to `un`, `toml` to `tom`, or the search word dropped. Read the command before you run it.
- skyhold is the weakest tool for valid flags (82% first try, 90% after retries). It invents flags like `skyhold init --name` for subcommands with few training rows.
- "back up … and verify it" gives `skyhold add … && skyhold verify` without the `push`.
- The validator accepts any first word after `pakket`, because pakket's root command takes file arguments. An invented pakket subcommand (`pakket release.tar.gz && pakket add …`) can pass as checked.
- The validator checks names, not meaning. `text export -f markdown` passes even though the format is `md`, and a wrong but real flag passes too.
- Only the flags in `schemas.json` count. ffmpeg, git and rclone have a curated common subset, so a real flag outside it is rejected.
- The container schema comes from a debug build of my fork. `scripts/capture_help.sh` has only been run on macOS.
- Requests outside these 11 tools and the pipe helpers get a best guess, often a wrong tool.

## Licence

Apache-2.0, see [LICENSE](LICENSE). The model is a fine-tune of [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) (Apache-2.0, Alibaba Cloud). The `help/` captures are the tools' own text, used for their flag names only. See [NOTICE](NOTICE). [CONTRIBUTING](CONTRIBUTING.md) explains how to add a tool, and [SECURITY](SECURITY.md) how to report a validator bypass.
