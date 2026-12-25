# Sending it, and the rules

## So it arrives

- Send from the founder's address on the company's own domain, one person to one person. If the founder uses another tool, the reply should still land in their inbox.
- Set up SPF, DKIM and DMARC on the domain. The email provider's help pages show how.
- A new domain needs a few weeks of ordinary use first. Start with a handful a day.
- Skip "warm-up" networks that trade fake emails. In September 2026 a blocklist launched that lists domains using them.
- No tracking pixels and no tracked links. They hurt delivery and tell you little.
- No attachments or link previews you didn't mean to send. Send one to yourself and look at it on a phone.
- Weekday mornings, their time, is a fine habit. We haven't found anything showing it matters for investors.

Some inboxes now summarise mail with AI. Gmail's version only looks at the Primary tab and skips attachments, so say what the company does in the first lines of the email itself.

## The rules

This is a list of things to ask a lawyer about. It isn't advice, and it was last checked on 25 December 2026. An email that asks someone to invest can be a marketing message, an offer of shares, or both.

**Canada.** The regulator's own examples of a commercial message include offers of an investment opportunity. If you send from Canada, or to someone there, expect to need three things: consent, who you are, and a way out.
- Consent can be implied when the person has published their address for their job, there's no note saying "no unsolicited messages", and your message fits their role. An address on a list someone sold you doesn't give you that.
- Give your name, the company and a mailing address where you can be reached. A PO box is fine, and it doesn't have to be your home.
- Give a way to say stop, keep it working for 60 days, and act on it within 10 business days.
- LinkedIn and Messenger messages can count too. After a referral you get one message, and it has to name the person who referred you.

**United States.** The most common private raise, Rule 506(b), doesn't allow general solicitation. The SEC looks at whether people were picked, whether you know them, and how impersonal the message was. A researched note to one investor and a blast with the round's terms to five hundred people are different things. Rule 506(c) allows it, if every investor is accredited and the company takes reasonable steps to check. Separately, the CAN-SPAM rules cover commercial email to businesses too: a real postal address, a clear way to opt out, and 10 business days to act on it.

**United Kingdom.** Asking someone to invest can be a "financial promotion". There's an exemption for investment professionals, and separate ones with paperwork for wealthy or experienced private people, which is where most angels sit. Marketing emails to a company address don't need consent, and emails to a private person usually do. Say who you are and how to opt out either way.

**European Union.** It depends on the country. Some want consent before a cold business email, and Germany is known for being strict.

If the founder asks "can I send this?", show them the part that applies and tell them to ask a lawyer who does startup raises. One short call covers the whole round.

## A footer that covers the basics

```
--
Berthwell Ltd, PO Box 14, Falmouth TR11 9ZZ
If you'd rather not hear from me again, reply and say so and I'll stop.
```

Put it under the `--` line in the email file. It doesn't count towards the length.

## If someone says stop

Mark them `opted_out` the same day and keep the row, so nobody on the team writes to them next year.
