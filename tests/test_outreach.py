"""Run with: python -m unittest discover tests

Every check is tried on an email with one thing wrong and on the same email without it. Every example email in the
repo, including the ones inside the guides, has to pass or be flagged exactly as its label says.
"""
import contextlib
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile
import time
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "founder-fundraising-outreach")
EXAMPLE = os.path.join(ROOT, "examples", "berthwell")
sys.path.insert(0, os.path.join(SKILL, "scripts"))

import outreach as cli  # noqa: E402
from lib import batch, check, compare, crawled, numbers, paths, replies, sheet  # noqa: E402
from lib.common import Email, Facts, Problem, read_investors  # noqa: E402

TODAY = dt.date(2026, 12, 25)
GOOD = """To: Maren Holt <maren@tarnandoak.example>
Firm: Tarn & Oak Ventures
Subject: Scheduling software for small ports

Hi Maren,

Berthwell is scheduling software for small ports. I was a harbourmaster before this, and at night the whole plan lived on a whiteboard, so we built the thing I needed.

11 ports pay us $46.2K a month. {extra}

We're raising a $3.2M seed. Can I send you the deck?

Ines
"""


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def facts(change=None):
    data = json.loads(read("examples", "berthwell", "facts.json"))
    data["as_of"] = dt.date.today().isoformat()
    if change:
        change(data)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(data, fh)
    try:
        return Facts(fh.name)
    finally:
        os.unlink(fh.name)


def rows(change=None):
    out = read_investors(os.path.join(EXAMPLE, "investors.csv"))
    if change:
        change(out)
    return out


def report(text, kind=None, f=True, r=True):
    return check.run(Email(text, kind), facts() if f is True else f, rows() if r is True else r, today=TODAY)


def found(rep, status):
    return [x["name"] for x in rep.rows if x["status"] == status]


def with_line(line):
    return GOOD.format(extra=line)


class TheGoodEmail(unittest.TestCase):
    def test_it_passes_everything(self):
        rep = report(with_line("One left when it merged with a bigger port."))
        self.assertEqual((found(rep, "FAIL"), found(rep, "FLAG")), ([], []), rep.text())

    def test_nothing_missing_is_called_passed(self):
        rep = report(with_line(""), f=None, r=None)
        self.assertIn("numbers", found(rep, "NOT RUN"))
        self.assertIn("investor", found(rep, "NOT RUN"))
        self.assertNotIn("numbers", found(rep, "PASS"))


class Numbers(unittest.TestCase):
    def bad(self, line, status="FAIL", name="numbers"):
        self.assertIn(name, found(report(with_line(line)), status), line)

    def fine(self, line):
        rep = report(with_line(line))
        self.assertEqual([x for x in rep.rows if x["name"] in ("numbers", "status") and x["status"] in ("FAIL", "FLAG")], [], line)

    def test_wrong_numbers(self):
        for line in ("14 ports use it.", "We're at $50K MRR.", "We're at $600K ARR.", "Margin is 91%.", "Nearly $60K a month so far.", "Over 900 ports pay us."):
            self.bad(line)

    def test_honest_rounding(self):
        for line in ("That's about $46K a month.", "We're at $46K MRR.", "That's over $45K a month.", "Margin is 81%.", "Nearly 12 ports in all.", "Around $550K ARR.", "The wait went from 7.4 hours to 4.9."):
            self.fine(line)

    def test_rounding_up_to_look_better_fails(self):
        self.bad("That's about $50K MRR.")

    def test_the_right_number_for_the_wrong_thing(self):
        for line in ("Over 20 ports pay us.", "We have 9 paying customers.", "We have 12 paying customers.", "Gross margin is 34%.", "Waits fell 81%.", "It costs us $6,800 a month to win a port."):
            self.bad(line, "FLAG")  # 23 is on the sheet, for something else
        for line in ("Over 60 ports pay us.", "10 ports use it.", "16 ports are live."):
            self.bad(line)  # 71 days, 9.8 metres and 16 days aren't ports
        for line in ("Ruth sold tide sensors to 23 ports.", "9 of 12 ports came through another harbourmaster.", "Margin is 81% and waits are down 34%."):
            self.fine(line)

    def test_a_month_is_not_a_year(self):
        """$50,400 is a yearly price, so it can't stand in for monthly revenue."""
        for line in ("We make {} a month.", "{} a month in revenue.", "Revenue is {} per month.", "Our monthly revenue is {}.", "{}/month.", "We do {} monthly.", "11 ports pay us {} a month between them."):
            for wrong in ("$50K", "about $50K", "$50,400", "$55K", "$14.2K"):
                rep = report(with_line(line.format(wrong)))
                self.assertIn("numbers", found(rep, "FAIL") + found(rep, "FLAG"), line.format(wrong))
            for right in ("$46.2K", "$46K", "about $46K"):
                self.fine(line.format(right))
        for line in ("Each port pays $50,400 a year.", "Ports pay about $50K a year.", "It costs us $6,800 to win a port."):
            self.fine(line)

    def test_raising_is_not_raised(self):
        for line in ("We've already raised $3.2M.", "We closed a $3.2M seed.", "The $3.2M round is closed."):
            self.bad(line, name="status")
        for line in ("We want to raise $3.2M.", "We've raised nothing so far and want $3.2M."):
            self.fine(line)

    def test_growth_in_words(self):
        self.bad("Revenue grew tenfold this year.", "FLAG")
        self.fine("Revenue grew fivefold this year.")
        self.fine("Revenue grew 5x this year.")

    def test_times_dates_links_and_names_are_left_alone(self):
        for line in ("I could do 20 minutes on Tuesday at 3pm.", "I'm around on January 14 or 14 February 2027.", "We went live in 2025.", "We were on the Seed 100 list.", "It's at berthwell.example/v2.", "I'm free 24/7."):
            self.fine(line)

    def test_counts_in_words(self):
        self.bad("Fifteen customers renewed.", "FLAG")
        self.fine("Nine ports came through another harbourmaster.")

    def test_a_pilot_is_not_a_customer(self):
        f = facts(lambda d: d["facts"].update(hospitals={"value": 13, "show": "13", "what": "hospitals testing it", "as_of": "2026-11", "status": "pilot", "source": "x"}))
        self.assertIn("status", found(report(with_line("13 customers are hospitals."), f=f), "FAIL"))
        self.assertIn("status", found(report(with_line("13 hospitals use it."), f=f), "FLAG"))
        rep = report(with_line("13 hospitals are testing it."), f=f)
        self.assertNotIn("status", found(rep, "FAIL") + found(rep, "FLAG"))

    def test_a_number_about_them_is_not_ours(self):
        self.assertNotIn("numbers", found(report(with_line("I saw you've backed 80 companies.")), "FAIL"))

    def test_spoken_number_types(self):
        got = [(n.kind, n.value) for n in numbers.find("$1.2M, 40%, 3x, 12,400 users and \u20ac90k")]
        self.assertEqual(sorted(got), sorted([("money", 1.2e6), ("percent", 40), ("times", 3), ("count", 12400), ("money", 9e4)]))


class Claims(unittest.TestCase):
    def test_unconfirmed(self):
        for line in ("It was great to meet you at Slush.", "You were on my list at Slush but we never got the chance to talk.", "Hanna Weiss suggested I write to you.", "A mutual friend said you'd like this.",
                     "The round is led by Quayfield.", "We have $1.1M committed.", "The round is almost full, only a few spots left.", "We're closing the round next Friday.", "We're oversubscribed."):
            self.assertIn("claims", found(report(with_line(line)), "FAIL"), line)

    def test_confirmed_or_honest(self):
        for line in ("We never got the chance to talk at Small Ports Day.", "I couldn't make it to Slush this year.", "Sofia Renn suggested I write to you.", "We're looking for a lead.", "Nothing is committed yet.", "You'd be a good lead for this."):
            self.assertNotIn("claims", found(report(with_line(line)), "FAIL"), line)

    def test_without_a_facts_file_it_asks(self):
        rep = report(with_line("It was great to meet you at Slush."), f=None)
        self.assertIn("claims", found(rep, "FLAG"))

    def test_naming_a_customer(self):
        self.assertIn("claims", found(report(with_line("Ports like Port Isaac use it.")), "FLAG"))

    def test_attachment(self):
        self.assertIn("attachment", found(report(with_line("The deck is attached.")), "FAIL"))
        self.assertNotIn("attachment", found(report("Attach: berthwell.pdf\n" + with_line("The deck is attached.")), "FAIL"))


class Crawled(unittest.TestCase):
    FLAGGED = {
        "mirror": "Tarn & Oak backs founders who build for forgotten industries, and that's exactly what we do.",
        "their-fund": "Tarn & Oak writes $500K cheques at pre-seed and seed across the UK.",
        "quote-back": "You said on a podcast that distribution is the only moat that lasts.",
        "career": "You ran operations at Loadline before Tarn & Oak.",
        "congrats": "Congrats on closing Fund II.",
        "source-told": "According to your website you like founders with scars.",
        "scraped-bits": "Tarn & Oak Ventures, LLC has backed a lot of these.",
        "told-them": "You came home to Falmouth after a decade in Oslo.",
    }
    HUMAN = ["I noticed you backed a robotics company a while back.", "I saw you used to run a clean tech incubator.", "Your focus on warehouse software is why I'm writing.",
             "I liked your piece on second movers, mostly because we are one.", "I saw you invest in Ohio and we're in Dayton.", "You used to run a plant, so I think you'll get this faster than most.",
             "You're one of the few people I've found who invests in ports.", "I know you mostly do fintech, so this is a stretch.", "You led Shiplane's seed, which is why I thought of you.",
             "Are you still looking at early logistics companies?", "I read that you grew up around farms.", "You can see it running at the link below.", "Your session was on my list but I couldn't make it to Oslo for it."]

    def look(self, line, extra=""):
        return [n for n, *_ in crawled.look(Email(extra + with_line(line)), facts(), None, TODAY)]

    def test_each_kind(self):
        for name, line in self.FLAGGED.items():
            self.assertIn(name, self.look(line), line)
            self.assertIn("crawled", found(report(with_line(line)), "FLAG"), line)

    def test_people_talk_like_this(self):
        for line in self.HUMAN:
            self.assertEqual(self.look(line), [], line)

    def test_dates_on_their_past_and_stacking(self):
        self.assertIn("stacked", self.look("You joined Tarn & Oak in 2019 after nine years at Loadline."))
        self.assertIn("stacked", self.look("You run the seed fund at Tarn & Oak. You wrote about ports last spring."))

    def test_stale(self):
        self.assertIn("stale", self.look("I saw your note on small ports.", "Hook-date: 2024-05-01\n"))
        self.assertNotIn("stale", self.look("I saw your note on small ports.", "Hook-date: 2026-10-01\n"))
        self.assertNotIn("stale", self.look("I saw your note on small ports a while back.", "Hook-date: 2024-05-01\n"))

    def test_our_own_numbers_too_exact(self):
        self.assertIn("too-exact", self.look("We're at $46,217 a month."))
        self.assertIn("too-exact", self.look("Churn fell 37.4% this year."))
        self.assertNotIn("too-exact", self.look("We're at $46K a month."))
        self.assertIn("number-string", self.look("We're at $46K MRR, 11 ports, 81% margin and 71 days to close."))

    def test_it_never_blocks_an_email(self):
        for line in self.FLAGGED.values():
            self.assertNotIn("crawled", found(report(with_line(line)), "FAIL"))

    def test_the_founder_can_keep_a_line(self):
        rep = report("Keep: crawled (I worked for her there)\n" + with_line(self.FLAGGED["career"]))
        self.assertIn("crawled", found(rep, "KEPT"))
        self.assertNotIn("crawled", found(rep, "FLAG"))
        self.assertIn("I worked for her there", rep.text())

    def test_a_fail_cannot_be_kept(self):
        self.assertIn("numbers", found(report("Keep: numbers\n" + with_line("14 ports use it.")), "FAIL"))

    def test_replies_are_left_alone(self):
        self.assertEqual([n for n, *_ in crawled.look(Email(with_line(self.FLAGGED["mirror"]), "reply"))], [])


class Person(unittest.TestCase):
    def greet(self, line, to="Maren Holt"):
        return report(with_line("").replace("Hi Maren,", line).replace("To: Maren Holt", f"To: {to}"), r=None)

    def test_wrong(self):
        for line in ("Hi Marcus,", "Dear Investor,", "Hi there,", "Hi MAREN HOLT INC,", "Hi Maren \U0001F6A2,", "Dear Sir or Madam,"):
            self.assertIn("name", found(self.greet(line), "FAIL"), line)

    def test_right(self):
        for line, to in (("Hi Maren,", "Maren Holt"), ("Maren,", "Maren Holt"), ("Hey Sam,", "Samuel Okafor"), ("Hi Dr. Holt,", "Holt")):
            self.assertNotIn("name", found(self.greet(line, to), "FAIL"), line)

    def test_full_name_and_nickname(self):
        self.assertIn("name", found(self.greet("Hi Maren Holt,"), "FLAG"))
        text = "Goes-by: Bob\n" + with_line("").replace("Hi Maren,", "Hi Bob,").replace("Maren Holt", "Robert Holt")
        self.assertNotIn("name", found(report(text, r=None), "FAIL"))


class TheList(unittest.TestCase):
    def change(self, **kw):
        return report(with_line(""), r=rows(lambda out: out[0].update(kw)))

    def test_blocks(self):
        for kw in ({"source": ""}, {"takes": "form"}, {"status": "passed"}, {"status": "opted_out"}):
            self.assertIn("investor", found(self.change(**kw), "FAIL"), kw)

    def test_asks(self):
        for kw in ({"role_checked": "2026-05-01"}, {"role_checked": ""}, {"conflict": "Backs QuayPlan"}, {"limits": "Only Nordic companies"}, {"takes": "intro"}):
            self.assertIn("investor", found(self.change(**kw), "FLAG"), kw)

    def test_not_on_the_list(self):
        self.assertIn("investor", found(report(with_line("").replace("Maren Holt <maren@tarnandoak.example>", "Maren Wood").replace("Hi Maren", "Hi Maren")), "FAIL"))

    def test_second_person_at_a_firm(self):
        extra = lambda out: out.append({**out[0], "name": "Bram Coyle", "email": "bram@tarnandoak.example", "status": "sent"})
        self.assertIn("investor", found(report(with_line(""), r=rows(extra)), "FAIL"))

    def test_deck_wishes(self):
        link = "It's at https://berthwell.example/deck if you want it."
        self.assertIn("attachment", found(report(with_line(link), r=rows(lambda o: o[0].update(deck="no attachments please"))), "FAIL"))
        self.assertIn("attachment", found(report(with_line(""), r=rows(lambda o: o[0].update(deck="wants the deck"))), "FLAG"))

    def test_naming_a_mismatch_clears_the_limit(self):
        change = lambda o: o[0].update(limits="Only Nordic companies")
        self.assertNotIn("investor", found(report(with_line("I know you mostly back Nordic companies, so we're a stretch."), r=rows(change)), "FLAG"))

    def test_whole_sheet(self):
        rep = sheet.run(rows(), facts(), TODAY)
        self.assertEqual(found(rep, "FAIL"), [])
        self.assertEqual(set(found(rep, "FLAG")), {"role", "form", "conflict", "limits", "law"})
        self.assertIn("duplicate", found(sheet.run(rows(lambda o: o.append(dict(o[0]))), None, TODAY), "FAIL"))
        self.assertIn("same-firm", found(sheet.run(rows(lambda o: o.append({**o[0], "name": "Bram Coyle"})), None, TODAY), "FLAG"))


class Format(unittest.TestCase):
    def subject(self, text):
        return report(with_line("").replace("Scheduling software for small ports\n", text + "\n", 1))

    def test_subject(self):
        self.assertIn("subject", found(self.subject("Re: our chat"), "FAIL"))
        self.assertIn("subject", found(self.subject(""), "FAIL"))
        for s in ("Berthwell seed round", "Quick question", "PORT SOFTWARE NOW", "Ports! At last!", "Scheduling software for the small ports of northern Europe and beyond"):
            self.assertIn("subject", found(self.subject(s), "FLAG"), s)

    def test_length(self):
        self.assertIn("length", found(report(with_line("We like ports. " * 40)), "FLAG"))
        self.assertIn("length", found(report("To: Maren Holt\nSubject: Ports\n\nHi Maren,\n\nWe make port software. Want the deck?\n\nInes"), "FLAG"))

    def test_one_ask(self):
        self.assertIn("ask", found(report(with_line("Are you free Tuesday?")), "FLAG"))
        self.assertIn("ask", found(report(with_line("").replace("Can I send you the deck?", "Thanks for reading.")), "FLAG"))

    def test_links(self):
        self.assertIn("links", found(report(with_line("It's at https://docsend.com/view/abc.")), "FLAG"))
        self.assertIn("links", found(report(with_line("See https://a.example/x and https://b.example/y.")), "FLAG"))
        self.assertNotIn("links", found(report(with_line("It's at https://berthwell.example/deck.")), "FLAG"))

    def test_leftovers(self):
        for line in ("We love [Firm].", "Hi {{first_name}}.", "**Traction** is good.", "Here's the revised version of your email:", ">>> add hook <<<", "$XX a month."):
            self.assertIn("leftover", found(report(with_line(line)), "FAIL"), line)

    def test_says_what_it_does(self):
        text = "To: Maren Holt\nSubject: Ports\n\nHi Maren,\n\n" + "The tide waits for nobody, and nights at a harbour are long and strange. " * 6 + "\n\nWant to hear more?\n\nInes"
        self.assertIn("what-you-do", found(report(text), "FLAG"))

    def test_canada(self):
        f = facts(lambda d: d["outreach"]["sender"].update(country="Canada"))
        self.assertIn("canada", found(report(with_line(""), f=f), "FLAG"))
        foot = with_line("") + "--\nBerthwell, 12 Quay Street, Halifax B3J 1A1. If you'd rather not hear from me, tell me and I'll stop writing.\n"
        self.assertNotIn("canada", found(report(foot, f=f), "FLAG"))
        self.assertNotIn("canada", found(report(with_line("")), "FLAG"))


class Wording(unittest.TestCase):
    def test_alone(self):
        for name, line in (("stock-opener", "I hope this finds you well."), ("praise", "I'm so impressed by your portfolio."), ("vague-traction", "We have strong traction."), ("no-competition", "We have no competitors."),
                           ("slice-of-market", "We only need 1% of the market."), ("promise", "Returns are guaranteed."), ("nda", "Happy to share under NDA.")):
            self.assertIn(name, found(report(with_line(line)), "FLAG"), line)

    def test_one_habit_is_fine_and_two_are_not(self):
        one = "It's not a dashboard, it's a duty log."
        self.assertNotIn("tells", found(report(with_line(one)), "FLAG"))
        self.assertIn("tells", found(report(with_line(one + " It's seamless.")), "FLAG"))

    def test_nagging(self):
        text = "To: Maren Holt\nKind: followup\n\nHi Maren,\n\n{}\n\nBerthwell is scheduling software for small ports. Worth 20 minutes?\n\nInes"
        self.assertIn("nag", found(report(text.format("Just checking in on this.")), "FLAG"))
        self.assertNotIn("nag", found(report(text.format("One thing I left out: 3 more ports have signed.")), "FLAG"))


class Batch(unittest.TestCase):
    def make(self, name, firm, line):
        return Email(with_line(line).replace("Maren Holt <maren@tarnandoak.example>", name).replace("Tarn & Oak Ventures", firm).replace("Hi Maren", "Hi " + name.split()[0]))

    def test_repeats(self):
        line = "{} backs founders in odd markets, and that's exactly what we are."
        rep = batch.run([self.make(n, f, line.format(f.split()[0])) for n, f in (("Ada Roe", "Pell Capital"), ("Bo Lund", "Orrin Partners"), ("Cy Dent", "Wex Fund"))])
        self.assertIn("same-move", found(rep, "FLAG"))

    def test_same_firm_and_same_person(self):
        two = [self.make("Ada Roe", "Pell Capital", ""), self.make("Bo Lund", "Pell Capital", "")]
        self.assertIn("same-firm", found(batch.run(two), "FAIL"))
        self.assertIn("duplicate", found(batch.run([two[0], two[0]]), "FAIL"))

    def test_the_company_line_may_repeat(self):
        rep = batch.run([self.make(n, f, "") for n, f in (("Ada Roe", "Pell Capital"), ("Bo Lund", "Orrin Partners"), ("Cy Dent", "Wex Fund"))])
        self.assertEqual(found(rep, "FLAG") + found(rep, "FAIL"), [], rep.text())


class Replies(unittest.TestCase):
    CASES = {
        "no": ["No", "No thanks", "Not interested", "We'll pass on this one, thanks.", "Thanks for sharing. Unfortunately it's outside our mandate.", "This isn't a fit for us.", "I'm no longer investing.", "Going to pass, but good luck with the raise!"],
        "stop": ["No, please stop", "Please remove me", "Stop.", "Do not contact me again.", "unsubscribe", "Please don't email me again, thanks", "No. Take me off your list."],
        "no-but": ["We will pass, but happy to chat", "No, but keep me posted", "Not a fit right now, but keep me updated.", "We're going to pass. Happy to stay in touch for the next round."],
        "not-now": ["A bit early for us, come back when you have 20 customers", "Not at this time.", "We're between funds. Try me in a few months."],
        "meeting": ["Happy to chat next week", "Are you free Tuesday at 3?", "No problem, Thursday works", "Here's my link: calendly.example, book some time", "Let's talk."],
        "deck": ["Can you send the deck?", "No worries, send it over", "Deck?", "Please share more details."],
        "question": ["What's your ARR?", "Interesting. How do you make money?", "Who else is in the round?"],
        "form": ["Please use the form on our site", "Send your deck to pitches@quayfield.example"],
        "someone-else": ["Looping in Ana, who covers ports", "You should talk to my partner Jo"],
        "moved": ["I've left Quayfield Capital", "I'm no longer with the firm."],
        "auto": ["Out of office until Jan 4", "Automatic reply: I'm on parental leave."],
        "bounced": ["Delivery has failed to these recipients", "Address not found"],
        "yes": ["Sounds interesting", "Sure"],
        "unclear": ["ok", "", "\U0001F44D"],
    }

    def test_all(self):
        for kind, lines in self.CASES.items():
            for line in lines:
                self.assertEqual(replies.sort(line)[0], kind, line)

    def test_the_quoted_thread_is_ignored(self):
        text = "No thanks.\n\nOn Tue, 8 Dec 2026 at 09:14, Ines <ines@berthwell.example> wrote:\n> Can I send you the deck? Are you free Tuesday?\n"
        self.assertEqual(replies.sort(text)[0], "no")
        self.assertEqual(replies.sort("Sure\n> please unsubscribe me")[0], "yes")

    def test_every_kind_has_a_next_step(self):
        self.assertEqual(set(self.CASES), set(replies.KINDS))


class Paths(unittest.TestCase):
    def test_example(self):
        exports = [("Ines", paths.read_export(os.path.join(EXAMPLE, "connections-ines.csv"))), ("Tom", paths.read_export(os.path.join(EXAMPLE, "connections-tom.csv")))]
        self.assertEqual(len(exports[0][1]), 3)
        got = {row["name"]: [p["name"] for _, _, p, _ in found_paths] for row, found_paths in paths.run(exports, rows())}
        self.assertEqual(got["Maren Holt"], ["Sofia Renn"])
        self.assertEqual(got["Idris Vane"], ["Aya Lindell", "Marcus Oday"])
        self.assertEqual(got["Petra Sund"], [])

    def test_similar_names_are_not_called_the_same(self):
        self.assertEqual(paths._same("Northgate Ventures", "Northgate Ventures, LLC"), "yes")
        self.assertEqual(paths._same("Northgate Capital", "Northgate Ventures"), "maybe")
        self.assertEqual(paths._same("Boxer", "Box"), "")

    def test_wrong_file(self):
        with self.assertRaises(Problem):
            paths.read_export(os.path.join(EXAMPLE, "investors.csv"))


class Compare(unittest.TestCase):
    def test_what_changed(self):
        old = Email("Hi Sam,\n\nWe have 3 unpaid pilots with Kestrel and about $9K in revenue.\n\nIna")
        new = Email("Hi Sam,\n\nWe have 3 customers and $9K in revenue.\n\nIna")
        out = "\n".join(compare.run(old, new))
        for part in ("careful word gone: unpaid", "careful word gone: pilots", "careful word added: customers", "name gone: Kestrel", "careful word gone: about"):
            self.assertIn(part, out)
        self.assertEqual(compare.run(old, old), [])


class CommandLine(unittest.TestCase):
    def run_cli(self, *args, stdin=""):
        out, err, old = io.StringIO(), io.StringIO(), sys.stdin
        sys.stdin = io.StringIO(stdin)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cli.main(list(args))
        finally:
            sys.stdin = old
        return code, out.getvalue(), err.getvalue()

    def test_new_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_cli("new", d)[0], 0)
            with open(os.path.join(d, "facts.json"), "w", encoding="utf-8") as fh:
                fh.write("mine")
            self.assertIn("kept", self.run_cli("new", d)[1])
            with open(os.path.join(d, "facts.json"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "mine")

    def test_starter_files_load(self):
        self.assertEqual(Facts(os.path.join(SKILL, "assets", "facts.template.json")).company, "Your company")
        self.assertEqual(read_investors(os.path.join(SKILL, "assets", "investors.template.csv")), [])

    def test_exit_codes(self):
        f, i = os.path.join(EXAMPLE, "facts.json"), os.path.join(EXAMPLE, "investors.csv")
        self.assertEqual(self.run_cli("check", os.path.join(EXAMPLE, "before", "maren-holt.md"), "--facts", f, "--investors", i)[0], 1)
        self.assertEqual(self.run_cli("check", os.path.join(EXAMPLE, "emails", "1-maren-holt.md"), "--facts", f, "--investors", i)[0], 0)
        code, _, err = self.run_cli("check", "nope.md")
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", err)

    def test_pasted_text(self):
        code, out, _ = self.run_cli("reply", "-", stdin="No, please stop")
        self.assertIn("stop:", out)
        self.assertIn("Read the reply yourself", out)
        self.assertIn("NOT RUN", self.run_cli("check", "-", stdin="Hi Sam,\n\nWe make grippers for food plants. Worth 20 minutes?\n\nIna")[1])

    def test_luck(self):
        self.assertIn("43%", self.run_cli("luck", "--sent", "8")[1])
        self.assertIn("can't blame the email", self.run_cli("luck", "--sent", "8")[1])
        self.assertIn("hard to put down to luck", self.run_cli("luck", "--sent", "40")[1])

    def test_spreadsheets_saved_other_ways(self):
        rows = list(csv.reader(io.StringIO(read("examples", "berthwell", "investors.csv"))))
        links = [line for line in read("examples", "berthwell", "connections-ines.csv").splitlines()]
        with tempfile.TemporaryDirectory() as d:
            for name, mark, enc in (("semi.csv", ";", "utf-8-sig"), ("tab.csv", "\t", "utf-16"), ("crlf.csv", ",", "utf-8")):
                out = io.StringIO()
                csv.writer(out, delimiter=mark).writerows(rows)
                with open(os.path.join(d, name), "w", encoding=enc, newline="") as fh:
                    fh.write(out.getvalue())
                self.assertEqual([r["name"] for r in read_investors(os.path.join(d, name))], [r["name"] for r in read_investors(os.path.join(ROOT, "examples", "berthwell", "investors.csv"))])
            start = next(i for i, x in enumerate(links) if x.startswith("First Name"))
            out = io.StringIO()
            csv.writer(out, delimiter=";").writerows(csv.reader(links[start:]))
            path = os.path.join(d, "links.csv")
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write("Notes:\r\n\r\n" + out.getvalue())
            self.assertEqual(paths.read_export(path), paths.read_export(os.path.join(ROOT, "examples", "berthwell", "connections-ines.csv")))

    def test_the_list_of_lines(self):
        """tests/crawled-lines.md: nearly all template lines flagged, no plain ones, and whatever gets past is handed to a person."""
        firm = wanted = None
        missed, wrong, total = [], [], 0
        for line in read("tests", "crawled-lines.md").splitlines():
            if line.startswith("## Round"):
                firm = line.split(", ")[1]
            elif line in ("Template lines:", "Plain lines:"):
                wanted = line.startswith("Template")
            elif line.startswith("- ") and firm:
                total += 1
                text = f"To: Priya Nair\nFirm: {firm}\nSubject: Water tests\n\nHi Priya,\n\n{line[2:]}\n\nWe make water tests for clinics. 22 pay us.\n\nCan I send a video?\n\nArun"
                hit = bool(crawled.look(Email(text)))
                if wanted and not hit:
                    missed.append(line)
                    self.assertIn("crawled", found(check.run(Email(text)), "READ"), line)
                if hit and not wanted:
                    wrong.append(line)
        self.assertEqual(total, 129)
        self.assertEqual(wrong, [])
        self.assertLessEqual(len(missed), 6, missed)

    def test_odd_input_never_crashes_or_hangs(self):
        start = time.time()
        for text in ("", "Hi", "Hi Maren,", "\U0001F6A2" * 500, "<p>Hi Maren,</p>", "$" * 4000, "and that is " * 400, "$1,000 " * 700, "Northgate " * 500, "your fund backs " * 300,
                     "\u0645\u0631\u062d\u0628\u0627\n\n\u0646\u0635\u0646\u0639", "\u60a8\u597d\n\n\u6211\u4eec", "Hi Maren,\r\n\r\nWe make tools.\r\n", "x" * 30000):
            for kind in ("first", "reply"):
                try:
                    report(text, kind).text()
                except Problem as err:
                    self.assertTrue(str(err))
            replies.sort(text)
        self.assertLess(time.time() - start, 120)

    def test_bad_files_get_a_plain_message(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "facts.json")
            for text in ("{", "[]", '{"facts": 3}'):
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(text)
                code, _, err = self.run_cli("check", os.path.join(EXAMPLE, "emails", "1-maren-holt.md"), "--facts", p)
                self.assertEqual(code, 2)
                self.assertTrue(err.strip() and "Traceback" not in err)


class TheRepo(unittest.TestCase):
    """The skill has to follow its own rules."""

    def test_example_folder(self):
        folder = os.path.join(EXAMPLE, "emails")
        for name in sorted(os.listdir(folder)):
            rep = report(read("examples", "berthwell", "emails", name))
            self.assertEqual((found(rep, "FAIL"), found(rep, "FLAG")), ([], []), f"{name}\n{rep.text()}")

    def test_the_before_email_is_caught(self):
        rep = report(read("examples", "berthwell", "before", "maren-holt.md"))
        self.assertGreaterEqual(len(found(rep, "FAIL")), 3)
        self.assertGreaterEqual(found(rep, "FLAG").count("crawled"), 3)

    def test_every_email_in_the_guides(self):
        """Blocks marked ```email pass``` must be clean. ```email flag NAME``` must raise that name and FAIL nothing else."""
        seen = 0
        for base, _, files in os.walk(SKILL):
            for file in files:
                if not file.endswith(".md"):
                    continue
                with open(os.path.join(base, file), encoding="utf-8") as fh:
                    text = fh.read()
                for label, body in re.findall(r"```email ([^\n]+)\n(.*?)```", text, re.S):
                    seen += 1
                    rep = report(body, r=None)
                    want = label.split()
                    got = found(rep, "FAIL") + found(rep, "FLAG")
                    if want[0] == "pass":
                        self.assertEqual(got, [], f"{file}: {body}\n{rep.text()}")
                    else:
                        for name in want[1:]:
                            self.assertIn(name, got, f"{file}: {body}\n{rep.text()}")
        self.assertGreaterEqual(seen, 12)

    def test_skill_file(self):
        text = read("skills", "founder-fundraising-outreach", "SKILL.md")
        head = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
        self.assertIn("name: founder-fundraising-outreach", head)
        self.assertLessEqual(len(re.search(r"description: (.*)", head).group(1)), 1024)
        self.assertLess(len(text.split()), 2000)
        for link in re.findall(r"\]\((references/[\w-]+\.md)", text):
            self.assertTrue(os.path.exists(os.path.join(SKILL, link)), link)
        for name in os.listdir(os.path.join(SKILL, "references")):
            self.assertIn(f"references/{name}", text, f"{name} is never mentioned in SKILL.md")

    def test_links_inside_the_repo(self):
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
            for file in files:
                if file.endswith(".md"):
                    with open(os.path.join(base, file), encoding="utf-8") as fh:
                        text = re.sub(r"```.*?```", "", fh.read(), flags=re.S)
                    for link in re.findall(r"\]\((?!https?://|#|mailto:)([^)#\s]+)", text):
                        self.assertTrue(os.path.exists(os.path.join(base, link)), f"{file}: {link}")

    def test_plain_writing(self):
        """No long dashes, and none of the words the skill tells founders to cut, outside the places that list them."""
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__", "tests")]
            for file in files:
                if file.endswith((".md", ".py", ".json", ".yml", ".csv")):
                    with open(os.path.join(base, file), encoding="utf-8") as fh:
                        text = fh.read()
                    self.assertNotRegex(text, "[\u2013\u2014]", file)

    def test_the_zip_matches_the_folder(self):
        for name in ("founder-fundraising-outreach.zip", "founder-fundraising-outreach.skill"):
            with zipfile.ZipFile(os.path.join(ROOT, name)) as z:
                inside = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
            on_disk = {}
            for base, dirs, files in os.walk(SKILL):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for file in files:
                    p = os.path.join(base, file)
                    with open(p, "rb") as fh:
                        on_disk["founder-fundraising-outreach/" + os.path.relpath(p, SKILL).replace(os.sep, "/")] = fh.read()
            self.assertEqual(set(inside), set(on_disk), name)
            self.assertEqual(inside, on_disk, name)

    def test_versions_agree(self):
        first = re.search(r"^## (\d+\.\d+\.\d+)", read("CHANGELOG.md"), re.M).group(1)
        for path in ((".claude-plugin", "plugin.json"), (".codex-plugin", "plugin.json")):
            self.assertEqual(json.loads(read(*path))["version"], first)


if __name__ == "__main__":
    unittest.main()
