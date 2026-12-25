# Helping out

The most useful thing you can send is a line that went wrong: what the email said, what the check said, and what you wanted. Change the names and numbers first, then [open an issue](https://github.com/evalyze-ai/founder-fundraising-outreach/issues).

We don't take pull requests on this repo. Tell us the problem in an issue and we'll make the change, test it, and name you in the changelog if you'd like that. The licence is MIT, so you're also free to fork it and take it your own way.

## What gets in

- A new check needs an email where it should speak up and an ordinary one where it should stay quiet. False alarms make people ignore the report.
- A claim about investors or replies needs a link, a date and what it can't show.
- We won't add automatic sending, scraping, AI detection, scores or promised reply rates.
- Never put a real investor's name, address or reply in an issue or a test.

## If you fork it

```bash
python -m unittest discover tests
python tests/make_zip.py
```

The second line rebuilds the two download files after you change the skill. `tests/prompts.md` has founder messages to try by hand.
