"""Checks the investor list itself, before anyone writes an email."""
import datetime as dt
import re

from .check import CANADA, EUROPE, UK
from .common import Report, firm_key, parse_date, person_key

LAW = {"canada": "Canada: its anti-spam law can cover emails and LinkedIn messages about an investment. Include a mailing address and a way to say stop.",
       "uk": "UK: there are separate rules for writing to investment professionals and to private people such as angels.",
       "eu": "EU: some countries want consent before a cold email, and Germany is strict about it."}


def run(rows, facts=None, today=None):
    r, today = Report(), today or dt.date.today()
    who = lambda row: f"{row['name'] or 'line ' + str(row['line'])} ({row['firm'] or 'no firm'})"
    listed = lambda bad: ", ".join(who(x) for x in bad[:6]) + (f" and {len(bad) - 6} more" if len(bad) > 6 else "")
    live = [x for x in rows if x["status"].lower() not in ("passed", "opted_out", "skip", "no")]

    good = {"person": "every row has a person", "source": "every row has a source link", "role": "roles checked in the last 90 days", "duplicate": "nobody listed twice",
            "form": "nobody wants a form instead", "conflict": "no competitors noted", "limits": "no stated limits noted", "how": "every row says how they take pitches"}

    def group(status, name, message, bad, fix):
        if bad:
            r.add(status, name, f"{len(bad)} of {len(live)}: {message} {listed(bad)}.", "", fix)
        r.ok(name, good[name])

    group("FAIL", "person", "no person's name, only a firm.", [x for x in live if not x["name"]], "Find who covers your sector there.")
    group("FAIL", "source", "no source link.", [x for x in live if not re.search(r"https?://|\w\.\w{2,}", x["source"])], "Add the page that shows their role and that they invest at your stage.")
    group("FLAG", "role", "role not checked in the last 90 days.", [x for x in live if not parse_date(x["role_checked"]) or (today - parse_date(x["role_checked"])).days > 90], "People move. Check, then write down the date.")
    seen, twice, firms = {}, [], {}
    for x in live:
        k = (person_key(x["name"]), firm_key(x["firm"], True))
        if x["name"] and k in seen:
            twice.append(x)
        seen[k] = x
        if x["firm"]:
            firms.setdefault(firm_key(x["firm"]), []).append(x)
    group("FAIL", "duplicate", "listed twice.", twice, "Merge the rows so nobody gets two first emails.")
    crowd = [v for v in firms.values() if len({person_key(x['name']) for x in v}) > 1]
    if crowd:
        r.add("FLAG", "same-firm", f"{len(crowd)} firm{'s have' if len(crowd) > 1 else ' has'} more than one person listed: " + "; ".join(f"{v[0]['firm']} ({', '.join(x['name'] for x in v)})" for v in crowd[:5]) + ".",
              "", "Pick one. Keep the others for after you hear back or give up.")
    r.ok("same-firm", "one person per firm")
    group("FLAG", "form", "firm takes pitches through a form.", [x for x in live if x["takes"].lower() in ("form", "application", "website form")], "Fill in the form. Don't email.")
    group("FLAG", "conflict", "possible competitor in the portfolio.", [x for x in live if x["conflict"]], "Read what that company does before you decide.")
    group("FLAG", "limits", "has a stated limit.", [x for x in live if x["limits"]], "Check you're inside it. A hard limit means skip. A preference means you can write and say so.")
    unknown = [x for x in live if not x["takes"]]
    group("FLAG", "how", "nothing says how they take pitches.", unknown, "Look at their site for a form, an address, or a note about cold email.")
    places = {str((facts.sender.get("country") if facts else "") or "").lower().strip()} | {x["country"].lower().strip() for x in live}
    for key, group_of in (("canada", CANADA), ("uk", UK), ("eu", EUROPE)):
        if places & set(group_of):
            r.add("FLAG", "law", LAW[key], "", "See references/sending-and-law.md, then ask a lawyer about your case.")
    return r
