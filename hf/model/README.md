---
license: apache-2.0
base_model: Qwen/Qwen3.5-2B
language: [en, nl]
pipeline_tag: text-generation
library_name: transformers
datasets: [Lucasgitguy-co/cli-copilot-commands]
tags: [shell, cli, command-generation, nl2bash, qlora, mlx]
---

# LvW-CLI-Copilot-2B

Qwen3.5-2B fine-tuned to turn a plain English or Dutch request into one exact shell command for my terminal tools ([skyhold](https://github.com/Gitguy268/skyhold), [needle](https://github.com/Gitguy268/needle), [container](https://github.com/Gitguy268/container), [textarea-cli](https://github.com/Gitguy268/textarea-cli), [pakket](https://github.com/Gitguy268/pakket)) and rclone, ffmpeg, git, tar, fd and rg.

This repo holds the full model (bf16 safetensors, same layout as the base; its linear and embedding weights are the dequantized 4-bit base plus the LoRA, because the adapter was trained on the 4-bit model) and the LoRA adapter in `adapter/` (MLX format, trained on the 4-bit MLX conversion of the base). The Q8_0 GGUF is in [LvW-CLI-Copilot-2B-GGUF](https://huggingface.co/Lucasgitguy-co/LvW-CLI-Copilot-2B-GGUF). Code, validator and data builder: [Gitguy268/cli-copilot](https://github.com/Gitguy268/cli-copilot).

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

## Prompt

The model was trained on one fixed instruction line. Send it exactly like this, with thinking off:

```text
Translate the request into one shell command. Output only the command.

Request: list my skyhold remotes
```

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

repo = "Lucasgitguy-co/LvW-CLI-Copilot-2B"
tok = AutoTokenizer.from_pretrained(repo)
model = AutoModelForCausalLM.from_pretrained(repo, dtype="auto")

prompt = "Translate the request into one shell command. Output only the command.\n\nRequest: list my skyhold remotes"
ids = tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True,
                              enable_thinking=False, return_tensors="pt", return_dict=True)
out = model.generate(**ids, max_new_tokens=80, do_sample=False)
print(tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip())
# skyhold status --json | jq -r '.remotes[].name'
```

`AutoModelForCausalLM` loads the text model only; the vision tower from the base is still in the files but was not trained.

## Check before you run

The model can still be wrong, and a wrong command can delete files. Run every answer through the validator from the GitHub repo (`python validate.py "<command>"`), which rejects any binary, subcommand or flag the tools don't have, and read the command before running it. [LvW-harness](https://github.com/Gitguy268/LvW-harness) (`lvw cmd`) does both: it retries until the validator passes and always asks before running.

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

## Training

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

The first run (v1) scored well but copied unseen names wrongly (`toml` became `tom`), invented ffmpeg output names and read "back up" as staging only. Those came from my data: 13 phrasings left out a value their command used, one phrasing said "back up" for `skyhold add`, and the slot pools were small. `build_dataset.py` now stops on a phrasing that leaves a value out, and the train side of each pool has generated values so the model has to copy from the request. [PROGRESS.md](https://github.com/Gitguy268/cli-copilot/blob/main/PROGRESS.md) has the full log.

</details>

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

Apache-2.0, like the base model [Qwen/Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) (Alibaba Cloud). The training data is synthetic, written from templates.
