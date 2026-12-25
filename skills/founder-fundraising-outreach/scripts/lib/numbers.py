"""Finding numbers in an email and matching them to the facts file, allowing honest rounding and nothing more."""
import re

_MONTH = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
_NOT_FACTS = re.compile("|".join([
    r"https?://\S+", r"\bwww\.\S+", r"[\w.+-]+@[\w.-]+\w",
    r"\b\d{1,3}\s?(?:-|to|or)?\s?\d{0,3}\s?-?(?:min|mins|minutes?)\b",            # 20 minutes
    r"\b\d{1,2}(?::\d\d)?\s?(?:am|pm|a\.m\.|p\.m\.)(?!\w)", r"\b\d{1,2}:\d\d\b",      # 9am, 14:30
    rf"\b{_MONTH}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?\b", rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?{_MONTH}\b(?:\s+\d{{4}})?",
    r"\b\d{4}-\d\d(?:-\d\d)?\b", r"\b(?:19|20)\d\d\b(?!\s*(?:%|percent))", r"\b\d{1,3}(?:st|nd|rd|th)\b", r"\b24/7\b",
    r"\+?\d[\d ()-]{8,}\d", r"\b506\([bc]\)", r"\b\d+[:|]\d+\b", r"\b\d+ under \d+\b",  # 1:1, 36|86, 30 Under 30
]), re.I)
_TITLE = re.compile(r"(?<=[a-z,] )(?:[A-Z][a-z]+ )+\d{1,3}\b(?!\s*(?:%|percent|[kKmMbB]\b|x\b|,\d))")  # the Seed 100, Raising Capital 301
_NUM = re.compile(
    r"(?P<cur>US\$|CA\$|C\$|A\$|\$|\u00a3|\u20ac)?\s?(?<![\w.,/-])(?P<n>\d[\d,]*(?:\.\d+)?)\s?(?P<mul>k\b|m\b|mn\b|b\b|bn\b|thousand\b|million\b|billion\b)?(?P<unit>\s?%|\s?percent\b|x\b)?", re.I)
_NUM_MONEY = re.compile(
    r"(?P<cur>US\$|CA\$|C\$|A\$|\$|\u00a3|\u20ac)\s?(?P<n>\d[\d,]*(?:\.\d+)?)\s?(?P<mul>k\b|m\b|mn\b|b\b|bn\b|thousand\b|million\b|billion\b)?(?P<unit>)", re.I)
_MUL = {"k": 1e3, "thousand": 1e3, "m": 1e6, "mn": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9}
_WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}
_WORDS.update({"fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "hundred": 100, "a dozen": 12, "dozen": 12, "two dozen": 24})
_COUNTED = r"(?:customers?|clients?|users?|companies|firms|hospitals?|clinics?|schools?|stores?|farms?|ports?|cities|sites|teams|pilots?|contracts?|LOIs?|partners|merchants|suppliers|installs?|deals)"


class Number:
    def __init__(self, raw, kind, value, step, start, before):
        self.raw, self.kind, self.value, self.step, self.start, self.before = raw, kind, value, step, start, before
        m = re.search(r"\b(over|more than|above|at least|nearly|almost|just under|close to|about|around|roughly|some|approximately|up to)\s*$|~\s*$", before, re.I)
        self.hedge = (m.group(1) or "about").lower() if m else ""

    def matches(self, value):
        n, v = self.value, float(value)
        if self.hedge in ("over", "more than", "above", "at least"):
            return n <= v <= n * 1.2 + self.step
        if self.hedge in ("nearly", "almost", "just under", "close to", "up to"):
            return n * 0.93 <= v <= n
        if abs(round(v / self.step) * self.step - n) < 1e-6 * max(1, abs(n)):
            return True
        return bool(self.hedge) and v != 0 and abs(v - n) / abs(v) <= 0.05


def _step(digits, mul):
    if "." in digits:
        return 10 ** -len(digits.split(".")[1]) * mul
    whole = digits.replace(",", "")
    zeros = min(len(whole) - len(whole.rstrip("0")), len(whole) - 2) if len(whole) > 2 else 0  # $600K is not $554K
    return 10 ** zeros * mul


def find(text, skip=()):
    """Numbers that make a claim. Times, dates, links and anything inside a known name are left alone."""
    blank = lambda m: " " * len(m.group(0))
    named = {s for s in skip if s and re.search(r"\d", s)}
    named |= {w for s in named for w in s.split() if re.search(r"\d", w) and len(w) > 2}
    for name in sorted(named, key=len, reverse=True):
        text = re.sub(rf"(?<![\w,.]){re.escape(name)}(?!\w|[,.]\d)", blank, text, flags=re.I)
    text = _TITLE.sub(blank, _NOT_FACTS.sub(blank, text))
    out, taken = [], set()
    for rx in (_NUM_MONEY, _NUM):
        for m in rx.finditer(text):
            span = set(range(m.start("n"), m.end("n")))
            if span & taken:
                continue
            digits, mul = m.group("n").rstrip(","), _MUL.get((m.group("mul") or "").lower(), 1)
            unit = (m.group("unit") or "").strip().lower()
            kind = "money" if m.group("cur") else "percent" if unit in ("%", "percent") else "times" if unit == "x" else "count"
            taken |= span
            out.append(Number(m.group(0).strip(" ,"), kind, float(digits.replace(",", "")) * mul, _step(digits, mul), m.start(), text[max(0, m.start() - 40):m.start()]))
    return sorted(out, key=lambda x: x.start)


def theirs(sentence, start, about):
    """True when the part of the sentence holding this number is about them and doesn't mention us."""
    cuts = [0] + [m.start() for m in re.finditer(r",\s+(?:and|but|so|which|while|because|since)\b|;", sentence)] + [len(sentence)]
    part = next(sentence[a:b] for a, b in zip(cuts, cuts[1:]) if a <= start < b or b == len(sentence))
    part = re.sub(r"^\s*(?:I|I've) (?:just |also )?(?:saw|see|noticed|heard|read|know|remember|understand|gather)\b", "", part)
    return about(part) and not re.search(r"\b(?:[Ww]e|[Oo]urs?|I|[Mm]y|us|[Ww]e're|[Ww]e've|I'm|I've)\b", part)


def spelled(text):
    """Counts written as words in front of something you can count: 'three hospitals'."""
    words = "|".join(sorted(map(re.escape, _WORDS), key=len, reverse=True))
    return [(m.group(0), _WORDS[m.group(1).lower()]) for m in re.finditer(rf"\b({words})\s+(?:\w+\s+){{0,2}}?{_COUNTED}\b", text, re.I)
            if m.group(1).lower() not in ("zero", "one", "hundred")]


_FOLD = re.compile(rf"\b({'|'.join(w for w in _WORDS if ' ' not in w and w not in ('zero', 'one'))}|\d+)[- ]?fold\b|\b(doubled|tripled|quadrupled)\b", re.I)


def folds(text):
    """Growth said in words: 'fivefold', 'doubled'."""
    return [(m.group(0), {"doubled": 2, "tripled": 3, "quadrupled": 4}.get((m.group(2) or "").lower()) or _WORDS.get((m.group(1) or "").lower()) or int(m.group(1))) for m in _FOLD.finditer(text)]


_UNIT = re.compile(r"\d\s*(hour|day|week|month|year|minute|second|met(?:re|er)|mile|kilomet(?:re|er)|km|berth|tonne?|bed)s?\b", re.I)


def _wrong_unit(number, fact, sentence):
    """7.4 hours isn't "7 ports"."""
    unit = _UNIT.search(str(fact.get("show") or ""))
    return number.kind == "count" and unit is not None and not re.search(rf"\b{unit.group(1)}s?\b", sentence, re.I)


def fact_numbers(fact):
    """Every value a fact can honestly be quoted as: its number, and the way the founder chose to show it."""
    shown = find(str(fact.get("show") or ""))
    out = [(n.kind, n.value) for n in shown] + [("times", v) for _, v in folds(str(fact.get("show") or ""))]
    value = fact.get("value")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        out += [(k, float(value)) for k in ({n.kind for n in shown} or {"count"})]
    return out


_METRIC = {"mrr": r"\bmrr\b|monthly recurring", "arr": r"\barr\b|annual(?:ly)? recurring|yearly recurring"}


_PER = r"(?:\s+(?!and\b|but\b|or\b)\w+){0,4}?\s*(?:(?:a|per|each|every)\s+|/\s?)"
_PERIOD = {"month": rf"^(?:{_PER}(?:month|mo)\b|\s+monthly\b)", "year": rf"^(?:{_PER}(?:year|yr)\b|\s+(?:annually|yearly)\b)"}
_PERIOD_BEFORE = {"month": r"\bmonthly\b(?:\s+\w+){0,4}\s*$", "year": r"\b(?:annual|yearly)\b(?:\s+\w+){0,4}\s*$"}
_FACT_PERIOD = {"month": r"\bmonth|\bmrr\b", "year": r"\byear|\bannual|\byr\b|\barr\b"}


def period(number, after):
    """Whether an amount of money is said per month or per year."""
    if number.kind != "money":
        return ""
    after = re.split(r"[.,;:?!](?:\s|$)", after)[0]
    return next((p for p in _PERIOD if re.search(_PERIOD[p], after, re.I) or re.search(_PERIOD_BEFORE[p], number.before, re.I)), "")


def fact_periods(key, fact):
    text = f"{key.replace('_', ' ')} {fact.get('what', '')} {fact.get('show', '')}"
    return {p for p, rx in _FACT_PERIOD.items() if re.search(rx, text, re.I)}


def match(number, facts, after="", sentence=""):
    """Facts this number could be. "MRR" or "a month" next to it has to fit too, so a $50K yearly price can't pass as $50K a month."""
    m = re.match(r"\s*(?:in |of )?(MRR|ARR)\b", after, re.I) or re.search(r"\b(MRR|ARR)\s+(?:is |of |at |hit |reached )?(?:now )?$", number.before, re.I)
    metric = m.group(1).lower() if m else ""
    out = []
    for k, f in facts.items():
        about = f"{k.replace('_', ' ')} {f.get('what', '')}"
        right = not metric or re.search(_METRIC[metric], about, re.I)
        said, has = period(number, after), fact_periods(k, f)
        right = right and not (said and has and said not in has) and not (sentence and _wrong_unit(number, f, sentence))
        if right and any(kind == number.kind and number.matches(v) for kind, v in fact_numbers(f)):
            out.append(k)
        elif metric == "arr" and re.search(_METRIC["mrr"], about, re.I) and any(kind == "money" and number.matches(v * 12) for kind, v in fact_numbers(f)):
            out.append(k)
    return out


_SMALL = set("the a an of in at by for to we us our who that with and or is are have has it its this on from now so per each every more than over about still today year month through another all been do does did our out".split())


def _content(text):
    """Rough word stems, enough to tell "ports paying" from "ports Ruth sold sensors to"."""
    return {re.sub(r"(?:ing|ed|es|s|e)$", "", w) for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _SMALL}


def looks_like_another(number, keys, facts, sentence):
    """The number is in the file, and the words around it fit a different fact better. Returns (matched, better) or None."""
    said = period(number, sentence[number.start + len(number.raw):])
    if said and not any(fact_periods(k, facts[k]) for k in keys):  # "$6,800 a month" when that's a one-off cost
        better = next((k for k in facts if said in fact_periods(k, facts[k]) and any(kind == "money" for kind, _ in fact_numbers(facts[k]))), None)
        return (facts[keys[0]], facts[better]) if better else None
    text = lambda k: _content(f"{k.replace('_', ' ')} {facts[k].get('what', '')}")
    if number.kind == "percent":  # "gross margin is 34%" when 34% is something else
        words = _content(sentence)
        better = max((k for k in facts if k not in keys and any(kind == "percent" for kind, _ in fact_numbers(facts[k]))), key=lambda k: len(words & text(k)), default=None)
        return (facts[keys[0]], facts[better]) if better and words & text(better) and not any(words & text(k) for k in keys) else None
    if number.kind != "count":
        return None
    near = _content(" ".join(re.split(r"[,.;:?!]\s|\n", sentence[number.start + len(number.raw):] + " ")[0].split()[:4]))  # "ports pay us"
    score = lambda k: len(near & _content(f"{k.replace('_', ' ')} {facts[k].get('what', '')}"))
    mine = max(keys, key=score)
    rival = max((k for k in facts if any(kind == "count" for kind, _ in fact_numbers(facts[k]))), key=score, default=mine)
    if score(rival) > score(mine) and score(rival) >= 2:
        return facts[mine], facts[rival]
    if near & {"pay", "customer", "client"}:  # "12 paying customers" when 12 is something else in the file
        buyers = [k for k in facts if text(k) & {"pay", "customer", "client"} and any(kind == "count" for kind, _ in fact_numbers(facts[k]))]
        if buyers and not set(buyers) & set(keys):
            return facts[mine], facts[buyers[0]]
    return None


def closest(number, facts, n=2):
    """The nearest facts of the same kind, to suggest what the founder may have meant."""
    near = []
    for k, f in facts.items():
        if number.kind == "count" and re.search(r"[a-z]{3}", str(f.get("show") or ""), re.I):
            continue  # don't suggest "16 days" for "14 customers"
        gaps = [max(v, number.value) / min(v, number.value) for kind, v in fact_numbers(f) if kind == number.kind and v > 0 and number.value > 0]
        if gaps and min(gaps) <= 2:
            near.append((min(gaps), f"{f.get('what') or k}: {f.get('show')}"))
    return [t for _, t in sorted(near)[:n]]
