# The files

`outreach.py new FOLDER` makes starters. It never overwrites a file that's already there.

## facts.json

The same format as [No Slop Pitch Deck](https://github.com/evalyze-ai/no-slop-pitch-deck), so the deck and the emails can't disagree. Each number is one record:

```json
"mrr": {
  "value": 46200,
  "show": "$46.2K",
  "what": "monthly recurring revenue, US dollars",
  "as_of": "2026-11-30",
  "status": "actual",
  "source": "Billing ledger"
}
```

`status` is one of `actual`, `signed`, `pilot`, `target`, `estimate`, `third_party`. The check wants the matching word near the number, so a pilot reads as a pilot.

Honest rounding passes. $46,200 can be "$46K", "about $46K" or "over $45K". It can't be "about $50K". Say "a month" or "a year" in `what`, because the check uses it: a yearly price won't pass as monthly revenue.

Names with a number in them ("Berth 2") go in `names`, so they aren't read as claims.

For outreach, add this. It's where the founder writes down what really happened:

```json
"outreach": {
  "sender": {"name": "Ines", "email": "ines@berthwell.example", "country": "UK"},
  "confirmed": {
    "met": ["Dele Marsh"],
    "events": ["Small Ports Day"],
    "referrals": ["Sofia Renn"],
    "customers_we_can_name": [],
    "commitments": [],
    "lead": "",
    "deadline": "",
    "oversubscribed": false
  }
}
```

An email that says "great to meet you", "Sofia suggested I write" or "we have a lead" fails until it's in here. Only the founder fills this in.

## investors.csv

One line per person. `name` and `firm` are needed, and so is `source` before a first email. The rest is explained in [picking-investors.md](picking-investors.md). Dates look like 2026-12-10. `status` moves through `new`, `sent`, `replied`, `meeting`, `passed`, `opted_out`, `skip`.

## An email

A plain .md or .txt file. Headers on top, a blank line, then the text exactly as it will be sent:

```
To: Maren Holt <maren@tarnandoak.example>
Firm: Tarn & Oak Ventures
Subject: Scheduling software for small ports
Kind: first

Hi Maren,
```

- `Kind`: `first`, `followup`, `dm`, `intro` (asking someone for an intro), `forwardable`, `reply`, `recap`, `update`. Leave it out for a first email.
- `Attach: deck.pdf` if something is attached.
- `Goes-by: Bob` when Robert signs as Bob.
- `Hook-date: 2026-10-08` for when the thing you mention happened.
- `Keep: crawled (I worked for her)` to keep a flagged line on purpose. FAILs can't be kept.
- Put an address or a "tell me to stop" line under a line with just `--`. It won't count towards the length.

## What stays on your machine

The scripts make no network calls and send nothing. These files hold investor names and private numbers, so keep them out of public folders and public repos. Inside an AI agent, files go wherever that agent normally sends them.
