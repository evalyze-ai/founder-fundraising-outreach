"""Shared pieces: reading an email file, the report, sentences, the facts file and the investor list."""
import csv
import datetime as dt
import io
import json
import os
import re

HEADERS = ("to", "firm", "subject", "kind", "keep", "attach", "goes-by", "hook-date", "country")
KINDS = ("first", "followup", "reply", "intro", "forwardable", "recap", "update", "dm")
SIGN_OFF = re.compile(r"^(?:best|thanks|thank you|many thanks|cheers|regards|kind regards|warmly|warm regards|talk soon|sincerely|yours|all the best)\b[^.?!]{0,25}$", re.I)
GREETING = re.compile(r"^(?:hi|hello|hey|dear|good (?:morning|afternoon|evening))\b\s*(?P<name>[^,:!\n]{0,80})[,:!]?\s*$", re.I)
_ABBR = r"(?:\b(?:Inc|Ltd|Co|Corp|Dr|Mr|Mrs|Ms|St|vs|No|approx|e\.g|i\.e|U\.S|U\.K|a\.m|p\.m)\.)$"
STATUSES = ("actual", "signed", "pilot", "target", "estimate", "third_party")


class Problem(Exception):
    """Something the person can fix. Shown as one line, without a traceback."""


def read_text(path):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
        return text.replace("\r\n", "\n").replace("\r", "\n")
    except FileNotFoundError:
        raise Problem(f"I can't find {path}.")
    except UnicodeError:
        raise Problem(f"{path} isn't a plain text file. Save an email as .txt or .md, and a spreadsheet as CSV UTF-8.")


def straight(text):
    """Curly quotes to straight ones and odd spaces to plain ones, so patterns only need one form."""
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u00a0", " "), ("\u202f", " "), ("\u2011", "-")):
        text = text.replace(a, b)
    return text


class Email:
    """An email file: optional headers, a blank line, then the text exactly as it will be sent."""

    def __init__(self, raw, kind=None, name="email"):
        self.name = name
        if len(raw) > 12000:
            raise Problem(f"{name} is {len(raw):,} characters. That's far too long for an email. Is it the right file?")
        lines = straight(raw).split("\n")
        self.head = {}
        i = 0
        while i < len(lines) and not lines[i].strip():
            i += 1
        while i < len(lines):
            m = re.match(r"^([A-Za-z-]+):\s*(.*)$", lines[i])
            if not (m and m.group(1).lower() in HEADERS):
                break
            self.head[m.group(1).lower()] = m.group(2).strip()
            i += 1
        self.body = "\n".join(lines[i:]).strip("\n")
        self.kind = (kind or self.head.get("kind") or "first").lower().replace("-", "").replace("_", "")
        if self.kind not in KINDS:
            raise Problem(f"Kind is '{self.kind}'. Use one of: {', '.join(KINDS)}.")
        self.subject = self.head.get("subject", "")
        self.firm = self.head.get("firm", "")
        to = self.head.get("to", "")
        self.to_email = (re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", to) or [""])[0].lower()
        self.to_name = re.sub(r"\s*<?[\w.+-]+@[\w.-]+>?\s*", "", to).strip(" ,<>\"")
        self.keep = {}
        for part in re.split(r"[;,]\s*(?=[a-z-]+(?:\s*\(|\s*$|\s*[;,]))", self.head.get("keep", "")):
            m = re.match(r"\s*([a-z-]+)\s*(?:\((.*)\))?", part)
            if m and m.group(1):
                self.keep[m.group(1)] = (m.group(2) or "").strip()
        self._split()

    def _split(self):
        blocks = self.body.split("\n")
        self.greeting, self.greet_name = "", None
        self.footer = ""
        for n, line in enumerate(blocks):
            if re.match(r"^\s*(?:--+|__+)\s*$", line):
                self.footer = "\n".join(blocks[n + 1:])
                blocks = blocks[:n]
                break
        start = next((n for n, line in enumerate(blocks) if line.strip()), 0)
        if start < len(blocks):
            first = blocks[start].strip()
            m = GREETING.match(first)
            if m:
                self.greeting, self.greet_name = first, m.group("name").strip()
                start += 1
            else:
                m = re.match(r"^((?:hi|hello|hey|dear)\s+([A-Z][\w'-]*(?:\s[A-Z][\w'-]*)?))[,:]\s+(\S.*)$", first, re.I)
                if m:  # "Hi Sam, we make ..." on one line
                    self.greeting, self.greet_name = m.group(1), m.group(2)
                    blocks[start] = m.group(3)
                elif re.match(r"^[A-Z][\w'-]{1,20},$", first):  # "Sam,"
                    self.greeting, self.greet_name = first, first[:-1]
                    start += 1
        rest = blocks[start:]
        end = len(rest)
        for n in range(len(rest) - 1, -1, -1):
            if SIGN_OFF.match(rest[n].strip()):
                end = n
                break
        else:  # a bare name on the last line
            last = next((n for n in range(len(rest) - 1, -1, -1) if rest[n].strip()), None)
            if last is not None and last > 0 and re.match(r"^[A-Z][\w'.-]*(?:\s[A-Z][\w'.-]*){0,2}$", rest[last].strip()) and len(rest) > 1:
                end = last
        self.core = "\n".join(rest[:end]).strip()
        self.after = "\n".join(rest[end:]).strip()
        self.sentences = sentences(self.core)
        self.words = len(re.findall(r"[\w$£€%'.,&/+-]*\w[\w%'+-]*", self.core))


def sentences(text):
    out = []
    for para in re.split(r"\n\s*\n|\n(?=\s*(?:[-*\u2022]|\d+[.)])\s)", text):
        para = re.sub(r"\s*\n\s*", " ", para).strip()
        if not para:
            continue
        piece = ""
        for part in re.split(r"(?<=[.?!])(?:[\"')\]]?)\s+(?=[\"'(\[]?[A-Z0-9$£€>])", para):
            piece = f"{piece} {part}".strip()
            if re.search(_ABBR, piece):
                continue
            out.append(piece)
            piece = ""
        if piece:
            out.append(piece)
    return out


def short(text, n=110):
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= n else text[:n - 3].rstrip() + "..."


class Report:
    """FAIL is wrong, fix it. FLAG needs a person to decide. READ is a line no check can judge. NOT RUN says what's missing. There's no score."""

    def __init__(self):
        self.rows = []

    def add(self, status, name, message, where="", fix=""):
        self.rows.append({"status": status, "name": name, "message": message, "where": where, "fix": fix})

    def ok(self, name, message):
        if not any(r["name"] == name and r["status"] in ("FAIL", "FLAG", "KEPT") for r in self.rows):
            self.add("PASS", name, message)

    def skip(self, name, message):
        self.add("NOT RUN", name, message)

    def names(self, status):
        return [r["name"] for r in self.rows if r["status"] == status]

    def keep(self, kept):
        for r in self.rows:
            if r["status"] == "FLAG" and r["name"] in kept:
                r["status"] = "KEPT"
                r["fix"] = f"Kept on purpose: {kept[r['name']]}" if kept[r["name"]] else "Kept on purpose."

    def text(self, quiet=False):
        order = ("FAIL", "FLAG", "READ", "KEPT", "NOT RUN", "PASS")
        out = []
        for status in order:
            if status == "PASS" and quiet:
                continue
            for r in self.rows:
                if r["status"] != status:
                    continue
                line = f"{status:<8}{r['name']}: {r['message']}"
                if r["where"]:
                    line += f" \"{r['where'] if r['status'] == 'READ' else short(r['where'])}\""
                if r["fix"]:
                    line += f"\n        {r['fix']}"
                out.append(line)
        count = {s: len(self.names(s)) for s in order}
        out.append("")
        out.append(f"{count['FAIL']} to fix, {count['FLAG']} to decide, {count['READ']} to read, {count['NOT RUN']} not run.")
        return "\n".join(out)


def parse_date(text):
    m = re.match(r"^\s*(\d{4})-(\d{1,2})(?:-(\d{1,2}))?\s*$", str(text or ""))
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3) or 1))
    except ValueError:
        return None


class Facts:
    """facts.json, in the same format No Slop Pitch Deck uses, plus an optional "outreach" block."""

    def __init__(self, path):
        self.path = path
        try:
            data = json.loads(read_text(path))
        except json.JSONDecodeError as err:
            raise Problem(f"{path} isn't valid JSON (line {err.lineno}: {err.msg}).")
        if not isinstance(data, dict) or not isinstance(data.get("facts"), dict):
            raise Problem(f"{path} needs a \"facts\" section. Run `new` to get a starter file.")
        self.data = data
        self.company = str(data.get("company") or "")
        self.facts = {k: v for k, v in data["facts"].items() if isinstance(v, dict)}
        self.names = [str(n) for n in data.get("names") or []]
        self.as_of = parse_date(data.get("as_of"))
        out = data.get("outreach") if isinstance(data.get("outreach"), dict) else {}
        self.sender = out.get("sender") if isinstance(out.get("sender"), dict) else {}
        c = out.get("confirmed") if isinstance(out.get("confirmed"), dict) else {}
        listed = lambda key: [str(x).strip() for x in (c.get(key) or []) if str(x).strip()] if isinstance(c.get(key), list) else []
        self.met, self.events, self.referrals = listed("met"), listed("events"), listed("referrals")
        self.customers, self.commitments = listed("customers_we_can_name"), listed("commitments")
        self.lead, self.deadline = str(c.get("lead") or "").strip(), str(c.get("deadline") or "").strip()
        self.oversubscribed = bool(c.get("oversubscribed"))


COLUMNS = ["name", "firm", "role", "role_checked", "source", "stage", "region", "sector", "cheque", "limits", "conflict", "portfolio",
           "takes", "deck", "hook", "hook_date", "status", "last_contact", "country", "email", "notes"]


def table(text):
    """Rows of a CSV. Excel uses semicolons in much of Europe and tabs in its text export, so look at the header first."""
    first = text.lstrip().split("\n", 1)[0]
    return list(csv.reader(io.StringIO(text), delimiter=max(",;\t", key=first.count)))


def read_investors(path):
    rows = table(read_text(path))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        raise Problem(f"{path} is empty.")
    head = [h.strip().lower().replace(" ", "_") for h in rows[0]]
    if "name" not in head or "firm" not in head:
        raise Problem(f"{path} needs at least the columns name and firm. Run `new` to get a starter file.")
    return [{**{c: "" for c in COLUMNS}, **{h: (r[i].strip() if i < len(r) else "") for i, h in enumerate(head)}, "line": n}
            for n, r in enumerate(rows[1:], 2)]


LEGAL = {"inc", "llc", "ltd", "limited", "lp", "llp", "gmbh", "corp", "co", "plc", "sa", "bv", "ab", "oy", "the"}
KIND_OF_FIRM = {"vc", "ventures", "venture", "capital", "partners", "partner", "fund", "funds", "management", "group", "holdings", "investments"}


def firm_key(name, loose=False):
    """Northgate Ventures, LLC -> 'northgate ventures' (strict) or 'northgate' (loose)."""
    parts = [p for p in re.sub(r"[^\w\s&]", " ", straight(name).lower()).split() if p not in LEGAL]
    if loose:
        parts = [p for p in parts if p not in KIND_OF_FIRM] or parts
    return " ".join(parts)


def person_key(name):
    parts = re.sub(r"[^\w\s'-]", " ", straight(name).lower()).split()
    return (parts[0], parts[-1]) if len(parts) > 1 else tuple(parts)


def here(*parts):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), *parts)
