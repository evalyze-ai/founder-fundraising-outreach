"""What changed between two versions of an email. A rewrite may change the words. It may not change the facts."""
import re

from . import numbers

CAREFUL = ["about", "around", "roughly", "nearly", "almost", "over", "more than", "up to", "at least", "pilot", "pilots", "unpaid", "free", "trial", "signed", "verbal", "target", "plan", "planning", "expect", "estimate",
           "may", "might", "could", "early", "one", "first", "not", "no", "don't", "haven't", "isn't", "yet", "so far", "in talks", "design partner", "design partners", "loi", "letter of intent", "paying", "customers", "revenue", "committed", "average", "median"]


def _names(text):
    found = re.findall(r"(?<![.!?]\s)(?<!^)(?<!\n)\b([A-Z][\w'&-]+(?:\s[A-Z][\w'&-]+)*)", text)
    return {n for n in found if n not in ("I", "I'm", "I've", "I'd", "I'll", "Hi", "Best", "Thanks")}


def run(old, new):
    """Lines describing every number, name and careful word that came or went."""
    out = []
    a, b = f"{old.subject}\n{old.core}", f"{new.subject}\n{new.core}"
    shown = lambda t: {(n.kind, n.value, n.hedge if n.hedge else ""): (f"{n.hedge} {n.raw}" if n.hedge else n.raw) for n in numbers.find(t)}
    na, nb = shown(a), shown(b)
    out += [f"number gone: {na[k]}" for k in na if k not in nb] + [f"number added: {nb[k]}" for k in nb if k not in na]
    wa = {f"{w} {c}" for w, c in ((m[0], "") for m in numbers.spelled(a))}
    wb = {f"{w} {c}" for w, c in ((m[0], "") for m in numbers.spelled(b))}
    out += [f"count gone: {w.strip()}" for w in sorted(wa - wb)] + [f"count added: {w.strip()}" for w in sorted(wb - wa)]
    out += [f"name gone: {n}" for n in sorted(_names(a) - _names(b)) if n.lower() not in b.lower()] + [f"name added: {n}" for n in sorted(_names(b) - _names(a)) if n.lower() not in a.lower()]
    has = lambda w, t: re.search(rf"(?<![\w']){re.escape(w)}(?![\w'])", t, re.I) is not None
    out += [f"careful word gone: {w}" for w in CAREFUL if has(w, a) and not has(w, b)] + [f"careful word added: {w}" for w in CAREFUL if has(w, b) and not has(w, a)]
    return out
