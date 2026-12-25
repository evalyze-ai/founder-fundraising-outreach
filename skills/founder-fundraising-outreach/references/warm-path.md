# Finding a way in

Ask this before every cold email: who do we already know who knows them?

## Get the export

On LinkedIn: Me, Settings & Privacy, Data privacy, Get a copy of your data, Connections. LinkedIn emails a file. Inside is `Connections.csv`. Each person on the team exports their own. Most email addresses will be missing, and that's normal.

Then list a few companies each investor backed in the `portfolio` column and run:

```
outreach.py paths Ana=ana.csv Tom=tom.csv --investors investors.csv
```

You get people who are connected to the investor, who run a company they backed, or who work at the firm. The best intro usually comes from a founder they backed who's doing well.

A match isn't a relationship. For each one, ask the founder: would this person remember you, and would they put their name next to yours? If the honest answer is "we met once", go cold instead. A lukewarm intro tells the investor that someone who knows you wasn't sure.

## Ask the person in the middle

Two separate messages. The first is to them, and makes it easy to say no:

```email pass
To: Sofia Renn
Kind: intro

Hi Sofia,

We've started raising Berthwell's seed round, and Maren Holt at Tarn & Oak is near the top of my list. I think she backed Loadline early on.

How well do you know her these days? If you'd be comfortable with it, could you ask whether she's open to a note from me? There's a short version below you can forward.

If it isn't that kind of relationship, just tell me and I'll write to her myself.

Ines
```

The second stands alone, because it will be forwarded without the first:

```email pass
Subject: Berthwell, scheduling software for small ports
Kind: forwardable

Hi Sofia,

Would you mind passing this on to Maren?

Berthwell plans berths, tides and pilots for small ports, most of which still use a whiteboard. I was a harbourmaster for eight years, and Tom built scheduling for airport ground crews.

11 ports pay us $46.2K a month. At the six with a full year of logs, ships wait about a third less.

We're raising a $3.2M seed. I'd like 20 minutes with Maren to find out if ports are something Tarn & Oak would look at, and a quick no is fine.

Ines
```

- Ask them to check first. An intro both sides agreed to is worth more than a surprise.
- Write what the company does. Never write their praise for you.
- Ask for one or two people, not a list.
- When they do it, thank them, reply the same day and tell them how it went.

If nothing has happened after a week, let them off the hook kindly and write cold. Don't say in the cold email that they were going to introduce you.

## Using their name

Only with their permission, and only the true version. "Sofia Renn suggested I write to you" when she did. "I know Sofia from Loadline" when that's all it is. "A mutual friend" with no name makes people suspicious, so the check fails it.
