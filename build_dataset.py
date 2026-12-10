"""Build data/{train,valid,test}.jsonl from intents.py. Deterministic (fixed seed).

Every command must pass validate.py or the build fails. Test rows use held-out phrasings (the last English
and Dutch phrasing of an intent, when it has enough) or held-out slot values (the last quarter of each pool),
so test is not a near-copy of train.
"""
import hashlib
import json
import random
import re
import string
import sys
from collections import Counter
from pathlib import Path

from intents import I, POOLS, extra_pools
from validate import validate

ROOT = Path(__file__).resolve().parent
SEED = 20261209
TRAIN_PER_INTENT = 30
TEST_SIZE = 500
VALID_FRAC = 0.05
NL_SHARE = 0.2
PROMPT = "Translate the request into one shell command. Output only the command.\n\nRequest: {}"
# "how do I" / "can you" only read right before an imperative verb; Dutch imperatives take no such prefix
EN_PREFIX = ["", "", "", "please ", "can you ", "how do I ", "I want to ", "quick: "]
EN_PLAIN = ["", "", "", "quick: "]
NL_PREFIX = ["", "", "", "graag: ", "snel: "]
VERBS = set("""add apply archive back bring change check clear commit compare compress connect convert copy count
create cut decrypt delete download drive dry draw empty encrypt exec export extract fetch find follow force free
get go grab install jump kill list loop make mirror move mute normalize open pack play preview print pull push put
queue raise re-encode recover register remove remux resample resize restore resume rip run save scale scan search
set shallow show shrink shuffle skip stage start stash stop switch sync take tar tar.gz tell throw trim turn
uncommit undo unpack unstage untar update upload use zip""".split())


def split_pool(values):
    cut = max(1, len(values) - max(1, len(values) // 4))
    return values[:cut], values[cut:]


def build_pools():
    """train = the pool's first three quarters + generated values; test = the held-out last quarter only."""
    extra = extra_pools(random.Random(SEED + 1))
    out = {}
    for k, v in POOLS.items():
        train, test = split_pool(v)
        held = {x if isinstance(x, str) else x[0] for x in test}
        out[k] = (train + [x for x in extra.get(k, []) if x not in held and x not in train], test)
    return out


POOL_SPLIT = build_pools()


def show(value, rng):
    """(command form, spoken form) pairs: the request names Python, the command says py."""
    if isinstance(value, str):
        return value, value
    cmd, text = value
    return cmd, (text.lower() if rng.random() < 0.5 else text)


def slots_of(s):
    return [f for _, f, _, _ in string.Formatter().parse(s) if f]


def held_out_phrasings(phr, need):
    """Last phrasing is test-only when the intent has at least `need` of them."""
    return (phr[:-1], phr[-1:]) if len(phr) >= need else (phr, [])


def render(rng, it, split):
    en_train, en_test = held_out_phrasings(it["en"], 3)
    nl_train, nl_test = held_out_phrasings(it["nl"], 2)
    dutch = bool(it["nl"]) and rng.random() < NL_SHARE
    slots = sorted(set(slots_of(it["cmd"])) | {s for p in it["en"] + it["nl"] for s in slots_of(p)})
    if split == "test":
        # held-out phrasing, held-out slot values, or both
        mode = rng.choice(["phrase", "slots", "both"])
        if mode != "slots" and not (nl_test if dutch else en_test):
            mode = "slots"
        if mode == "slots" and not slots:
            return None
        phrasings = (nl_test if dutch else en_test) if mode != "slots" else (nl_train if dutch else en_train)
        picked = {s: rng.choice(POOL_SPLIT[s][1] if mode != "phrase" else POOL_SPLIT[s][0]) for s in slots}
    else:
        phrasings = nl_train if dutch else en_train
        picked = {s: rng.choice(POOL_SPLIT[s][0]) for s in slots}
    shown = {s: show(v, rng) for s, v in picked.items()}
    values = {s: c for s, (c, _) in shown.items()}
    spoken = {s: t for s, (_, t) in shown.items()}
    if not phrasings:
        return None
    text = rng.choice(phrasings).format(**spoken)
    first = text.split()[0].lower()
    prefix = rng.choice(NL_PREFIX if dutch else EN_PREFIX if first in VERBS else EN_PLAIN)
    if prefix:
        text = prefix + text[0].lower() + text[1:]
    cmd = it["cmd"].format(**values)
    return {"prompt": PROMPT.format(text), "completion": cmd,
            "meta": {"tool": it["tool"], "cat": it["cat"], "lang": "nl" if dutch else "en"}}


def build():
    rng = random.Random(SEED)
    bad = []
    for it in I:
        for s in set(slots_of(it["cmd"])) | {s for p in it["en"] + it["nl"] for s in slots_of(p)}:
            if s not in POOLS:
                bad.append(f"unknown slot {s} in {it['cmd']}")
        for p in it["en"] + it["nl"]:  # a request must name everything its command contains
            if set(slots_of(it["cmd"])) - set(slots_of(p)):
                bad.append(f"phrasing leaves out {set(slots_of(it['cmd'])) - set(slots_of(p))}: {p}")
    if bad:
        sys.exit("\n".join(bad))

    test, seen_test = [], set()
    attempts = 0
    while len(test) < TEST_SIZE and attempts < 50000:
        attempts += 1
        row = render(rng, rng.choice(I), "test")
        if row and row["prompt"] not in seen_test:
            seen_test.add(row["prompt"])
            test.append(row)

    rows, seen = [], set(seen_test)
    for it in I:
        for _ in range(TRAIN_PER_INTENT * 3):
            if sum(1 for r in rows if r["_i"] == id(it)) >= TRAIN_PER_INTENT:
                break
            row = render(rng, it, "train")
            if row and row["prompt"] not in seen:
                seen.add(row["prompt"])
                row["_i"] = id(it)
                rows.append(row)
    for r in rows:
        del r["_i"]

    errors = [(r["completion"], e) for r in rows + test for e in validate(r["completion"])]
    if errors:
        for cmd, e in errors[:40]:
            print(f"INVALID {cmd!r}: {e}")
        sys.exit(f"{len(errors)} validator errors; nothing written")

    rng.shuffle(rows)
    n_valid = int(len(rows) * VALID_FRAC)
    valid, train = rows[:n_valid], rows[n_valid:]
    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    digest = hashlib.sha256()
    for name, part in (("train", train), ("valid", valid), ("test", test)):
        with open(out / f"{name}.jsonl", "w") as f:
            for r in part:
                line = json.dumps({"prompt": r["prompt"], "completion": r["completion"]}, ensure_ascii=False)
                f.write(line + "\n")
                digest.update(line.encode())
        # metadata beside the data (mlx-lm reads only prompt/completion)
        with open(out / f"{name}.meta.jsonl", "w") as f:
            for r in part:
                f.write(json.dumps(r["meta"]) + "\n")
    stats(train, valid, test)
    print("sha256", digest.hexdigest())


def stats(train, valid, test):
    total = len(train) + len(valid)
    print(f"train {len(train)}  valid {len(valid)}  test {len(test)}  (train+valid {total})")
    for name, part in (("train+valid", train + valid), ("test", test)):
        langs = Counter(r["meta"]["lang"] for r in part)
        cats = Counter(r["meta"]["cat"] for r in part)
        tools = Counter(r["meta"]["tool"] for r in part)
        print(f"{name}: nl {langs['nl'] / len(part):.1%}  cats {dict(cats)}")
        print(f"  tools {dict(sorted(tools.items()))}")
    leak = {r["prompt"] for r in train + valid} & {r["prompt"] for r in test}
    assert not leak, f"{len(leak)} test prompts also in train"


if __name__ == "__main__":
    build()
