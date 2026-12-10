"""Build schemas.json from the captured --help files in help/ plus hand tables for tools whose
help is not machine-readable (needle and text use Go's std flag; tar, ffmpeg and glue tools are curated).

Schema per binary:
  {"flags": {name: takes_value}, "subcommands": {name: {...same shape...}}, "aliases": {alias: name},
   "positional_root": bool,   # an unknown first word is a positional (file, note text), not an error
   "clusters": bool,          # short flags may be combined: tar -czf, rg -il
   "spec": [names]}           # flags that accept a stream specifier suffix: ffmpeg -c:v
Global flags of a binary are copied into every subcommand.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HELP = ROOT / "help"

OPT_LINE = re.compile(r"^ {0,6}(-\S.*)$")


def parse_help(text):
    """Return ({flag: takes_value}, {alias: canonical long name}) from cobra, swift-argument-parser,
    clap, git and pakket help text."""
    flags, canon = {}, {}
    for line in text.splitlines():
        m = OPT_LINE.match(line)
        if not m:
            continue
        head = re.split(r"\s{2,}", m.group(1).rstrip())[0]
        # rg style "-e PATTERN, --regexp=PATTERN" and swift "-w, --workdir, --cwd <dir>"
        parts = [p.strip() for p in head.split(", ")]
        if not all(p.startswith("-") for p in parts):
            continue
        takes = False
        names = []
        for p in parts:
            nm = re.match(r"(-{1,2}(?:\[no-\])?[A-Za-z0-9][\w.\-]*)(.*)", p)
            if not nm:
                continue
            name, rest = nm.group(1), nm.group(2).strip()
            # "[=...]" is an optional value; cobra "count" (rclone -v) takes none
            if rest and not rest.startswith("[=") and rest != "count":
                takes = True
            if "[no-]" in name:
                names += [name.replace("[no-]", ""), name.replace("[no-]", "no-")]
            else:
                names.append(name)
        names = [n for n in names if n not in ("-", "--")]
        if not names:
            continue
        longest = max([n for n in names if not n.startswith("--no-")] or names, key=len)
        for n in names:
            flags[n] = flags.get(n, False) or takes
            if n != longest and not longest.startswith("--no-"):
                canon[n] = longest
    return flags, canon


def from_help(tool):
    """Tree of subcommands from help/<tool>/<a>_<b>.txt files."""
    root = {"flags": {}, "subcommands": {}, "canon": {}}
    for f in sorted((HELP / tool).glob("*.txt")):
        if f.name.startswith("._"):
            continue
        flags, canon = parse_help(f.read_text(errors="replace"))
        root["canon"].update(canon)  # shortcut: one alias map per binary, fine while short names agree across subcommands
        if f.stem == "_root":
            root["flags"].update(flags)
            continue
        node = root
        for part in f.stem.split("_"):
            node = node["subcommands"].setdefault(part, {"flags": {}, "subcommands": {}})
        node["flags"].update(flags)
    return root


def node(flags=None, subs=None, **kw):
    n = {"flags": dict(flags or {}), "subcommands": dict(subs or {})}
    n.update(kw)
    return n


def F(*bools, values=()):
    """Shorthand: F("--json", "-q", values=["-o"]) -> {flag: takes_value}."""
    d = {b: False for b in bools}
    d.update({v: True for v in values})
    return d


def needle():
    player = F("--shuffle", values=["--backend", "--volume", "--repeat", "--art", "--fx", "--theme"])
    js = F("--json")
    client = {c: node(js) for c in ["toggle", "pause", "resume", "stop", "next", "prev", "seek", "vol",
                                    "shuffle", "repeat", "add", "clear", "remove", "jump", "status",
                                    "queue", "watch", "quit"]}
    subs = {
        "play": node({**player, **F("--tui")}),
        "daemon": node({**player, **F("--background")}),
        "index": node(),
        "list": node(F("--json", "--paths", values=["--search", "--artist", "--album", "--genre", "--limit", "--group"])),
        "art": node(F(values=["--mode", "--rows"])),
        "help": node(), "version": node(),
        **client,
    }
    return node({**player, **F("--headless", "--raw", "--version")}, subs,
                aliases={"ls": "list", "search": "list", "volume": "vol", "load": "add"},
                positional_root=True)


def text():
    subs = {
        "ls": node(F("--json", "--text")),
        "show": node(F("--json")),
        "edit": node(), "new": node(), "today": node(), "menu": node(), "help": node(), "version": node(),
        "tasks": node(F("--all", "--json")),
        "link": node(F("--ask", values=["-p"])),
        "open-link": node(F("--print", values=["-p"])),
        "export": node(F(values=["-f", "-o"])),
        "sync": node(F("--dry-run", "--vault", "--list", "--allow-removals", "--agent",
                       values=["--watch", "--add", "--path", "--folder", "--name", "--remove"])),
        "bridge": node(F("--no-targets", values=["--port", "--app", "--site"])),
        "agent": node(F("--force", values=["--label"]),
                      {s: node(F("--force", values=["--label"])) for s in ["install", "remove", "status"]}),
        "trash": node({}, {s: node() for s in ["ls", "restore", "empty", "rm"]}),
        "rm": node(), "config": node(),
        "transcribe": node(F(values=["--model", "--mmproj", "-l", "--timeout"])),
        "theme": node(F(values=["--accent", "--mode", "--paint"])),
    }
    return node({}, subs, aliases={"list": "ls", "search": "ls", "cat": "show"}, positional_root=True)


def tar():
    # The flag set bsdtar (macOS) and GNU tar (Linux) share.
    return node(F("-c", "-x", "-t", "-r", "-u", "-z", "-j", "-J", "-v", "-k", "-m", "-O", "-p", "-P",
                  "--lzma", "--zstd", values=["-f", "-C", "--exclude", "-T", "-X", "--strip-components"]),
                positional_root=True, clusters=True)


def ffmpeg():
    flags = F("-y", "-n", "-hide_banner", "-an", "-vn", "-sn", "-dn", "-shortest", "-stats",
              "-copyts",
              values=["-i", "-loglevel", "-v", "-ss", "-to", "-t", "-c", "-codec", "-b", "-crf", "-preset",
                      "-tune", "-profile", "-r", "-vf", "-af", "-filter", "-filter_complex", "-ac", "-ar",
                      "-map", "-map_metadata", "-f", "-q", "-qscale", "-frames", "-pix_fmt", "-movflags",
                      "-threads", "-metadata", "-stream_loop", "-aspect", "-sample_fmt", "-g", "-maxrate",
                      "-bufsize", "-disposition", "-fs", "-vframes", "-aframes", "-c:v", "-c:a"])
    del flags["-c:v"], flags["-c:a"]
    return node(flags, positional_root=True,
                spec=["-c", "-codec", "-b", "-q", "-qscale", "-frames", "-filter", "-map_metadata",
                      "-profile", "-metadata", "-disposition", "-pix_fmt", "-ac", "-ar", "-r", "-tune",
                      "-preset", "-crf", "-maxrate", "-bufsize", "-sample_fmt", "-g", "-aspect"])


def glue():
    return {
        "xargs": node(F("-0", "-t", "-r", values=["-I", "-n", "-P", "-L"]), positional_root=True, clusters=False),
        "jq": node(F("-r", "-c", "-s", "-e", "-n", "-S", "-j", "--raw-output", "--compact-output", "--slurp",
                     values=["--arg", "--argjson"]), positional_root=True, clusters=True,
                   arity={"--arg": 2, "--argjson": 2}),
        "head": node(F(values=["-n", "-c"]), positional_root=True),
        "tail": node(F("-f", "-F", values=["-n", "-c"]), positional_root=True),
        "sort": node(F("-r", "-n", "-u", "-h", "-V", values=["-k", "-t"]), positional_root=True, clusters=True),
        "uniq": node(F("-c", "-d", "-u", "-i"), positional_root=True, clusters=True),
        "wc": node(F("-l", "-w", "-c", "-m"), positional_root=True, clusters=True),
        "grep": node(F("-i", "-v", "-c", "-E", "-F", "-l", "-n", "-o", "-r", "-w", "-q", "-H",
                       values=["-e", "-m", "-A", "-B", "-C"]), positional_root=True, clusters=True),
        "cat": node(F("-n"), positional_root=True),
        "printf": node(positional_root=True),
        "echo": node(F("-n"), positional_root=True),
        "mkdir": node(F("-p", "-v"), positional_root=True, clusters=True),
        "du": node(F("-s", "-h", "-c", values=["-d"]), positional_root=True, clusters=True),
    }


def build():
    s = {}

    sk = from_help("skyhold")
    sk["positional_root"] = False
    s["skyhold"] = sk

    c = from_help("container")
    c["aliases"] = {"cp": "copy", "rm": "delete", "ls": "list", "ps": "list", "i": "image", "v": "volume",
                    "n": "network", "r": "registry", "s": "system", "m": "machine"}
    for grp in ("image", "volume", "network", "machine"):
        c["subcommands"][grp]["aliases"] = {"ls": "list", "rm": "delete"}
    c["clusters"] = True  # swift-argument-parser combines short flags: -it
    for sub in ("run", "create", "here", "exec"):  # words after the image / container id are its command
        c["subcommands"][sub]["stop_after_positionals"] = 1
    s["container"] = c

    p = from_help("pakket")
    p["aliases"] = {"c": "compress", "a": "compress", "add": "compress", "enc": "encrypt",
                    "x": "extract", "e": "extract", "dec": "decrypt", "l": "list", "ls": "list",
                    "t": "test", "verify": "test"}
    # list/test/decrypt share extract's flag set (main.go); encrypt shares compress's
    for sub in ("list", "test", "decrypt"):
        p["subcommands"][sub]["flags"] = {**p["subcommands"]["extract"]["flags"], "--json": False}
    p["subcommands"]["encrypt"]["flags"] = dict(p["subcommands"]["compress"]["flags"])
    for sub in ("formats", "version"):
        p["subcommands"][sub] = node()
    p["subcommands"]["config"] = node({}, {k: node() for k in ["get", "set", "reset", "path", "keys"]})
    p["subcommands"]["keychain"] = node({}, {k: node() for k in ["save", "delete"]})
    p["positional_root"] = True
    s["pakket"] = p

    s["needle"] = needle()
    s["text"] = text()

    r = from_help("rclone")
    s["rclone"] = r

    fd = from_help("fd")
    s["fd"] = node(fd["flags"], positional_root=True, clusters=True, canon=fd["canon"],
                   rest_command=["-x", "--exec", "-X", "--exec-batch"])
    rg = from_help("rg")
    s["rg"] = node(rg["flags"], positional_root=True, clusters=True, canon=rg["canon"])

    g = from_help("git")
    g["flags"] = F("--no-pager", "--version", values=["-C", "-c"])
    log_extra = F("--oneline", "--graph", "--all", "--stat", "--name-only", "--name-status", "--follow",
                  "--reverse", "--no-merges", "--merges", "-p", "--patch",
                  values=["-n", "--max-count", "--since", "--until", "--after", "--before", "--author",
                          "--grep", "--format", "--pretty", "--date"])
    for sub in ("log", "show"):
        g["subcommands"][sub]["flags"].update(log_extra)
    g["subcommands"]["diff"]["flags"].update(F("--cached", "--staged", "--stat", "--name-only", "--name-status",
                                               "--shortstat", "--no-index", "--merge-base", "--word-diff"))
    g["clusters"] = True
    for sub in ("list", "pop", "apply", "drop", "show", "clear"):  # stash push has its own capture
        g["subcommands"]["stash"]["subcommands"][sub] = node()
    s["git"] = g

    s["tar"] = tar()
    s["ffmpeg"] = ffmpeg()
    s.update(glue())

    def push(n, glob):  # copy a binary's global flags into every subcommand
        for sub in n.get("subcommands", {}).values():
            sub["flags"] = {**glob, **sub["flags"]}
            push(sub, glob)

    for name, glob in GLOBALS.items():
        push(s[name], {k: v for k, v in s[name]["flags"].items() if glob is None or k in glob})
    return s


GLOBALS = {
    "skyhold": ("--password-stdin",),
    "container": ("--debug",),
    "rclone": None,  # every global flag (rclone help flags)
}


if __name__ == "__main__":
    schemas = build()
    out = ROOT / "schemas.json"
    out.write_text(json.dumps(schemas, indent=1, sort_keys=True) + "\n")
    n = sum(1 for _ in json.dumps(schemas).split('"flags"')) - 1
    print(f"wrote {out} ({len(schemas)} binaries, {n} flag tables)")
