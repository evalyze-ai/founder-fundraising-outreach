"""Checks one email against the founder's facts, the investor list, and the lines investors say they delete."""
import datetime as dt
import re

from . import crawled, numbers, words
from .common import Problem, firm_key, parse_date, person_key, straight, short

I = re.I
LIMITS = {"first": 150, "forwardable": 150, "dm": 80, "followup": 90, "intro": 90, "recap": 220, "update": 450}
LINK = re.compile(r"https?://[^\s)>\]]+|\bwww\.[^\s)>\]]+|\b[\w-]+\.(?:com|ai|io|co|app|dev|so|to|vc|ly)/[^\s)>\]]*", I)
TRACKED = re.compile(r"docsend|papermark|bit\.ly|tinyurl|utm_|mailtrack|hubspot|hs-sites|sendgrid|list-manage|click\.|track(?:ing)?\.|lnkd\.in|t\.co/|pitch\.com/v", I)
IMPLIED_MEETING = re.compile(
    r"\b(?:great|good|nice|lovely|enjoyed) (?:to (?:meet|see|catch|talk)|meeting|seeing|catching|talking|chatting|speaking)\b|\b(?:when|since) we (?:met|spoke|talked|chatted|last)\b|"
    r"\bwe (?:met|spoke|chatted|talked|crossed paths|bumped into)\b|\bas (?:we )?(?:discussed|agreed|promised|mentioned)\b|\bour (?:chat|call|conversation|meeting|coffee) (?:at|on|in|last|yesterday)\b|"
    r"\b(?:ran|bumped) into you\b|\b(?:enjoyed|loved) your (?:talk|panel|session|keynote|fireside)\b|\bthanks for (?:the|your) (?:time|chat|call)\b", I)
IMPLIED_EVENT = re.compile(
    r"\bnever got (?:the|a) chance to (?:talk|speak|meet|chat|say)\b|\bdidn't get (?:the|a) chance to (?:talk|speak|meet|chat|say)\b|\b(?:missed|didn't catch) (?:you|each other) (?:at|in)\b|"
    r"\b(?:I|we) (?:was|were) (?:also )?(?:at|in the (?:room|audience)|there)\b(?! (?:risk|capacity|first|least|\$))", I)
NOT_THERE = re.compile(r"\bcouldn't (?:make|join|be|get|catch|attend)\b|\bwasn't able to\b|\bdidn't make it\b|\bwas on my list but\b", I)
REFERRAL = re.compile(
    r"\b(?P<who>[A-Z][\w'-]+(?:\s[A-Z][\w'-]+)?)\s+(?:suggested|recommended|introduced|mentioned|told me|said|thought|pointed me)\b|\b(?:referred by|introduced by|on the recommendation of|at the suggestion of|friend of)\s+(?P<who2>[A-Z][\w'-]+(?:\s[A-Z][\w'-]+)?)|"
    r"\b(?P<vague>(?:a|our|one of (?:our|your)) (?:mutual )?(?:friend|contact|connection|portfolio (?:founder|company))s?\b.{0,30}?\b(?:said|suggested|recommended|mentioned|told|thought)|mutual (?:friend|connection|contact)s?)\b")
LEAD = re.compile(r"\b(?:led by|our lead|we have a lead|have a lead investor|lead (?:investor )?(?:is|in place|secured|confirmed)|is leading|are leading|will lead|term sheets?|co-?led)\b", I)
COMMIT = re.compile(r"\b(?:already )?(?:committed|soft[- ]circled|spoken for|wired|signed on|joining the round|in the round)\b|\bcommitments?\b", I)
OVER = re.compile(r"\boversubscribed\b|\bover-subscribed\b|\bfilling (?:up )?fast\b|\b(?:last|few|only) (?:\w+ )?(?:spots?|slots?|allocation) (?:left|remaining|available)\b", I)
DEADLINE = re.compile(r"\b(?:clos(?:e|es|ing)|wrap(?:ping)? up|finaliz\w+|decid\w+) (?:the round |our round |this )?(?:on|by|this|next|at the end of|in the next)\s+\w+|\bround (?:closes|is closing)\b|\bbefore (?:we|the round) closes?\b|\bmoving (?:fast|quickly)\b", I)
CUSTOMER = re.compile(r"\b(?:customers?|clients?|users|companies|teams|firms) (?:like|such as|including) (?P<a>[A-Z][\w&'.-]+(?:\s[A-Z][\w&'.-]+)*)|\b\w+s (?:like|such as|including) (?P<c>[A-Z][\w&'.-]+(?:\s[A-Z][\w&'.-]+)*)(?:,? and [A-Z][\w&'. -]+)? (?:use|pay|run|signed|already|bought|chose)\b|\b(?P<b>[A-Z][\w&'.-]+(?:\s[A-Z][\w&'.-]+)*) (?:pays? us|uses us|is a (?:paying )?customer|signed with us|are (?:paying )?customers)\b")
WHAT_WE_DO = re.compile(r"\b(?:we|I|we're|I'm|we've|our)\b.{0,25}?\b(?:make|build|building|built|sell|run|running|do|help|work|started|founded|created|making|selling|record|turn|test|move|ship|schedule|founder|software|app|platform|tool|device|marketplace)\b|"
                        # or any plain "we print labels", as long as the verb is something a company does
                        r"\bwe\s+(?:also\s+|only\s+|now\s+)?(?!(?:are|were|have|had|has|hope|hoped|think|know|believe|want|would|could|can|can't|may|might|will|won't|should|share|see|saw|read|need|spoke|talked|met|raise|raised|love|like|look|looked|"
                        r"don't|didn't|haven't|aren't|weren't|feel|felt|came|got|get|understand|noticed|admire|all|both|just|really|always|never|and|too|exist|align|plan|understand|heard|appreciate)\b)[a-z]+\s+\w+", I)
ASK = re.compile(r"\?|\b(?:happy to|glad to|can|could|I'll|let me) (?:send|share|show|walk)\b|\bworth (?:a|\d+)\b|\breply\b|\blet me know\b|\bopen to\b", I)
PAYING = re.compile(r"\b(?:customers?|clients?|paying|paid|pay|revenue|subscribers?|buyers?)\b", I)
LABEL = {"pilot": r"\b(?:pilot\w*|trial\w*|testing|tests?|design partners?|unpaid|free|beta)\b", "target": r"\b(?:rais\w+|target\w*|goal|aim\w*|plan\w*|want|by (?:the end|next|\w+ 20\d\d)|to (?:reach|get to|hit)|(?:when|once|if|until) we|round|seed|series|pre-?seed)\b",
         "estimate": r"\b(?:about|around|roughly|estimate\w*|we think|we expect|approximately|nearly|almost)\b|~", "signed": r"\b(?:signed|contract\w*|agreed|start(?:s|ing)?)\b"}
CANADA = ("canada", "ca", "can")
EUROPE = {"austria", "belgium", "bulgaria", "croatia", "cyprus", "czechia", "czech republic", "denmark", "estonia", "finland", "france", "germany", "greece", "hungary", "ireland", "italy", "latvia", "lithuania",
          "luxembourg", "malta", "netherlands", "poland", "portugal", "romania", "slovakia", "slovenia", "spain", "sweden", "eu"}
UK = ("uk", "united kingdom", "england", "scotland", "wales", "northern ireland", "great britain", "gb")


def find_investor(email, rows):
    """The investor's own row, by address first, then by name and firm."""
    if email.to_email:
        for row in rows:
            if row["email"].lower() == email.to_email:
                return row
    if not email.to_name:
        return None
    key = person_key(email.to_name)
    same = [r for r in rows if person_key(r["name"]) == key]
    if email.firm:
        same = [r for r in same if firm_key(r["firm"], True) == firm_key(email.firm, True)] or ([] if len(same) != 1 else same)
    return same[0] if same else None


def _known(name, listed):
    n = name.lower().strip()
    return any(n == x.lower() or n in x.lower().split() or x.lower() in n for x in listed)


def run(email, facts=None, rows=None, report=None, today=None):
    from .common import Report
    r = report or Report()
    today = today or dt.date.today()
    first = email.kind in ("first", "dm", "forwardable")
    if not email.core:
        raise Problem(f"{email.name} has no text I can read.")
    investor = find_investor(email, rows) if rows is not None else None
    _leftovers(email, r)
    _person(email, investor, r)
    _numbers(email, facts, r)
    _claims(email, facts, r)
    _list(email, investor, rows, r, today)
    _format(email, investor, facts, r, first)
    _crawled(email, facts, investor, r, today)
    _wording(email, r)
    _canada(email, facts, investor, r)
    r.keep(email.keep)
    return r


def _leftovers(email, r):
    text = f"{email.subject}\n{email.body}"
    for name, rx, message in words.LEFTOVER:
        m = re.search(rx, text, I | re.M)
        if m:
            r.add("FAIL", "leftover", message, m.group(0), "Fill it in or take it out.")
    r.ok("leftover", "no blanks, chat text or formatting marks")


def _person(email, investor, r):
    if email.kind in ("intro", "forwardable") and not email.to_name:
        return
    name = email.greet_name
    if name is None or not name or re.match(r"^(?:there|all|team|sir|madam|investors?|partners?|sirs?|friends?|everyone|folks)\b", name, I):
        if email.kind == "forwardable":
            return
        r.add("FAIL", "name", "It doesn't greet a person by name.", email.greeting or email.core[:40], "Find out who covers your sector there. If nobody does, it's the wrong firm.")
        return
    if crawled.EMOJI.search(name) or re.search(r"\b(?:Inc|LLC|Ltd)\b", name) or (name.isupper() and len(name) > 3) or re.search(r"\d", name):
        r.add("FAIL", "name", "The name looks pasted from a profile.", email.greeting, "Type it the way they sign their emails.")
        return
    known = email.head.get("goes-by") or email.to_name or (investor or {}).get("name", "")
    if not known:
        r.skip("name", "no To line, so I can't tell whether the name is right.")
        return
    title = lambda t: re.sub(r"^(?:dr|prof|professor|mr|mrs|ms|mx|sir|dame)\.?\s+", "", straight(t).lower())
    a, b = (title(name).split() or [""])[0].strip(".,"), (title(known).split() or [""])[0].strip(".,")
    if len(name.split()) > 1 and name.lower() == known.lower():
        r.add("FLAG", "name", "Greets them by first and last name.", email.greeting, "People use the first name. A full name looks like a merge field.")
    elif not (a == b or (min(len(a), len(b)) >= 3 and (a.startswith(b) or b.startswith(a)))):
        r.add("FAIL", "name", f"It greets {name}, and it's going to {known}.", email.greeting, "Fix the name. If they use another one, add a line \"Goes-by: Bob\" at the top.")
    r.ok("name", f"greets {name}")


def _numbers(email, facts, r):
    if email.kind == "intro" and not facts:
        return
    if facts is None:
        r.skip("numbers", "no facts file, so I can't tell whether the numbers are right. Pass --facts facts.json.")
        return
    skip = [email.firm, email.to_name, facts.company] + facts.names + facts.customers + facts.events
    subject = [email.subject] if email.subject else []
    good = 0
    for s in subject + email.sentences:
        about = lambda part: crawled._about(part, email.firm)
        for n in numbers.find(s, skip):
            keys = numbers.match(n, facts.facts, s[n.start + len(n.raw):], s)
            if not keys:
                if numbers.theirs(s, n.start, about):
                    continue
                near = numbers.closest(n, facts.facts)
                r.add("FAIL", "numbers", f"{n.raw} isn't in {facts.path.split('/')[-1]}.", s,
                      "Add it with its source, or use what's there." + (f" Closest: {'; '.join(near)}." if near else ""))
                continue
            odd = numbers.looks_like_another(n, keys, facts.facts, s)
            if odd:
                r.add("FLAG", "numbers", f"{n.raw} only matches \"{odd[0].get('what')}: {odd[0].get('show')}\", and this sounds like \"{odd[1].get('what')}: {odd[1].get('show')}\".", s, "Check you've used the right number.")
            good += 1
            _status(n, [facts.facts[k] for k in keys], s, r)
        for raw, value in numbers.spelled(s):
            if numbers.theirs(s, s.find(raw), about) or any(abs(v - value) < 1e-9 for f in facts.facts.values() for _, v in numbers.fact_numbers(f)):
                continue
            r.add("FLAG", "numbers", f"\"{raw}\" isn't in {facts.path.split('/')[-1]}.", s, "Check it, then add it to the file so the deck and the emails agree.")
        for raw, value in numbers.folds(s):
            if not numbers.theirs(s, s.find(raw), about) and not any(kind == "times" and v == value for f in facts.facts.values() for kind, v in numbers.fact_numbers(f)):
                r.add("FLAG", "numbers", f"\"{raw}\" isn't in {facts.path.split('/')[-1]}.", s, "Check it, then add it to the file so the deck and the emails agree.")
    r.ok("numbers", f"{good} numbers match the facts file" if good > 1 else "the one number matches the facts file" if good else "no numbers that need a source")
    r.ok("status", "pilots, targets and estimates are called what they are")
    if facts.as_of and (dt.date.today() - facts.as_of).days > 60:
        r.add("FLAG", "fresh", f"The facts file was last checked on {facts.as_of.isoformat()}.", "", "Go through it again before the next batch.")


def _status(n, facts, s, r):
    states = {str(f.get("status") or "actual") for f in facts}
    if "actual" in states or "third_party" in states:
        return
    state = sorted(states)[0]
    what = facts[0].get("what", "")
    if state == "pilot" and PAYING.search(s) and not re.search(LABEL["pilot"], s, I):
        r.add("FAIL", "status", f"{n.raw} is a pilot in your facts file, and this reads as paying customers.", s, "Call them pilots. An investor who checks will find out.")
    elif state == "target" and n.kind == "money" and (re.search(r"\b(?:raised|closed|secured|completed)(?:\s+(?:a|an|our|the|over|about|around|nearly|almost|first))*\s*$", n.before, I)
                                                       or re.match(r"\s*(?:\w+\s+)?(?:is\s+|has been\s+|already\s+)*(?:raised|closed|secured|in the bank)\b", s[n.start + len(n.raw):], I)):
        r.add("FAIL", "status", f"{n.raw} is what you're aiming for in your facts file, and this says you already have it.", s, "Say you're raising it. Money that isn't signed isn't raised.")
    elif not re.search(LABEL.get(state, "."), s, I):
        r.add("FLAG", "status", f"{n.raw} ({what}) is marked \"{state}\" in your facts file, and nothing here says so.", s, "Add the word that makes it true.")


def _claims(email, facts, r):
    f = facts
    need = lambda what, key: f"Only say it if it happened. If it did, add it to \"{key}\" in facts.json." if f else f"Only say it if it happened. With a facts file I can check it ({what})."
    status = "FAIL" if f else "FLAG"
    own = email.kind in ("reply", "recap")
    for s in ([email.subject] if email.subject else []) + email.sentences:
        met = email.to_name and f and _known(email.to_name, f.met)
        m = IMPLIED_MEETING.search(s)
        if m and not own and not met and not email.kind == "update":
            r.add(status, "claims", "Says or implies you've met or talked.", s, need("met", "met"))
        m = IMPLIED_EVENT.search(s)
        if m and not own and not NOT_THERE.search(s) and not met and not (f and any(e.lower() in s.lower() for e in f.events)):
            r.add(status, "claims", "Says or implies you were at an event with them.", s, "If you weren't there, say so (\"I couldn't make it to X\"). " + need("events", "events"))
        m = REFERRAL.search(s)
        if m and not own:
            who = m.group("who") or m.group("who2")
            if m.group("vague"):
                r.add("FAIL", "claims", "Mentions a mutual contact without a name.", s, "Name them, with their permission, or cut it.")
            elif who and who.split()[0] not in ("We", "They", "You", "He", "She", "It", "That", "This", "People", "Everyone", "Investors", "Nobody", "Who", "Customers", "Farmers", "One", "Nobody", "Someone") \
                    and not re.match(r"(?:you|i|we|they|he|she|it|that|there|who)'", who, I) \
                    and firm_key(who, True) != firm_key(email.firm, True) and not (f and (_known(who, f.referrals) or _known(who, [f.company]))):
                r.add(status, "claims", f"Says {who} sent you.", s, need("referrals", "referrals"))
        m = LEAD.search(s)
        ours = m and re.search(r"\b(?:[Ww]e|[Oo]ur|[Rr]ound|raising|us|Lead (?:committed|investor|in))\b", next((p for p in re.split(r",\s+(?:and|but|so|which|while)\b|;", s) if m.group(0) in p), s))
        if ours and not re.search(r"\byou(?:'d| would)?\b.{0,20}\blead\b|\blooking for a lead\b|\bdon't have a lead\b|\bno lead\b", s, I) and not own:
            if not (f and f.lead):
                r.add(status, "claims", "Says the round has a lead or a term sheet.", s, need("lead", "lead"))
        if COMMIT.search(s) and re.search(r"[$\u00a3\u20ac]\s?\d|\bround\b|\binvestors?\b|\bangels?\b", s) and not re.search(r"\b(?:nothing|no one|none|not)\b", s, I) and not (f and f.commitments) and not own:
            r.add(status, "claims", "Says money is committed.", s, need("commitments", "commitments"))
        if OVER.search(s) and not (f and f.oversubscribed):
            r.add("FAIL", "claims", "Says the round is oversubscribed or nearly full.", s, "Investors talk to each other. Cut it unless it's true today and written down.")
        if DEADLINE.search(s) and re.search(r"\b(?:round|clos\w+|rais\w+|moving)\b", s, I) and not re.search(r"\bcustomers?\b", s, I) and not (f and f.deadline):
            r.add(status, "claims", "Puts a deadline on them.", s, need("deadline", "deadline"))
        m = CUSTOMER.search(s)
        if m:
            who = m.group("a") or m.group("b") or m.group("c")
            if not (f and _known(who, f.customers + f.names)):
                r.add("FLAG", "claims", f"Names {who} as a customer.", s, "Check they pay and that you may name them, then add them to \"customers_we_can_name\".")
    r.ok("claims", "nothing here claims a meeting, referral, lead or deadline you haven't confirmed")


def _list(email, investor, rows, r, today):
    if email.kind in ("intro", "forwardable"):
        return
    if rows is None:
        r.skip("investor", "no investor list, so I can't check who this is going to. Pass --investors investors.csv.")
        return
    if investor is None:
        r.add("FAIL", "investor", f"{email.to_name or 'This person'} isn't in the investor list.", "", "Add a row with where you confirmed their role. No source, no email.")
        return
    who = f"{investor['name']} at {investor['firm']}"
    if investor["status"].lower().replace(" ", "_") in ("passed", "opted_out", "no", "unsubscribed", "do_not_contact") and email.kind != "reply":
        r.add("FAIL", "investor", f"{who} already said no or asked you to stop ({investor['status']}).", "", "Don't send this. After a pass, only write again with real news, and only if they left the door open.")
    if email.kind in ("first", "dm"):
        if not re.search(r"https?://|\w\.\w{2,}", investor["source"]):
            r.add("FAIL", "investor", f"There's no source link for {who}.", "", "Add the page where you confirmed their role and that they invest at your stage.")
        if investor["takes"].lower() in ("form", "application", "website form"):
            r.add("FAIL", "investor", f"{investor['firm']} takes pitches through a form.", "", "Fill in the form. An email here shows you didn't read their page.")
        elif investor["takes"].lower() in ("intro", "intros only", "referral"):
            r.add("FLAG", "investor", f"{investor['firm']} says it only takes intros.", "", "Run `paths` first. Go cold only if nothing turns up.")
        for other in rows:
            if other is not investor and firm_key(other["firm"]) == firm_key(investor["firm"]) and other["status"].lower() in ("sent", "followed_up", "replied", "meeting", "open"):
                r.add("FAIL", "investor", f"You already have {other['name']} at {investor['firm']} open ({other['status']}).", "", "One person per firm at a time. They share an inbox more often than you'd think.")
                break
        day = parse_date(investor["role_checked"])
        if day is None:
            r.add("FLAG", "investor", f"No date for when you last checked {investor['name']}'s role.", "", "People move. Check it now and write down the date.")
        elif (today - day).days > 90:
            r.add("FLAG", "investor", f"{investor['name']}'s role was last checked {(today - day).days} days ago.", "", "Check they're still there and still investing.")
    if investor["conflict"]:
        r.add("FLAG", "investor", f"Possible conflict: {investor['conflict']}.", "", "If they backed a direct competitor, they'll usually pass, and your email may travel.")
    if investor["limits"] and email.kind in ("first", "dm") and not crawled.MISMATCH.search(email.core):
        r.add("FLAG", "investor", f"Their stated limit: {investor['limits']}.", "", "If you're inside it, fine. If you're outside it, skip them or say so in the email.")
    r.ok("investor", f"{who}: source, role date and status look fine")


def _format(email, investor, facts, r, first):
    subject = email.subject
    if email.kind in ("first", "forwardable"):
        if not subject:
            r.add("FAIL", "subject", "There's no subject line.", "", "Say what the company is and one real thing about it.")
        elif re.match(r"^\s*(?:re|fwd?|fw)\s*:", subject, I):
            r.add("FAIL", "subject", "Pretends to be a reply.", subject, "Take the \"Re:\" off.")
        else:
            if len(subject) > 60:
                r.add("FLAG", "subject", f"The subject is {len(subject)} characters.", subject, "Phones cut it at around 40 to 60. Put what you do first.")
            if re.search(r"\b(?:rais(?:e|ing)|seed|pre-?seed|series [a-c]|investment|opportunity|funding|round)\b", subject, I):
                r.add("FLAG", "subject", "The subject talks about the raise.", subject, "Say what the company does. The raise goes in the email.")
            if re.search(r"\b(?:quick question|intro(?:duction)?|hello|checking in|touching base|synergy)\b", subject, I) or crawled.EMOJI.search(subject) or "!" in subject or (subject.isupper() and len(subject) > 6):
                r.add("FLAG", "subject", "Reads like a mass email.", subject, "Plain words, no emoji, no exclamation mark.")
        r.ok("subject", f"{len(subject)} characters")
    limit = LIMITS.get(email.kind)
    if limit and email.words > limit:
        r.add("FLAG", "length", f"{email.words} words. This kind of message is usually under {limit}.", "", "Cut the second-best thing in it.")
    elif email.kind == "first" and email.words < 40:
        r.add("FLAG", "length", f"{email.words} words.", "", "Check a stranger could tell what you do and why you're writing to them.")
    r.ok("length", f"{email.words} words")
    questions = len(re.findall(r"\?(?=\s|$|[\"')])", email.core))
    if email.kind in ("first", "dm", "followup"):
        if questions > 1:
            r.add("FLAG", "ask", f"{questions} questions.", "", "Ask one thing. The others can wait for the reply.")
        elif not ASK.search(email.core):
            r.add("FLAG", "ask", "It never asks for anything.", "", "End with one small ask they can answer from a phone.")
        r.ok("ask", "one ask")
    links = LINK.findall(email.core)
    attach = email.head.get("attach", "")
    if email.kind in ("first", "dm", "forwardable", "followup"):
        if len(links) > 1:
            r.add("FLAG", "links", f"{len(links)} links.", "", "Keep one at most. The email has to make sense without it.")
        for link in links:
            if TRACKED.search(link):
                r.add("FLAG", "links", "A tracked or gated link.", link, "Use an open link. Nobody should need to hand over an address to read your deck.")
                break
    if re.search(r"\b(?:attached|attaching|attachment|enclosed)\b", email.core, I) and not attach and not re.search(r"\bcan attach\b|\bhappy to attach\b", email.core, I):
        r.add("FAIL", "attachment", "Says something is attached, and nothing is listed.", "", "Add \"Attach: deck.pdf\" at the top of the file so you don't forget it, or change the line.")
    if investor and email.kind == "first":
        wants = investor["deck"].lower()
        has = bool(attach or links)
        if re.search(r"\b(?:no|don't|never|not)\b", wants) and has:
            r.add("FAIL", "attachment", f"They ask founders not to send a deck first ({investor['deck']}).", "", "Offer it instead.")
        elif re.search(r"\b(?:yes|wants?|attach|send|link)\b", wants) and not re.search(r"\b(?:no|don't|never|not)\b", wants) and not has:
            r.add("FLAG", "attachment", f"They ask for the deck up front ({investor['deck']}).", "", "Send it the way they ask for it.")
    if email.kind in ("first", "dm"):
        opening = " ".join(email.core.split()[:65])
        name = facts.company.lower() if facts and facts.company else None
        if not (name and name in opening.lower()) and not WHAT_WE_DO.search(opening):
            r.add("FLAG", "what-you-do", "The first 60 words don't say what the company does.", opening[:90], "One plain sentence: who uses it and what it does for them.")
        r.ok("what-you-do", "says what the company does early")


def _crawled(email, facts, investor, r, today):
    lines = {}
    for name, message, sentence, fix in crawled.look(email, facts, investor, today):
        if name in ("too-exact", "number-string"):
            r.add("FLAG", name, message, sentence, fix)
        else:
            lines.setdefault(sentence, []).append((name, message, fix))
    for sentence, hits in lines.items():
        order = ["congrats", "stale", "deal", "fit-claim", "gushes", "source-told", "scraped-bits", "quote-back", "career", "their-fund", "mirror", "stacked", "told-them"]
        hits.sort(key=lambda h: order.index(h[0]))
        first = hits[0]
        also = [h for h in hits[1:] if h[0] == "mirror"]
        r.add("FLAG", "crawled", first[1] + (" Then turns it neatly into the pitch." if also else ""), sentence, first[2])
    rest = [s for s in crawled.about_them(email, investor) if s not in lines]
    if rest:
        what = "This line is about them, and no check can judge it." if len(rest) == 1 else f"{len(rest)} lines are about them, and no check can judge those."
        r.add("READ", "crawled", what, " / ".join(short(x, 90) for x in rest[:3]), "Would you say it to their face, and does it say why you're writing? If not, cut it.")
    if not rest:
        r.ok("crawled", "nothing in it tells them about themselves")


def _wording(email, r):
    for name, rx, message, fix in words.ALONE:
        for source in (email.core, email.greeting, email.subject):
            m = re.search(rx, source, I)
            if m and not (name == "stock-opener" and email.kind == "reply"):
                r.add("FLAG", name, message, source[max(0, m.start() - 10):m.end() + 40], fix)
                break
    if email.kind == "followup":
        m = words.NAG.search(email.core)
        if m:
            r.add("FLAG", "nag", "A line every follow-up uses.", m.group(0), "Say what the company does in one line and ask again, or give the one thing that changed.")
        r.ok("nag", "no \"just checking in\"")
    found = words.tells(email)
    if len(found) >= 2:
        r.add("FLAG", "tells", f"{len(found)} habits AI drafts share: " + "; ".join(v[0] for v in found.values()) + ".", next(iter(found.values()))[1], "One is normal. Together they read as generated. Say it the way you'd say it out loud.")
    elif found:
        r.ok("tells", f"one common habit ({next(iter(found.values()))[0]}), which is normal on its own")
    r.ok("tells", "nothing that reads as a generated draft")


def _canada(email, facts, investor, r):
    if email.kind in ("reply", "recap", "intro", "forwardable", "update"):
        return
    sender = str((facts.sender.get("country") if facts else "") or "").lower().strip()
    them = str(email.head.get("country") or (investor or {}).get("country") or "").lower().strip()
    if sender not in CANADA and them not in CANADA:
        return
    text = f"{email.after}\n{email.footer}"
    address = re.search(r"\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b|\bP\.?\s?O\.?\s?Box\b|\b\d+\s+[A-Z][\w'.-]+(?:\s[A-Z][\w'.-]+)*\s+(?:St|Street|Ave|Avenue|Road|Rd|Blvd|Drive|Dr|Lane|Way|Court|Crescent)\b", text)
    out = re.search(r"\b(?:unsubscribe|opt out|rather not hear|don't want (?:more|to hear)|stop writing|won't write again|take you off)\b", email.body, I)
    missing = [x for x, ok in (("a mailing address", address), ("a way to say stop", out)) if not ok]
    if missing:
        r.add("FLAG", "canada", f"Canada's anti-spam law may apply, and there's no {' and no '.join(m.replace('a ', '', 1) for m in missing)}.", "", "See references/sending-and-law.md, then ask a lawyer about your case.")
    r.ok("canada", "has a mailing address and a way to say stop")
