---
license: apache-2.0
base_model: Lucasgitguy-co/LvW-CLI-Copilot-2B
language: [en, nl]
pipeline_tag: text-generation
library_name: gguf
tags: [gguf, llama.cpp, shell, cli, command-generation, nl2bash]
---

# LvW-CLI-Copilot-2B-GGUF

Q8_0 GGUF of [LvW-CLI-Copilot-2B](https://huggingface.co/Lucasgitguy-co/LvW-CLI-Copilot-2B): Qwen3.5-2B fine-tuned to turn a plain English or Dutch request into one exact shell command for my terminal tools ([skyhold](https://github.com/Gitguy268/skyhold), [needle](https://github.com/Gitguy268/needle), [container](https://github.com/Gitguy268/container), [textarea-cli](https://github.com/Gitguy268/textarea-cli), [pakket](https://github.com/Gitguy268/pakket)) and rclone, ffmpeg, git, tar, fd and rg. Code and validator: [Gitguy268/cli-copilot](https://github.com/Gitguy268/cli-copilot).

| File | Size | Notes |
|---|---|---|
| `LvW-CLI-Copilot-2B-Q8_0.gguf` | 2.0 GB | Text model only (no vision tower, no MTP head). Checksum in `SHA256SUMS` |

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

## Run it

With [LvW-harness](https://github.com/Gitguy268/LvW-harness), which validates every answer, retries, and asks before running:

```sh
lvw model pull hf:Lucasgitguy-co/LvW-CLI-Copilot-2B-GGUF:Q8_0
lvw cmd "zoek naar TODO in alle python-bestanden"
```

With llama.cpp:

```sh
llama-server -hf Lucasgitguy-co/LvW-CLI-Copilot-2B-GGUF:Q8_0 --jinja --port 7891
curl -s 127.0.0.1:7891/v1/chat/completions -H 'Content-Type: application/json' -d '{
  "messages": [{"role": "user", "content": "Translate the request into one shell command. Output only the command.\n\nRequest: list my skyhold remotes"}],
  "temperature": 0, "chat_template_kwargs": {"enable_thinking": false}}'
```

The prompt has to start with that exact instruction line. Check every answer with `python validate.py "<command>"` from the GitHub repo before you run it.

## Results

500 held-out test requests (`test` split of [cli-copilot-commands](https://huggingface.co/datasets/Lucasgitguy-co/cli-copilot-commands), 21% Dutch). Their wording and slot values never appear in training. Every model below was scored on this same set with `eval.py` from the GitHub repo, greedy decoding, thinking off.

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

## Conversion

`mlx_lm fuse --dequantize` puts the LoRA on the dequantized 4-bit weights it was trained against; those weights go back into the original Hugging Face layout and llama.cpp's `convert_hf_to_gguf.py --no-mtp --outtype q8_0` writes the GGUF. Tested with llama.cpp build 12977 (Homebrew). After one epoch this route scored 81.0% exact against 76.6% for adding the LoRA to the bf16 original. My guess is that the adapter learned corrections for the 4-bit weights, but the bf16 route did beat its adapter once, on the first run, so that isn't proven.

## Limits

- Search words and names the model hasn't seen still go wrong sometimes, mostly in rg and fd (57% and 72% exact): `unwrap` shortened to `un`, `toml` to `tom`, or the search word dropped. Read the command before you run it.
- skyhold is the weakest tool for valid flags (82% first try, 90% after retries). It invents flags like `skyhold init --name` for subcommands with few training rows.
- "back up … and verify it" gives `skyhold add … && skyhold verify` without the `push`.
- The validator accepts any first word after `pakket`, because pakket's root command takes file arguments. An invented pakket subcommand (`pakket release.tar.gz && pakket add …`) can pass as checked.
- The validator checks names, not meaning. `text export -f markdown` passes even though the format is `md`, and a wrong but real flag passes too.
- Only the flags in `schemas.json` in the GitHub repo count. ffmpeg, git and rclone have a curated common subset, so a real flag outside it is rejected.
- The container schema comes from a debug build of my fork. The help capture script has only been run on macOS.
- Requests outside these 11 tools and the pipe helpers get a best guess, often a wrong tool.

## Licence

Apache-2.0, like the base model [Qwen/Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) (Alibaba Cloud).
