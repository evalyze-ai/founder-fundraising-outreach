#!/usr/bin/env python3
"""Founder Fundraising Outreach: checks for investor emails. Plain Python 3.9+, nothing to install, no network, never sends."""
import argparse
import json
import math
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import batch, check, compare, paths, replies, sheet  # noqa: E402
from lib.common import Email, Facts, Problem, here, read_investors, read_text  # noqa: E402


def load(path, kind=None):
    return Email(sys.stdin.read() if path == "-" else read_text(path), kind, os.path.basename(path))


def emails_in(folder):
    if not os.path.isdir(folder):
        raise Problem(f"{folder} isn't a folder.")
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith((".md", ".txt")) and not f.lower().startswith("readme"))
    if not files:
        raise Problem(f"No .md or .txt emails in {folder}.")
    return [load(os.path.join(folder, f)) for f in files]


def cmd_new(a):
    os.makedirs(a.folder, exist_ok=True)
    os.makedirs(os.path.join(a.folder, "emails"), exist_ok=True)
    for source, name in (("facts.template.json", "facts.json"), ("investors.template.csv", "investors.csv")):
        target = os.path.join(a.folder, name)
        if os.path.exists(target):
            print(f"kept   {target} (it was already there)")
        else:
            shutil.copyfile(here("assets", source), target)
            print(f"made   {target}")
    print(f"made   {os.path.join(a.folder, 'emails')}/ (one file per email)")


def cmd_check(a):
    facts = Facts(a.facts) if a.facts else None
    rows = read_investors(a.investors) if a.investors else None
    bad = 0
    for n, path in enumerate(a.email):
        e = load(path, a.kind)
        r = check.run(e, facts, rows)
        if a.json:
            print(json.dumps({"email": path, "results": r.rows}, indent=2, ensure_ascii=False))
        else:
            if len(a.email) > 1:
                print(("\n" if n else "") + f"== {path}")
            print(r.text(a.quiet))
        bad += len(r.names("FAIL"))
    return 1 if bad else 0


def cmd_list(a):
    r = sheet.run(read_investors(a.investors), Facts(a.facts) if a.facts else None)
    print(r.text(a.quiet))
    return 1 if r.names("FAIL") else 0


def cmd_batch(a):
    mail = emails_in(a.folder)
    facts = Facts(a.facts) if a.facts else None
    rows = read_investors(a.investors) if a.investors else None
    bad = 0
    for e in mail:
        r = check.run(e, facts, rows)
        fails, flags = r.names("FAIL"), r.names("FLAG")
        bad += len(fails)
        print(f"{e.name:<32} {len(fails)} to fix, {len(flags)} to decide" + (f"  ({', '.join(dict.fromkeys(fails + flags))})" if fails or flags else ""))
    print()
    r = batch.run(mail, rows)
    print(r.text(a.quiet))
    return 1 if bad or r.names("FAIL") else 0


def cmd_paths(a):
    exports = []
    for item in a.connections:
        owner, _, path = item.rpartition("=")
        exports.append((owner or "You", paths.read_export(path)))
    print(paths.text(paths.run(exports, read_investors(a.investors)), a.limit))


def cmd_reply(a):
    kind, why = replies.sort(sys.stdin.read() if a.file == "-" else read_text(a.file))
    what, do = replies.KINDS[kind]
    print(f"{kind}: {what}" + (f" (\"{why[:80]}\")" if why else ""))
    print(f"Next: {do}")
    print("Stop every follow-up to them now. Read the reply yourself before you act on this.")


def cmd_compare(a):
    changes = compare.run(load(a.old), load(a.new))
    print("\n".join(changes) if changes else "No number, name or careful word changed.")
    if changes:
        print("\nAccount for each one. A better sentence that says something else is worse.")


def cmd_luck(a):
    if not 0 < a.rate < 1 or a.sent < 1 or not 0 <= a.replies <= a.sent:
        raise Problem("Give a rate between 0 and 1, at least one sent email, and no more replies than emails.")
    p = sum(math.comb(a.sent, k) * a.rate ** k * (1 - a.rate) ** (a.sent - k) for k in range(a.replies + 1))
    n = "no reply at all" if a.replies == 0 else f"{a.replies} repl{'y' if a.replies == 1 else 'ies'} or fewer"
    print(f"If 1 in {1 / a.rate:.0f} first emails gets a human reply, {a.sent} emails bring {n} {p:.0%} of the time by luck alone.")
    print("That's likely enough that you can't blame the email yet." if p > 0.2 else
          "That's possible by luck, and worth a look at who you're writing to." if p > 0.05 else
          "That's hard to put down to luck. Look at the list first, then whether the emails arrive, then the wording.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="outreach.py", description=__doc__)
    sub = p.add_subparsers(dest="cmd", metavar="command")

    def add(name, fn, text):
        s = sub.add_parser(name, help=text, description=text)
        s.set_defaults(fn=fn)
        return s

    s = add("new", cmd_new, "make a starter facts.json, investors.csv and emails folder")
    s.add_argument("folder")
    s = add("list", cmd_list, "check the investor list before writing anything")
    s.add_argument("investors"), s.add_argument("--facts"), s.add_argument("--quiet", action="store_true", help="hide what passed")
    s = add("paths", cmd_paths, "find people you know who could introduce you, from LinkedIn's Connections.csv")
    s.add_argument("connections", nargs="+", help="Connections.csv, or Name=Connections.csv for teammates"), s.add_argument("--investors", required=True), s.add_argument("--limit", type=int, default=3)
    s = add("check", cmd_check, "check one or more emails (use - to paste one)")
    s.add_argument("email", nargs="+"), s.add_argument("--facts"), s.add_argument("--investors"), s.add_argument("--kind"), s.add_argument("--json", action="store_true"), s.add_argument("--quiet", action="store_true", help="hide what passed")
    s = add("batch", cmd_batch, "check a folder of emails, then look for repeats across them")
    s.add_argument("folder"), s.add_argument("--facts"), s.add_argument("--investors"), s.add_argument("--quiet", action="store_true", help="hide what passed")
    s = add("reply", cmd_reply, "sort an investor's reply and say what to do next (use - to paste one)")
    s.add_argument("file")
    s = add("compare", cmd_compare, "list every number, name and careful word a rewrite changed")
    s.add_argument("old"), s.add_argument("new")
    s = add("luck", cmd_luck, "how likely your silence is by chance")
    s.add_argument("--sent", type=int, required=True), s.add_argument("--replies", type=int, default=0), s.add_argument("--rate", type=float, default=0.10)
    a = p.parse_args(argv)
    if not a.cmd:
        p.print_help()
        return 0
    try:
        return a.fn(a) or 0
    except Problem as err:
        print(err, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
