"""Finds people the founder or team already knows who could introduce them, from their own LinkedIn exports. No scraping."""
import re

from .common import LEGAL, Problem, firm_key, person_key, read_text, table

FOUNDER = re.compile(r"\b(?:co-?founder|founder|ceo|chief executive|owner)\b", re.I)


def read_export(path):
    """LinkedIn puts a few lines of notes above the header in Connections.csv. Skip to the header."""
    lines = read_text(path).splitlines()
    start = next((i for i, line in enumerate(lines) if re.match(r"^\W*first name\W*[,;\t]", line, re.I)), None)
    if start is None:
        raise Problem(f"{path} doesn't look like LinkedIn's Connections.csv. It should have a \"First Name\" column.")
    out = []
    rows = table("\n".join(lines[start:]))
    head = [h.strip().lower() for h in rows[0]]
    for cells in rows[1:]:
        row = dict(zip(head, (c.strip() for c in cells)))
        name = f"{row.get('first name', '')} {row.get('last name', '')}".strip()
        if name:
            out.append({"name": name, "company": row.get("company", ""), "position": row.get("position", ""), "since": row.get("connected on", ""), "url": row.get("url", "")})
    return out


def _same(a, b):
    """'yes' if the names match apart from Ltd or Inc, 'maybe' if only the first part matches, else ''."""
    if not a or not b:
        return ""
    if firm_key(a) == firm_key(b):
        return "yes"
    la, lb = firm_key(a, True), firm_key(b, True)
    return "maybe" if la == lb and len(la) > 2 else ""


def run(exports, rows):
    """exports is [(owner, connections)]. Returns [(investor row, [path])], best path first."""
    out = []
    for row in rows:
        if row["status"].lower() in ("passed", "opted_out", "skip", "no"):
            continue
        backed = [p.strip() for p in re.split(r"[;|]", row["portfolio"]) if p.strip()]
        paths = []
        for owner, people in exports:
            for p in people:
                key = person_key(p["name"])
                if row["name"] and key == person_key(row["name"]):
                    known = _same(p["company"], row["firm"])
                    paths.append((0 if known else 1, owner, p, "" if known else f"LinkedIn shows them at {p['company'] or 'no company'}, so check it's the same person"))
                    continue
                match = next(((b, _same(p["company"], b)) for b in backed if _same(p["company"], b)), None)
                if match:
                    boss = bool(FOUNDER.search(p["position"]))
                    paths.append(((2 if boss else 4) + 3 * (match[1] == "maybe"), owner, p, f"{p['position'] or 'works'} at {p['company']}, which they backed" + (" (check it's the same company)" if match[1] == "maybe" else "")))
                    continue
                at = _same(p["company"], row["firm"])
                if at:
                    paths.append((3 + 3 * (at == "maybe"), owner, p, f"{p['position'] or 'works'} at {p['company']}" + (" (similar name, check it's the same firm)" if at == "maybe" else "")))
        paths.sort(key=lambda x: (x[0], x[2]["name"]))
        out.append((row, paths))
    return out


def text(found, limit=3):
    lines, none = [], []
    for row, paths in found:
        who = f"{row['name']}, {row['firm']}"
        if not paths:
            none.append(who)
            continue
        lines.append(who)
        for _, owner, p, how in paths[:limit]:
            since = f", connected {p['since']}" if p["since"] else ""
            if person_key(p["name"]) == person_key(row["name"]):
                lines.append(f"  {owner}: knows them directly{since}" + (f". {how}" if how else ""))
            else:
                lines.append(f"  {owner}: through {p['name']}, {how}{since}")
        if len(paths) > limit:
            lines.append(f"  and {len(paths) - limit} more")
    lines.append("")
    lines.append(f"{len(found) - len(none)} of {len(found)} investors have a possible way in.")
    if none:
        lines.append("Nothing found for: " + "; ".join(none[:12]) + (f"; and {len(none) - 12} more" if len(none) > 12 else "") + ".")
    lines.append("A connection on LinkedIn isn't a relationship. Ask yourself whether each person would remember you and vouch for you before you ask them.")
    return "\n".join(lines)
