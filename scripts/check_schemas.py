"""Ground the hand-written parts of schemas.json.

- needle and text (Go std flag, help not machine-readable): every flag must be a string literal in the
  tool's Go source. Source dirs: $NEEDLE_SRC, $TEXT_SRC (skipped when absent, e.g. in CI).
- tar and ffmpeg: every flag must appear in `man bsdtar` / `ffmpeg -h full` (skipped when absent).
The other tools' flags are parsed straight from the captured --help files, so they are grounded by construction.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = json.loads((ROOT / "schemas.json").read_text())


def all_flags(node):
    out = set(node["flags"])
    for sub in node.get("subcommands", {}).values():
        out |= all_flags(sub)
    return out


def check_source(tool, src):
    if not src or not Path(src).is_dir():
        print(f"skip {tool}: no source dir")
        return 0
    text = "".join(p.read_text(errors="replace") for p in Path(src).rglob("*.go")
                   if not p.name.startswith("._") and not p.name.endswith("_test.go"))
    missing = [f for f in sorted(all_flags(S[tool])) if f'"{f.lstrip("-")}"' not in text]
    for f in missing:
        print(f"ERROR {tool}: {f} not defined in {src}")
    print(f"{tool}: {len(all_flags(S[tool])) - len(missing)}/{len(all_flags(S[tool]))} flags found in source")
    return len(missing)


def check_doc(tool, cmd):
    try:
        doc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60).stdout
    except Exception:
        doc = ""
    if not doc.strip():
        print(f"skip {tool}: `{cmd}` gave nothing")
        return 0
    missing = [f for f in sorted(all_flags(S[tool]))
               if not re.search(r"(^|[\s,\[(])" + re.escape(f) + r"(?![\w-])", doc, re.M)]
    for f in missing:
        print(f"ERROR {tool}: {f} not in `{cmd}`")
    print(f"{tool}: {len(all_flags(S[tool])) - len(missing)}/{len(all_flags(S[tool]))} flags found in docs")
    return len(missing)


bad = 0
bad += check_source("needle", os.environ.get("NEEDLE_SRC", "/Volumes/SDrive/projects/needle"))
bad += check_source("text", os.environ.get("TEXT_SRC", "/Volumes/SDrive/projects/textarea/textarea-cli"))
bad += check_doc("tar", "man bsdtar 2>/dev/null | col -b")
bad += check_doc("ffmpeg", "ffmpeg -hide_banner -h full 2>/dev/null")
sys.exit(1 if bad else 0)
