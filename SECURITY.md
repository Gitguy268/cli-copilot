# Security policy

## Reporting a vulnerability

Please report security problems privately, not in a public issue.

Use GitHub's private reporting form: <https://github.com/Gitguy268/cli-copilot/security/advisories/new>

Say what you found and how to reproduce it. You should get a reply within a week. Please give the fix time to ship before you publish details.

## Scope

The most useful reports are about:

- a command that passes `validate.py` (or `validate.ts` in LvW-harness) although it uses a flag, subcommand or binary that is not in `schemas.json`;
- a way to make the validator accept a second command hidden in the first (quoting, operators, `xargs`, `fd --exec`);
- training data in `data/` that teaches a destructive command for a harmless request;
- the GitHub Actions workflow in this repository.

The validator checks names, not intent: a valid command can still delete files you meant to keep (`git clean -fd`, `rclone delete`, `skyhold release`). That is why LvW-harness always asks before it runs a generated command. Problems in the tools themselves belong with those projects.

## Supported versions

Only the latest version on the `main` branch and the newest model on Hugging Face are supported.
