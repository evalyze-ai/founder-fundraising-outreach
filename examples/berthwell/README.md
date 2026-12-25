# Berthwell, an invented company

Berthwell sells scheduling software to small ports. It doesn't exist, and neither do the people, firms and numbers here. It's the same company as in [No Slop Pitch Deck](https://github.com/evalyze-ai/no-slop-pitch-deck), with the same facts file, so you can see the deck and the emails agree.

| File | What it is |
|---|---|
| [facts.json](facts.json) | The numbers, plus what the founder says really happened (who she's met, who referred her) |
| [investors.csv](investors.csv) | Six investors with sources, limits and how they want to hear from founders |
| [connections-ines.csv](connections-ines.csv), [connections-tom.csv](connections-tom.csv) | Two LinkedIn exports, in LinkedIn's own format |
| [before/maren-holt.md](before/maren-holt.md) | An email that goes wrong in most of the usual ways |
| [emails/](emails/) | Three first emails, a follow-up, an intro request and the note to forward |

Try it from the top folder of the repo:

```bash
O=skills/founder-fundraising-outreach/scripts/outreach.py
E=examples/berthwell

python $O list $E/investors.csv --facts $E/facts.json
python $O paths Ines=$E/connections-ines.csv Tom=$E/connections-tom.csv --investors $E/investors.csv
python $O check $E/before/maren-holt.md --facts $E/facts.json --investors $E/investors.csv
python $O batch $E/emails --facts $E/facts.json --investors $E/investors.csv
```

A few things to notice. Maren's email comes with a possible intro, because Ines knows someone who runs a company Maren backed. Idris gets no line about himself at all. Petra mostly backs companies somewhere else, and the email says so. Tomas only takes pitches through a form, so he doesn't get one. Lena backed a possible competitor and nobody has checked her role since August, so she waits.
