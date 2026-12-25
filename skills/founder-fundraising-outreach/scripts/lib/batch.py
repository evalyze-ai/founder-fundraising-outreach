"""Looks across a folder of emails for what no single email shows: the same moves, and two people at one firm."""
import collections
import re

from . import crawled
from .common import Report, firm_key

MOVES = {"congrats": "congratulate them on something", "mirror": "state a fact about them and turn it into the pitch", "quote-back": "repeat something they said",
         "career": "mention their career", "their-fund": "describe their own fund", "told-them": "tell them a fact about themselves"}


def _mask(sentence, email):
    s = re.sub(r"\b(?:[A-Z][\w'&.-]*|\d[\w.,%]*|[$\u00a3\u20ac]\S+)", "_", " " + sentence)
    return re.sub(r"(?:_\s*)+", "_ ", re.sub(r"[^\w\s_]", "", s.lower())).strip()


def run(emails, rows=None):
    r = Report()
    firsts = [e for e in emails if e.kind in ("first", "dm")]
    if len(firsts) < 2:
        r.skip("batch", "needs at least two first emails to compare.")
        return r
    firms = collections.defaultdict(list)
    for e in firsts:
        if e.firm:
            firms[firm_key(e.firm)].append(e)
    for group in firms.values():
        people = {e.to_name or e.name for e in group}
        if len(people) > 1:
            r.add("FAIL", "same-firm", f"{len(people)} people at {group[0].firm}: {', '.join(sorted(people))}.", "", "Send one. Two partners comparing notes is the fastest way to look like a mailing.")
    r.ok("same-firm", "one person per firm")
    people = collections.Counter((e.to_name.lower(), firm_key(e.firm)) for e in firsts if e.to_name)
    twice = [k[0].title() for k, n in people.items() if n > 1]
    if twice:
        r.add("FAIL", "duplicate", f"Two first emails to the same person: {', '.join(twice)}.", "", "Keep one.")
    r.ok("duplicate", "nobody gets two")
    enough = len(firsts) >= 3
    if not enough:
        r.skip("same-move", "needs at least three first emails.")
        return r
    moves = collections.defaultdict(list)
    for e in firsts:
        k = crawled.shape(e)
        if k:
            moves[k].append(e)
    for k, group in sorted(moves.items()):
        if len(group) * 3 > len(firsts):
            r.add("FLAG", "same-move", f"{len(group)} of {len(firsts)} emails {MOVES[k]}.", next((s for n, _, s, _ in crawled.look(group[0]) if n == k), ""),
                  "One line like this can be a choice. The same one down the whole list is a template.")
    r.ok("same-move", "the personal lines don't all make the same move")
    opens = collections.Counter(_mask(e.sentences[0], e) for e in firsts if e.sentences)
    line, n = opens.most_common(1)[0]
    if n * 3 > len(firsts) and n > 2 and crawled._about(next(e.sentences[0] for e in firsts if e.sentences and _mask(e.sentences[0], e) == line), ""):
        example = next(e.sentences[0] for e in firsts if e.sentences and _mask(e.sentences[0], e) == line)
        r.add("FLAG", "same-opening", f"{n} of {len(firsts)} emails open with the same sentence about them.", example, "Your line about the company can repeat. The line about them can't.")
    r.ok("same-opening", "the lines about them differ")
    subjects = collections.Counter(re.sub(r"\s+", " ", e.subject.lower()) for e in firsts if e.subject)
    if subjects and subjects.most_common(1)[0][1] == len(firsts) and len(firsts) >= 8:
        r.add("FLAG", "same-subject", f"All {len(firsts)} emails share one subject line.", firsts[0].subject, "That's fine for people who don't know each other. Vary it if they do.")
    return r
