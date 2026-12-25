# Changelog

## 1.0.0 (December 2026)

Rebuilt around the whole job, from the investor list to the reply.

- Starts with who to write to and how to reach them. The email comes third.
- Flags lines that sound crawled: true, specific, and nothing a person would say. Any other line about the investor is marked READ for you to judge. The 129 lines we tested it on are in `tests/crawled-lines.md`.
- Checks numbers, meetings, referrals, leads and deadlines against a facts file. It's the same file [No Slop Pitch Deck](https://github.com/evalyze-ai/no-slop-pitch-deck) uses, so the deck and the emails can't disagree.
- Finds people you know who could introduce you, from your own LinkedIn export.
- Sorts replies, and reads "we'll pass, but happy to chat" as a no.
- One follow-up by default. Before, it was three.
- New guides for picking investors, intros, silence, sending and the rules in Canada, the US, the UK and the EU.
- Every example email in the repo is tested by the repo's own check.

Gone:

- "Never read as AI" as the goal. The founder's own words come first now.
- The hard cap of 80 words, and claims about reply rates we couldn't trace to a source.
- Slides and landing pages. The deck skill does those.
- Help with every kind of email. It's for raising money.

If you used an older version, install it again. The skill now lives in `skills/founder-fundraising-outreach`.

## 0.10.0 (July 2026)

Added a guide to AI writing tells and made sounding human the top rule.

## 0.9.0 (April 2026)

First public version.
