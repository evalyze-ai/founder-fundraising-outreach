"""Sorts an investor's reply so the founder answers the right thing. A person confirms every one.

When two readings are possible, the safer one wins: a "no" beats a friendly line after it, and "stop" beats everything.
"""
import re

from .common import straight

I = re.I
KINDS = {
    "stop": ("They want you to stop writing.", "Don't reply with a pitch. Mark them opted_out and never write again."),
    "bounced": ("It didn't arrive.", "Check the address and whether they still work there. Don't guess a new one."),
    "moved": ("They've left the firm.", "Ask who covers your sector now, or find out where they went. It's a new row either way."),
    "auto": ("An automatic reply.", "Nobody has read it yet. Wait until they're back, then follow up once."),
    "no-but": ("A no, with the door open.", "Thank them in two lines and ask if you may send an update later. Don't argue and don't book anything."),
    "no": ("A no.", "Thank them in two lines. One question about why is fine. Stop there."),
    "not-now": ("Not now.", "Ask what they'd want to see and when to come back. Put a date in your calendar."),
    "form": ("They want it through a form or another address.", "Do it their way today, then tell them it's in."),
    "someone-else": ("They're passing you to someone else.", "Write to that person, name who sent you, and thank the first one."),
    "meeting": ("They want to talk.", "Offer two or three times in their time zone. Send the deck if they asked for it."),
    "deck": ("They asked for the deck or more material.", "Send exactly that, today, with one line. Nothing extra."),
    "question": ("They asked something.", "Answer it in the first sentence, in the order they asked. If you don't know, say when you will."),
    "yes": ("Sounds positive, with no clear next step.", "Suggest one: the deck, or two times to talk."),
    "unclear": ("I can't tell.", "Read it yourself. Don't send anything automatic."),
}
_NO_START = re.compile(r"^\W*(?:no|nope|nah)\b(?!\s*(?:problem|worries|rush|need to apologi[sz]e|trouble|doubt|issue|objection|harm|hurry|pressure)\b)", I)
_PASS = re.compile(
    r"\b(?:(?:isn't|is not|not|wasn't) (?:really |quite )?(?:a |the )?(?:right |good |great |strong )?fit\b|(?:we|I)(?:'ll|'re| will| are| am|'m)? (?:have to |need to |going to |gonna )?pass(?:ing)?\b(?! (?:it|this|that|you|your|them) (?:on|along|to))|(?:have|going|need) to pass\b(?! (?:it|this|that|you|your|them) (?:on|along|to))|pass (?:on|for) (?:this|now|the)|not (?:a |the right |quite a |quite the right |really a )?(?:good )?fit\b|"
    r"not (?:something|an area|a space) (?:we|I|for)|(?:isn't|is not|aren't|not) (?:interested|investing|(?:for )?us|for me|in our|within our|what we)|(?:won't|will not|can't|cannot|unable to|not able to|don't|do not) (?:be able to )?(?:invest|move forward|take (?:a|this|the) (?:meeting|call|further)|proceed|participate|(?:think )?(?:this|it) is (?:a|the right) fit)|"
    r"(?:outside|out of|doesn't fit|does not fit|don't fit) (?:of )?(?:our|my|the|with our) ?(?:scope|mandate|thesis|focus|range|area|stage)?|(?:unfortunately|sadly|regrettably)\b|decided not to|going to decline|have to decline|respectfully decline|no longer (?:investing|making new)|not (?:currently |actively )?(?:investing|making new|deploying))", I)
_DOOR = re.compile(r"\b(?:keep (?:me|us) (?:posted|updated|in the loop|on)|(?:happy|glad|love|like|open) to (?:stay|chat|talk|connect|reconnect|see|hear|help|be)|stay in touch|reach (?:back )?out (?:when|once|if|again)|circle back|come back (?:when|once|to)|down the (?:road|line)|(?:next|later) (?:round|stage)|check back|revisit|send (?:me |us )?(?:an )?updates?)\b", I)
RULES = [
    ("bounced", r"\b(?:delivery (?:has |status )?(?:failed|failure)|undeliverable|address (?:not found|couldn't be found|rejected)|mailer-daemon|(?:message|mail) (?:wasn't|was not|could not be) delivered|recipient (?:not found|rejected)|no such user|mailbox (?:full|unavailable))\b"),
    ("stop", r"\b(?:unsubscribe|remove me|take me off|stop (?:emailing|e-?mailing|contacting|messaging|writing|sending)|(?:please )?(?:don't|do not) (?:contact|email|e-?mail|write|message|send) (?:me|us|this|again|any)|do not contact|opt(?:ing)?[- ]?(?:me )?out|not contact me again|reported? (?:this )?as spam|leave me alone)\b|\b(?:please )?stop\b[.!]?\s*$"),
    ("moved", r"\b(?:(?:no longer|not) (?:with|at|work(?:ing)? (?:at|with|for))|left|have moved on from|am leaving|have since left)\b(?=.{0,40}(?:firm|fund|capital|ventures|partners|vc|company|team|[A-Z]))(?!.{0,15}(?:a|you|this|the) (?:message|voicemail|note))"),
    ("auto", r"\b(?:out of (?:the )?office|on (?:parental|maternity|paternity|medical|annual|vacation) leave|auto(?:matic)?[- ]?(?:reply|response)|(?:am|will be) (?:away|on vacation|on holiday|travell?ing) (?:until|from|through|with)|limited access to email|thank you for (?:your (?:email|submission)|contacting)[^.]{0,40}(?:received|team will|be in touch))\b"),
]


def clean(text):
    """Drops the quoted thread, so the founder's own words underneath don't get sorted by mistake."""
    lines = []
    for line in straight(text[:12000]).split("\n"):
        if re.match(r"^\s*(?:On .{5,120} wrote:|-+ ?Original Message ?-+|From: .+|_{10,})\s*$", line, I) or (re.match(r"^\s*On .{5,100}(?:<.*>)?\s*$", line) and re.search(r"\b20\d\d\b|\bat \d", line)):
            break
        if line.lstrip().startswith(">"):
            continue
        lines.append(line)
    return re.sub(r"[ \t]+", " ", "\n".join(lines)).strip()


def sort(text):
    """Returns (kind, why): the kind and the words that decided it."""
    body = clean(text)
    if not body:
        return "unclear", ""
    for kind, rx in RULES:
        flags = re.S if kind == "moved" else re.S | I
        m = re.search(rx, body, flags) if kind != "moved" else re.search(rx, body, re.S)
        if m and not (kind == "stop" and re.search(r"\b(?:don't|do not|won't) stop\b", body, I)):
            return kind, m.group(0)
    no = _NO_START.search(body) or _PASS.search(body)
    if no and not (_NO_START.search(body) and re.search(r"\bstop\b", body, I)):
        door = _DOOR.search(body)
        return ("no-but", door.group(0)) if door else ("no", no.group(0).strip())
    if no:
        return "stop", no.group(0).strip()
    tests = [
        ("form", r"\b(?:fill (?:in|out)|submit|apply|use|through|via|complete)\b.{0,40}\b(?:form|website|portal|application|link)\b|\b(?:send|email|forward) (?:it |this |your deck |the deck )?to (?:deals?|pitch\w*|decks?|hello|info|submissions?|dealflow)@"),
        ("not-now", r"\b(?:not (?:right )?now|not at (?:this|the) (?:time|moment|stage)|(?:too|bit) early|(?:next|later (?:this|in the)|early (?:next|in)) (?:year|quarter|spring|summer|fall|autumn)|when you (?:have|hit|get to|reach|raise|are)|once you (?:have|hit|get to|reach|raise|are)|come back|circle back|check back|between funds|in a few months|keep (?:me|us) (?:posted|updated|in the loop))\b"),
        ("someone-else", r"\b(?:cc'?ing|copying|looping in|adding|best person|right person|talk to|speak (?:to|with)|reach out to|connect(?:ing)? you (?:with|to)|introduc(?:e|ing) you|my (?:partner|colleague)|passed (?:it|this) (?:on|along)|forwarded)\b"),
        ("meeting", r"\b(?:calendly|cal\.com|savvycal|book (?:a|some) time|(?:grab|find|set up|schedule|jump on|hop on|have) (?:a|some)? ?(?:time|call|chat|meeting|slot)|(?:free|available|works?|does|do) (?:on |for |to talk |to chat )?(?:mon|tues|wednes|thurs|fri|satur|sun|tomorrow|next week|this week|\d)|(?:mon|tues|wednes|thurs|fri|satur|sun)\w*\b.{0,12}\b(?:works|is good|could work|at \d)|(?:happy|glad|love|open|keen|like) to (?:chat|talk|meet|connect|speak|hop|jump)|let's (?:talk|chat|meet|speak|do|find|set)|what(?:'s| is) your (?:availability|schedule)|when (?:are you|can you|could you|works)|give me a call|zoom|google meet)\b"),
        ("deck", r"\b(?:(?:send|share|forward|see|have|got)\b.{0,30}\b(?:deck|one[- ]?pager|memo|data ?room|materials?|model|more (?:info|information|details)|numbers)|pitch deck|send (?:it|that|them|everything) (?:over|along|through|across))\b|\bdeck\s*\?"),
        ("question", r"\?"),
        ("yes", r"\b(?:interest(?:ed|ing)|sounds (?:good|great|interesting)|looks (?:good|great|interesting)|(?:tell|send) me more|sure|yes|yep|great|thanks for (?:reaching|sharing|sending))\b"),
    ]
    hits = [(k, m) for k, rx in tests for m in [re.search(rx, body, I | re.S)] if m]
    if not hits:
        return "unclear", ""
    kinds = [k for k, _ in hits]
    if "not-now" in kinds and "meeting" in kinds and not re.search(r"\b(?:not (?:right )?now|not at (?:this|the)|early)\b", body, I):
        kinds.remove("not-now")
        hits = [h for h in hits if h[0] != "not-now"]
    k, m = hits[0]
    return k, re.sub(r"\s+", " ", m.group(0)).strip()
