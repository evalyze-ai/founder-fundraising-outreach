# Founder Fundraising Outreach

A free skill for Claude, Claude Code, Codex, Cursor and other AI agents. It helps founders write to the right investors, in their own words, with numbers that match the deck.

```bash
npx skills add evalyze-ai/founder-fundraising-outreach
```

Then say "help me write to this investor", or paste a reply and say "what do I say back?". Using the Claude app or something else? [See all the ways to install it](#install).

![Two emails from the same invented founder to the same invented investor, with the investor's thoughts in the margin. Before: a line about her own fund gets "I know. I work there." and 14 customers gets "Your deck says 11." After: a plain email about small ports gets "Go on then."](docs/images/before-after.png)

*Same founder, same investor, both invented. We wrote the left email by hand from habits investors complain about, and the notes in the margin are ours. You can open [the before](examples/berthwell/before/maren-holt.md), [the after](examples/berthwell/emails/1-maren-holt.md) and [the facts](examples/berthwell/facts.json) they were checked against.*

Made by [Evalyze](https://www.evalyze.ai/?utm_source=github&utm_medium=readme&utm_campaign=founder-fundraising-outreach), where early-stage founders find and reach investors. MIT licensed.

---

## Why it exists

About nine in ten first emails to investors get no reply from a person. That's [our own data](https://www.evalyze.ai/state-of-early-stage-fundraising/2026), from emails founders sent in autumn 2026.

Most tools answer that by writing more emails, with more research in each one. So investors now get a lot of messages that know their fund size, their old jobs and what they said on a podcast. The facts are right and the email still reads like a machine wrote it, because no person talks to a stranger that way.

This skill does less of that. It starts with who you're writing to, looks for someone who can introduce you, and only then writes, starting from what you said. Then a script checks it.

## Lines that sound crawled

This is the check we haven't found anywhere else. The line is true, it's specific, and nobody would say it out loud:

> Tarn & Oak writes $500K cheques into seed-stage logistics companies, and that's exactly where we are.

She knows. She works there. Here's how you'd say it if you'd simply noticed:

> I saw you backed a freight company a while back, so you may already know how much of this still runs on paper.

The rule is to name it the way you'd remember it, say why it made you write, or leave it out. [The guide](skills/founder-fundraising-outreach/references/sounds-crawled.md) has the patterns and when to ignore them. It only ever warns you, because sometimes you did work for her.

We tried to break it. On [65 template lines it had never seen](tests/crawled-lines.md), it caught 23 first time, and it wrongly flagged 7 of 64 plain ones. It knows those shapes now, and new ones will still get past it. So every other line about the investor comes back marked READ, for you to judge.

## What it catches

From the email on the left (shortened):

```
FAIL  numbers: 14 isn't in facts.json. Closest: ports that have ever paid: 12.
FAIL  numbers: $50K isn't in facts.json. Closest: monthly recurring revenue: $46.2K.
FAIL  claims: Says the round is oversubscribed or nearly full.
FLAG  crawled: Tells them about their own fund. Then turns it neatly into the pitch.
FLAG  crawled: Repeats what they said back to them.
FLAG  crawled: Congratulates a stranger.
FLAG  subject: The subject talks about the raise.
FLAG  vague-traction: No number behind this.
```

It also stops an email that says you met when you didn't, names a referral nobody gave, says you've raised money you're still asking for, has the wrong first name, says "attached" with nothing attached, goes to someone who already said no, or goes to a second person at a firm while the first is still thinking.

A FAIL is wrong. A FLAG is yours to decide. READ means no check can judge the line, so you should. If something couldn't be checked, it says NOT RUN. There's no score, and it never guesses who wrote an email.

## The deck and the emails share one set of facts

If you use our deck skill, [No Slop Pitch Deck](https://github.com/evalyze-ai/no-slop-pitch-deck), both read the same `facts.json`. Change your revenue once and an old number in an email fails the check. A pilot stays a pilot in both.

## What it does, in order

1. **Who.** Checks your list for people who can't invest, moved firms, take forms only, or backed a competitor.
2. **Way in.** Compares your team's own LinkedIn exports with the list and shows who might introduce you. It writes the ask and the note to forward.
3. **Write.** Asks you three questions and trims your answers. It won't fill gaps with things you didn't say.
4. **Check.** One email, or a whole batch, where it spots the same move repeated down the list.
5. **Follow up once.** With something new if there is something new.
6. **Answer.** Sorts the reply and drafts yours. "We'll pass, but happy to chat" is a no, and it reads it as one.
7. **Find out why nobody's answering.** After 8 emails with no reply, the answer is often luck. It does the maths.

It drafts and you send. It never connects to your inbox or scrapes anyone.

## Install

**Any agent that supports skills** (Claude Code, Codex, Cursor, Gemini CLI and others):

```bash
npx skills add evalyze-ai/founder-fundraising-outreach
```

**Or paste this into your agent** and let it do the work:

```
Install the founder-fundraising-outreach skill from https://github.com/evalyze-ai/founder-fundraising-outreach
```

**Claude Code, as a plugin:**

```
/plugin marketplace add evalyze-ai/founder-fundraising-outreach
/plugin install founder-fundraising-outreach@evalyze-outreach
```

**Codex, as a plugin:**

```bash
codex plugin marketplace add evalyze-ai/founder-fundraising-outreach
codex plugin add founder-fundraising-outreach@evalyze-outreach
```

**Claude app:** download [`founder-fundraising-outreach.zip`](founder-fundraising-outreach.zip), then open Plugins in Claude's sidebar, choose Add, then Upload plugin. If your sidebar still says Customize, go to Customize, then Skills, and upload it there. Code execution needs to be on for the checks. [Anthropic's guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude) has the current steps.

The checks need Python 3.9 or later and nothing else. Without it, the skill still interviews you, writes and reviews. Coming from version 0.10 or older? Install it again, because the files moved.

## Things to say to it

- "Help me write to this partner. Here's a voice note about what we do."
- "Here's my list of 60 investors. Who should I drop?"
- "Do I know anyone who could introduce me? Here's my LinkedIn export."
- "Does this sound like AI?" (paste your email)
- "He said 'too early for us'. What do I say back?"
- "I've sent 30 emails and heard nothing."
- "Write the recap from this morning's call."
- "She went quiet two weeks after a good meeting."

You can use the checks without an AI too:

```bash
python skills/founder-fundraising-outreach/scripts/outreach.py check email.md --facts facts.json --investors investors.csv
python skills/founder-fundraising-outreach/scripts/outreach.py paths Connections.csv --investors investors.csv
python skills/founder-fundraising-outreach/scripts/outreach.py reply reply.txt
python skills/founder-fundraising-outreach/scripts/outreach.py luck --sent 8
```

The scripts make no network calls, so your list and your numbers stay on your machine. Inside an AI agent, your files go wherever that agent normally sends them.

## What it's based on

We read what investors have said in public this year, the few datasets that exist on investor email, and the code of other outreach and writing skills. [evidence.md](skills/founder-fundraising-outreach/references/evidence.md) lists every source with its date and what it can't tell you. A few that shaped it:

- We tested four openings on 2,400 emails in March. ["Saw your investment in [Company]" got 2.1% replies, and "Saw your focus on [sub-sector]" got 14.6%](https://evalyze.substack.com/p/we-tested-4-investor-openers-on-2400). The looser line did better, though the winner also asked an easier question.
- [Danielle Blount of Bold Ventures](https://pages.nasdaqcenter.org/classes/getting-the-investor-meeting) deletes emails that AI wrote. The cold email she did fund mentioned an old job of hers in passing and said why the founder thought she'd care.
- In [a survey of 67 VCs](https://vchappens.substack.com/p/the-vc-inbound-and-a-bit-of-outbound), 87% want the deck at first contact, and other investors say not to attach one. So the skill does what each investor's page says.
- On Evalyze, a follow-up gets a reply 4.5% of the time, about half the rate of a first email. That's worth one, and it isn't a reason to send five.

## What it can't do

- It can't tell whether your facts are true. It can tell whether the email agrees with what you wrote down.
- It can't promise replies. Nobody honest can.
- It won't say whether AI wrote something. Those tools are wrong too often, especially about people writing in a second language.
- A LinkedIn connection isn't a relationship. It finds names, and you know which ones would vouch for you.
- The rules on writing to investors differ by country. [The guide](skills/founder-fundraising-outreach/references/sending-and-law.md) says what to ask a lawyer.
- The word checks are in English.

## What's inside

```
skills/founder-fundraising-outreach/
  SKILL.md               how the agent works, step by step
  references/            picking investors, intros, first emails, crawled lines, replies, diligence, sending, evidence
  scripts/outreach.py    list, paths, check, batch, reply, compare, luck
examples/berthwell/      an invented company's list, intros, emails and facts
tests/                   75 tests, the 129 lines above, and prompts to try by hand
```

Got an email that came out wrong? [Open an issue](https://github.com/evalyze-ai/founder-fundraising-outreach/issues) and change the names first. We make the changes ourselves and name you in the [changelog](CHANGELOG.md) if yours goes in. [CONTRIBUTING.md](CONTRIBUTING.md) says what helps most.

More free skills from us: [No Slop Pitch Deck](https://github.com/evalyze-ai/no-slop-pitch-deck) and [YC Application Coach](https://github.com/evalyze-ai/yc-application-coach).
