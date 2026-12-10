# Contributing

Thanks for helping with cli-copilot.

By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems privately: see [SECURITY.md](SECURITY.md).

## Wrong commands and new tools

Open an [issue](https://github.com/Gitguy268/cli-copilot/issues/new/choose) with the request, the command you got and the command you expected.

## Making a change

1. Fork the repository and create a branch from `main`.
2. For a new tool or subcommand, capture its help first, then rebuild the schema:

   ```sh
   scripts/capture_help.sh          # writes help/<tool>/<subcommand>.txt; add your tool to the script
   python scripts/make_schemas.py   # rebuilds schemas.json from help/ plus the hand tables
   python scripts/check_schemas.py  # hand-written flags must exist in the tool's source or docs
   ```

3. Add intents to `intents.py`: a command template plus English phrasings and, where you can, Dutch ones. Use the canonical form described at the top of that file.
4. Run the checks:

   ```sh
   python validate.py --self-test
   python build_dataset.py          # fails if any command does not validate
   ```

5. Commit the regenerated `schemas.json` and `data/` with your change, then open a pull request and fill in the template.

Training needs Apple silicon (`pip install -r requirements.txt`, then `./train.sh convert` and `./train.sh train`). You don't need to retrain for a pull request.
