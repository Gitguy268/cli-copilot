"""Check a shell command against schemas.json: known binaries, subcommands and flags only.

    python validate.py "fd -e py | xargs rg -l TODO"     # prints errors, exit 1 if any
    python validate.py --self-test                        # runs validator_cases.json

parse(cmd) -> (segments, errors); each segment is
    {"bin": str, "path": [subcommands], "flags": [(canonical flag, value or None)], "args": [positionals]}
"""
import json
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMAS = json.loads((ROOT / "schemas.json").read_text())
OPERATORS = {"|", "||", "&&", ";", "&"}
REDIRECTS = {">", ">>", "<", "2>", "2>>", "&>"}


def tokenize(cmd):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars="|&;<>")
    lex.whitespace_split = True
    return list(lex)


def lookup(node, name):
    """The spelling as given, or None. ffmpeg-style stream specifiers (-c:v) fall back to their base."""
    flags = node["flags"]
    if name in flags:
        return name
    base = name.split(":", 1)[0]
    if base != name and base in node.get("spec", []) and base in flags:
        return base
    return None


def parse_segment(tokens, errors, schemas=SCHEMAS):
    """Parse one simple command (no operators). Returns the segment dict and any nested commands' segments."""
    nested = []
    if not tokens:
        errors.append("empty command")
        return None, nested
    binary = tokens[0]
    if binary not in schemas:
        errors.append(f"unknown command: {binary}")
        return None, nested
    root = schemas[binary]
    node, path, flags, args = root, [], [], []
    canon = root.get("canon", {})
    level_args = 0  # positionals seen at the current subcommand level
    i = 1
    while i < len(tokens):
        tok = tokens[i]
        stop = node.get("stop_after_positionals")
        if stop is not None and level_args >= stop:
            args += tokens[i:]
            break
        if tok == "--":
            args += tokens[i + 1:]
            break
        if tok in REDIRECTS:
            i += 2
            continue
        if tok.startswith("-") and len(tok) > 1 and (lookup(node, tok) or not tok[1:].replace(".", "").isdigit()):
            if tok.startswith("--"):
                name, eq, val = tok.partition("=")
                known = lookup(node, name)
                if not known:
                    errors.append(f"{binary}{' ' + ' '.join(path) if path else ''}: unknown flag {name}")
                    i += 1
                    continue
                if known in root.get("rest_command", []):  # fd --exec CMD...: the rest is a command
                    flags.append((canon.get(known, known), None))
                    nested.append(tokens[i + 1:])
                    break
                if node["flags"][known]:
                    if not eq:
                        if i + 1 >= len(tokens) or tokens[i + 1] in OPERATORS:
                            errors.append(f"{binary}: {name} needs a value")
                            i += 1
                            continue
                        val = tokens[i + 1]
                        i += 1
                elif eq and val not in ("true", "false"):
                    errors.append(f"{binary}: {name} takes no value")
                flags.append((canon.get(known, known), val if node["flags"][known] else None))
                i += 1
                continue
            # single dash: an exact name (-x, -hide_banner, -c:v), or a cluster (-czf)
            known = lookup(node, tok)
            if known in root.get("rest_command", []):
                flags.append((canon.get(known, known), None))
                nested.append(tokens[i + 1:])
                break
            if known:
                val = None
                if node["flags"][known]:
                    if i + 1 >= len(tokens) or tokens[i + 1] in OPERATORS:
                        errors.append(f"{binary}: {tok} needs a value")
                        i += 1
                        continue
                    val = tokens[i + 1]
                    i += 1
                flags.append((canon.get(known, known), val))
                i += 1
                continue
            if root.get("clusters") and len(tok) > 2:
                ok = True
                for j, ch in enumerate(tok[1:], start=1):
                    f = "-" + ch
                    if f not in node["flags"]:
                        errors.append(f"{binary}: unknown flag {f} in {tok}")
                        ok = False
                        break
                    if node["flags"][f]:  # value: rest of the token, else the next token
                        rest = tok[j + 1:]
                        if not rest:
                            if i + 1 >= len(tokens) or tokens[i + 1] in OPERATORS:
                                errors.append(f"{binary}: {f} needs a value")
                                ok = False
                                break
                            rest = tokens[i + 1]
                            i += 1
                        flags.append((canon.get(f, f), rest))
                        break
                    flags.append((canon.get(f, f), None))
                i += 1
                continue
            errors.append(f"{binary}{' ' + ' '.join(path) if path else ''}: unknown flag {tok}")
            i += 1
            continue
        # positional: maybe a subcommand
        subs = node.get("subcommands", {})
        if subs and level_args == 0:
            name = node.get("aliases", {}).get(tok, tok)
            if name in subs:
                node = subs[name]
                path.append(name)
                i += 1
                continue
            if not node.get("positional_root"):
                errors.append(f"{binary}{' ' + ' '.join(path) if path else ''}: unknown subcommand {tok}")
                return None, nested
        args.append(tok)
        level_args += 1
        if binary == "xargs":  # the rest is the command xargs runs
            nested.append(tokens[i:])
            args.pop()
            break
        i += 1
    return {"bin": binary, "path": path, "flags": flags, "args": args}, nested


def parse(cmd, schemas=SCHEMAS):
    errors = []
    try:
        tokens = tokenize(cmd)
    except ValueError as e:
        return [], [f"cannot split: {e}"]
    if not tokens:
        return [], ["empty command"]
    segments = []
    pending = [tokens]
    while pending:
        toks = pending.pop(0)
        cur = []
        for t in toks + ["|"]:
            if t in OPERATORS:
                if cur:
                    seg, nested = parse_segment(cur, errors, schemas)
                    if seg:
                        segments.append(seg)
                    pending += [n for n in nested if n]
                cur = []
            else:
                cur.append(t)
    return segments, errors


def validate(cmd, schemas=SCHEMAS):
    return parse(cmd, schemas)[1]


def normalize(cmd):
    """Order-free form for normalized exact match: per segment, binary + subcommands + flag set + positionals."""
    segments, errors = parse(cmd)
    if errors:
        return None
    return tuple((s["bin"], tuple(s["path"]), frozenset(s["flags"]), tuple(s["args"])) for s in segments)


def self_test():
    cases = json.loads((ROOT / "validator_cases.json").read_text())
    bad = 0
    for c in cases["valid"]:
        errs = validate(c)
        if errs:
            bad += 1
            print(f"FAIL valid rejected: {c!r}: {errs}")
    for c in cases["invalid"]:
        if not validate(c):
            bad += 1
            print(f"FAIL invalid accepted: {c!r}")
    for a, b in cases["same"]:
        if normalize(a) != normalize(b) or normalize(a) is None:
            bad += 1
            print(f"FAIL not same: {a!r} vs {b!r}")
    n = len(cases["valid"]) + len(cases["invalid"]) + len(cases["same"])
    print(f"{n - bad}/{n} validator cases pass")
    return bad == 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(0 if self_test() else 1)
    errs = validate(" ".join(sys.argv[1:]))
    for e in errs:
        print(e)
    sys.exit(1 if errs else 0)
