# Lines that sound crawled

A tool that has read everything about someone writes a certain kind of sentence. It's true. It's specific. And no person would say it.

> Tarn & Oak writes $500K to $1.5M cheques into seed-stage logistics companies across the UK and the Nordics, and that's exactly where we are.

She knows. She works there. What the line really says is "something looked you up". Investors have started to describe this as the giveaway, more than any single word.

## The rule

**Name it the way you'd remember it. Say why it made you write. Or leave it out.**

People remember loosely. A week after reading about someone you'd say "she used to run some kind of clean tech incubator". You wouldn't have the name, the year and the size of the fund. So the test isn't how many facts there are. It's how finely each one is cut.

| Sounds looked up | Sounds like a person |
|---|---|
| You led Loadline's $4M seed in March 2025. | I saw you backed a freight company a while back. |
| You said on the Slack Water podcast that "ports are the last analogue industry". | I liked what you said about ports being behind. It's why I'm writing. |
| You ran operations at Loadline before joining Tarn & Oak. | You used to run a freight operation, so I think you'll get this faster than most. |
| Your fund backs pre-seed and seed companies in logistics. | (nothing, or) Are you still looking at logistics? |
| Congrats on closing Fund II! | (nothing) |

## What gives it away

- **Telling them a fact about themselves.** "You run the seed programme." A person says "I saw you run the seed programme", because the news is that you noticed.
- **The neat turn.** A fact about them, then "and that's what we do", "which is where we are", "so you've seen this". Both halves match too well.
- **Their own fund, read back.** Cheque size, stage, region, fund number.
- **Quotes as proof of reading.** Quoting someone's first sentence back at them shows a tool can copy.
- **Their CV.** Old jobs, schools, boards, years.
- **Congratulations** to someone you've never met.
- **Where you looked.** "According to your website." "I came across your profile."
- **More than one researched line.** Keep the one you'd still remember tomorrow.
- **Something old** told as if it's news.
- **Bits of the profile left in.** An emoji from their LinkedIn name. "Ventures, LLC".
- **Numbers nobody says out loud**, about your own company too. "$46,217" is a spreadsheet. "$46K" is a person. Round to what's true, never up to what's prettier.
- **The same move down the list.** One line like this might be a choice. In thirty emails it's a template, and `batch` will say so.

```email flag crawled
To: Maren Holt
Firm: Tarn & Oak Ventures
Subject: Scheduling software for small ports

Hi Maren,

Tarn & Oak writes $500K cheques at pre-seed and seed across the UK, and that's exactly where we are.

Berthwell is scheduling software for small ports. I was a harbourmaster before this. 11 ports pay us $46.2K a month, and most came through another harbourmaster.

We're raising a $3.2M seed. Can I send you the deck?

Ines
```

```email flag crawled
To: Maren Holt
Firm: Tarn & Oak Ventures
Subject: Scheduling software for small ports

Hi Maren,

You ran operations at Loadline before Tarn & Oak, so you've seen this problem up close.

Berthwell is scheduling software for small ports. I was a harbourmaster before this. 11 ports pay us $46.2K a month, and most came through another harbourmaster.

We're raising a $3.2M seed. Can I send you the deck?

Ines
```

The same email with a line a person would write:

```email pass
To: Maren Holt
Firm: Tarn & Oak Ventures
Subject: Scheduling software for small ports

Hi Maren,

You used to run a freight operation, so I think you'll get this faster than most.

Berthwell is scheduling software for small ports. I was a harbourmaster before this. 11 ports pay us $46.2K a month, and most came through another harbourmaster.

We're raising a $3.2M seed. Can I send you the deck?

Ines
```

## Specific is still good

None of this means vague. Investors also skip emails that could have gone to anyone. The specific part should be your reason, not your research. "Your focus on port software is why I'm writing" is specific. So is "you mostly do fintech, so this is a stretch".

If the founder really was there, read it twice or worked with them, the plain true version always beats a researched one. Ask. Then keep the line even if the check flags it, with the reason at the top of the file:

```
Keep: crawled (I worked for her at Loadline)
```

The check gives a FLAG and never a FAIL here. It knows what these lines usually look like. It doesn't know what happened.

It also doesn't know every shape. While building it we wrote 65 template-style lines it had never seen, and it caught 23 of them first time. It also flagged 7 of 64 plain human ones. We taught it the ones it missed, and the next batch will still get past it. So any other sentence about the investor comes back as READ, for a person to judge with the rule above. That's the part that matters.
