---
license: apache-2.0
language: [en, nl]
task_categories: [text-generation]
tags: [shell, cli, command-generation, nl2bash, synthetic]
size_categories: [1K<n<10K]
configs:
  - config_name: default
    data_files:
      - split: train
        path: train.jsonl
      - split: validation
        path: valid.jsonl
      - split: test
        path: test.jsonl
---

# cli-copilot-commands

Plain English and Dutch requests paired with one exact shell command, for my terminal tools ([skyhold](https://github.com/Gitguy268/skyhold), [needle](https://github.com/Gitguy268/needle), [container](https://github.com/Gitguy268/container), [textarea-cli](https://github.com/Gitguy268/textarea-cli), [pakket](https://github.com/Gitguy268/pakket)) and rclone, ffmpeg, git, tar, fd and rg. It trained [LvW-CLI-Copilot-2B](https://huggingface.co/Lucasgitguy-co/LvW-CLI-Copilot-2B).

| Split | Rows |
|---|---|
| train | 7,505 |
| validation | 395 |
| test | 500 |

About 21% of the requests are Dutch.

## Format

`train.jsonl`, `valid.jsonl` and `test.jsonl` hold `{"prompt", "completion"}` rows, the format `mlx_lm lora` reads:

```json
{"prompt": "Translate the request into one shell command. Output only the command.\n\nRequest: please search for ALPHA in all Swift files", "completion": "rg -t swift 'ALPHA'"}
```

The matching `*.meta.jsonl` files have, per row, the tool, category (single, pipeline, safe, negative) and language, which `eval.py` uses for the per-group scores.

## How it was made

The data is synthetic, written by `build_dataset.py` in [Gitguy268/cli-copilot](https://github.com/Gitguy268/cli-copilot) from 318 intents. Each intent is a command template with English and Dutch phrasings, filled from slot pools (paths, remotes, file names, artists and so on). Every command passes a validator that knows each tool's real subcommands and flags, read from their `--help` output, or the build stops. The build is seeded, so running it again gives the same files.

The test split holds back the last English and Dutch phrasing of every intent and the last quarter of every slot pool, so its requests are worded and filled differently from training.

## Limits

- Requests are template-made, so they are tidier than what people type.
- Only the 11 tools above plus the pipe helpers (xargs, jq, head, tail, sort, uniq, wc, grep) appear.
- Each request has one reference command; other correct commands exist.

## Licence

Apache-2.0. No third-party text is included.
