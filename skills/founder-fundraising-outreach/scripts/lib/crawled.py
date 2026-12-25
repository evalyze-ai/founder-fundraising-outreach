"""Lines that are true, specific, and still sound like a tool wrote them.

The usual shape: a fact the investor already knows about themselves, then a neat turn into the pitch. A person who
remembered something would say it looser and give a reason. Every finding here is a FLAG. The founder decides.
"""
import datetime as dt
import re

from .common import firm_key, parse_date
from . import numbers

I = re.I
RESEARCHED = ("fit-claim", "mirror", "their-fund", "quote-back", "career", "told-them")
_REGION = (r"(?:US|USA|U\.S\.|UK|U\.K\.|EU|Europe|European|Canada|Canadian|America|American|Asia|Africa|Israel|India|Nordics?|Germany|France|"
           r"Midwest|Northeast|Southeast|Southwest|Bay Area|Silicon Valley|New York|London|Berlin|Toronto|Boston|anywhere|borders?|global(?:ly)?)")
_STAGE = r"(?:pre-?seed|seed|series [a-c]|early[- ]stage|first cheques?|first checks?|first institutional)"
_INVESTS = r"(?:back(?:s|ed)?|invest(?:s|ed)? in|invest(?:s|ed)?|write(?:s)?|wrote|lead(?:s)?|led|look(?:s)? for|focus(?:es)? on|like(?:s)?|lean(?:s)?|want(?:s)?|fund(?:s|ed)?|deploy(?:s|ed)?|target(?:s)?)"

SAME = re.compile("|".join([
    r"\b(?:and|but|so|because|since|,)\s+(?:that's|that is|this is|it's|that describes|those are)\s+(?:\w+\s+)?(?:our|ours|us|what|where|how|why|who|the|one|exactly|precisely|a)\b",
    r"\bwhich is\s+(?:\w+\s+)?(?:where|what|how|who|our|us|the same|the (?:job|part|gap|problem|round|stage|lane|space)|close)\b",
    r"\b(?:is|are|'s)\s+(?:exactly\s+|precisely\s+|just\s+)?(?:what|where|how|who)\s+(?:we|I|\w+)\b(?!\s+(?:do|did) you)",
    r"\bis\s+(?:the\s+)?(?:very\s+|exact\s+|same\s+)?(?:gap|problem|job|part|lane|question|thing)\s+(?:that\s+)?(?:we|I)\b",
    r"\bis\s+close\s+to\s+(?:what|how|where)\b",
    r"\b(?:match(?:es|ed)?|mirror(?:s|ed)?|echo(?:es|ed)?|maps?\s+(?:on)?to|line[sd]?\s+up\s+with|align(?:s|ed)?\s+(?:\w+\s+)?with|resonates?\s+(?:\w+\s+)?with|fits?\s+(?:squarely|perfectly|right|neatly)|speaks?\s+to)\b.{0,40}\b(?:we|us|our|what|how)\b",
    r"\bso\s+you(?:'ve|\s+have)?\s+(?:already\s+|probably\s+)?(?:seen?|know|felt|feel|lived|understand|get|watched|sat)\b",
    r"\b(?:we|I)(?:'re|\s+are|'m|\s+am|'ve\s+been|)\s+(?:\w+ing|do|did|work|see|build|built|answer|live|sit)\s+(?:\w+\s+){0,3}?(?:the\s+same|exactly\s+that|just\s+that|that\s+(?:for|from|every|at)|the\s+other\s+(?:end|side|half)|one\s+slice)\b",
    r"\b(?:the|from\s+the)\s+(?:founder|other|same)\s+side\b",
    r"\b(?:we|I)\s+\w+\s+(?:a|on\s+a|in\s+a)\s+similar\b",
    r"\bdescribes\s+(?:us|me)\b|\b(?:next|close)\s+to\s+what\s+we\b|\bexact\s+(?:pain|problem|gap|issue|thing)\s+(?:that\s+)?we\b|\b(?:made|makes) me think of\s+(?:what|us|our|how)\b|\bthat's\s+us\b|\bthe\s+same\s+(?:bet|problem|job|approach|idea|view|belief|thesis|logic)\b",
]), I)
TURN = re.compile(r"(?:,\s*|\s)(?:and|but|while|so)\s+(?:we|we're|we've|I'm|ours|our\s+\w+|that|a|an|every|most)\b", I)
WE_THAT = re.compile(r"^(?:we(?:'re|'ve| are)?|that's|this is|I'm|our|[A-Z]\w+)\b.{0,40}\b(?:the same (?:thing|problem|job|way|gap)|exactly that|that problem|that gap|the other side of the table|from the founder side)\b")
SAID = re.compile(r"\byou(?:'ve| have)?\s+(?:recently\s+|once\s+|often\s+)?(?:said|say|written|wrote|write|described|describe|called|argued|argue|told|mentioned|spoken|spoke|tweeted|posted|noted|talked about how|talk about how)\b(?!\s+(?:back|to|no|yes|hi|hello|me|us|my|you'd|you would|you wanted|you'd like))", I)
PIECE = re.compile(r"\byour\s+(?:\w+\s+){0,3}?(?:post|piece|article|essay|podcast|episode|newsletter|tweet|comment|thread|interview|talk|panel|keynote|roundtable|fireside|session|guide|report|memo|bio|profile)\b", I)
QUOTE = re.compile(r"\"[^\"]*?(?:\w+\W+){2,}\w+[^\"]*\"")
CAREER = re.compile(r"\b(?:you|[A-Z][a-z]+)\s+(?:were\s+(?:early\s+at|at|with|the\s+\w+\s+at|part\s+of)|joined|ran|co-?founded|founded|started|sold|built|led|spent|worked|came\s+from|moved\s+from|studied|trained|went\s+to|sit\s+on|sat\s+on|grew)\b(?P<rest>.*)")
JOB = re.compile(r"^(?:as\s+(?:a|an|the)\s+(?:\w+\s+){0,2}?(?:partner|investor|principal|gp|general partner|associate|angel|vc|founder|operator)\b|(?:I see (?:that )?)?you(?:'re|\s+are)\s+(?:a|an|the)\s+(?!first|only|last)(?:\w+\s+){0,3}?(?:partner|investor|principal|gp|associate|angel|vc)\b)", I)
MISMATCH = re.compile(r"\b(?:outside (?:it|that|your|the scope)|(?:we|we're|I'm|this|us|team)\b.{0,25}\boutside|a stretch|early for you|too early|late for you|not your usual|may not fit|might not fit|not a (?:perfect |clean )?fit|isn't your|aren't your|don't usually|do not usually|not in your|further than)\b", I)
SOURCE = re.compile(r"\baccording to (?:your|the|crunchbase|pitchbook|linkedin)\b|\byour (?:web)?(?:site|page|profile|bio|linkedin|crunchbase)\s+(?:says|say|mentions|lists|states|shows|notes|describes)\b|"
                    r"\bi (?:came across|stumbled (?:on|upon|across)|was (?:browsing|looking at|reading through)) your\b|\bthe (?:note|announcement|release|post) (?:on|about) your\b|\b(?:pitchbook|crunchbase|openvc|signal) (?:says|shows|lists)\b|\bper your\b|\bi came across\b.{0,40}\b(?:while|when|during)\s+(?:research|look|search|brows)\w+", I)
# A person who noticed something says "I saw you back robotics". A tool says "You back robotics", as if they didn't know.
_FACT_VERB = (r"(?:run|ran|back|backed|lead|led|came|ask|asked every|joined|built|build|co-?founded|founded|started|invest|invested|write|wrote|say|said|sit|sat|judge|judged|"
              r"speak|spoke|spent|heard|pitched|were|are|help|look for|looked|use|mentor|mentored|teach|taught|cover|moved|hosted?|organi[sz]ed?|manage|managed|work|worked|focus|like|want|see|own|have|had|hold)")
NOTICED = re.compile(r"^(?:And |So )?(?:I|I've)?\s*(?:just |also |only )?(?:saw|see|noticed|heard|read|know|remember|found|gather|understand|hear)\b", I)
FIRST_PERSON = re.compile(r"\b(?:I|I'm|I've|I'd|my|me)\b")
REASON = re.compile(r"\b(?:why|reason) (?:I'm|we're|I|we)\b|\bwhy (?:this|you) (?:might|may|could)\b|\bthought of you\b|\bthought (?:this|you)\b|\bwanted you to\b", I)
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")
SUFFIX = re.compile(r"\b(?:Inc|LLC|L\.L\.C|Ltd|GmbH|L\.P|LLP|PLC|S\.A)\b\.?")
_CAP = r"(?:[A-Z][\w&'.-]*|\d{3,4}[A-Za-z]*)"


# The lines every template uses: work out the match from their profile, then announce it.
_YOURS = r"(?:background|experience|expertise|focus|interest|investments?|thesis|portfolio|track record|work|history|passion|knowledge|time at|role|approach|emphasis|appetite|commitment|mission|reputation|love|belief)"
_THEIR = r"(?:your|[A-Z][\w&]*(?:\s+[A-Z&][\w&]*){0,2}'s)"
GIVEN = re.compile(rf"^(?:And |So )?(?:[Ww]ith|[Gg]iven|[Bb]ased on|[Cc]onsidering|[Bb]ecause of|[Kk]nowing|[Ss]eeing|[Ff]ollowing|[Hh]aving (?:seen|read|followed|watched))\s+{_THEIR}\s+(?:\w+\s+){{0,3}}?{_YOURS}\b|"
                   r"^As (?:someone|an?|the)\b[^.]{5,90},\s*you(?:'ve|'re|'d|'ll)?\b")
FIT = re.compile("|".join([
    r"\b(?:natural|great|perfect|strong|good|ideal|obvious|clear|excellent|exact|right)\s+(?:fit|match|addition|partner|investor)\b",
    r"\balign(?:s|ed|ment)?\s+(?:\w+\s+)?with\s+(?:your|what)\b|\bright up your alley\b|\bmissing piece\b|\bexactly the (?:kind|type|sort) of\b",
    r"\bfits?\s+(?:\w+ly\s+)?(?:into|in|with|right into)?\s*your\s+(?:\w+\s+)?(?:portfolio|thesis|mandate|focus)\b",
    r"\bshares?\s+your\s+(?:\w+\s+)?(?:vision|passion|belief|mission|view|conviction|commitment)\b|\b(?:clear|consistent|strong)\s+(?:pattern|conviction|thread|interest)\b|\bhuge asset\b|\bshare\s+(?:deeply|completely|fully|strongly)\b",
    r"\b(?:shows?|reflects?|demonstrates?|proves?|signals?|highlights?|underscores?)\s+(?:\w+\s+){0,2}?your\s+(?:\w+\s+)?(?:commitment|conviction|belief|passion|focus|interest|willingness|dedication|understanding|ability|appetite)\b",
    r"\btells? me (?:that )?you\b(?!\s+(?:might|may)\b)|\bI know (?:that )?you (?:look for|value|care about|believe in|prefer|love|prioriti[sz]e)\b",
    r"\b(?:gives?|gave|makes?|puts?)\s+you\s+(?:\w+\s+){0,3}?(?:perspective|insight|understanding|position|edge|view)\b|\buniquely\s+(?:positioned|placed|qualified|suited)\b",
    r"\bmore than (?:just )?(?:capital|money|a cheque|a check)\b|\b(?:expertise|experience|insights?|guidance|network|perspective)\b.{0,40}\b(?:invaluable|valuable|instrumental)\b",
]), I)
UNSURE = re.compile(r"\b(?:not|isn't|don't|doesn't|if|whether|unsure|could be|wrong)\b|\b(?:may|might) not\b|\?", I)
GUSH = re.compile("|".join([
    r"\bresonat\w+\b|\bstruck a chord\b|\b(?:insightful|thought-provoking|spot[- ]on)\b|\bspeaks? for itself\b|\brequired reading\b|\b(?:felt|feel) compelled\b|\bappreciate how\b|\bexcited to (?:learn|see|discover)\b|\bcouldn't agree more\b",
    r"\badmired?\s+(?:your|how you|what you|the way you)\b|\b(?:deeply|really|truly|genuinely)\s+(?:impressed|inspired|admire|appreciate)\b",
    r"\b(?:was|am|I'm|been)\s+(?:\w+ly\s+)?(?:impressed|inspired|struck|blown away|fascinated)\s+by\s+your\b|\b(?:your|you)\b.{0,60}\bis\s+(?:\w+ly\s+)?(?:inspiring|impressive|remarkable|incredible)\b",
    r"\byou(?:'re|\s+are)\s+(?:\w+ly\s+)?passionate\b|\byour\s+(?:\w+\s+){0,2}?passion\b|\bhuge fan\b",
    r"\bfollowing\s+(?:your\s+(?:work|journey|progress|career|growth|writing)|you\s+and\b|(?-i:[A-Z])[\w&' ]{1,30}'s\s+(?:work|journey|progress|growth)\b)",
]), I)
CHANGED = re.compile(r"\b(?:we|I)\s+(?:\w+\s+)?(?:changed|rewrote|stopped|started|tried|redid|cut|dropped|switched|moved|deleted|added|asked)\b", I)
DEAL = re.compile(r"\byou\s+(?:have\s+)?recently\s+(?:joined|celebrated|led|closed|raised|launched|announced|backed|moved)\b|\byour\s+(?:recent|latest|new|20\d\d)\s+(?:\w+\s+)?investments?\b|\b(?:saw|noticed|noted|loved|seen)\s+(?:that\s+)?(?:your\s+(?:\w+\s+)?investments?\s+in\s+(?-i:[A-Z])|.{0,30}\brecently\s+(?:led|backed|invested)\b)", I)


def _names(firm):
    """First words a firm goes by: 'Tarn & Oak Ventures (TOV)' gives 'tarn' and 'tov'."""
    out = []
    for part in re.split(r"[;()/]", firm):
        key = firm_key(part, loose=True).split()
        if key and len(key[0]) > 1:
            out.append(re.escape(key[0]))
    return "|".join(out) or "(?!)"


def _about(sentence, firm):
    return re.search(rf"\b(?:you|your|yours|you've|you're)\b|(?<!\w)(?:{_names(firm)})(?!\w)", sentence, I) is not None


def _invests(s, firm):
    """'You back', 'your fund writes', 'Northgate leads': the investor or their firm doing the investing."""
    names = _names(firm)
    if re.match(rf"(?:{names})(?!\w)", s, I):  # "Northgate has a team here and backs ..."
        far = re.search(rf"\band\s+{_INVESTS}\s+(.+)", s, I)
        if far:
            return far
    return re.search(rf"(?:\byou(?:'ve|'re)?|\byour\s+(?:\w+\s+)?(?:fund|firm|team|portfolio|mandate|thesis)|\bthe\s+(?:fund|firm)|(?<!\w)(?:{names})(?:\s+[\w&'.]+){{0,3}}?)\s+"
                     rf"(?:\w+ly\s+|also\s+|now\s+|often\s+|have\s+|has\s+|to\s+)?{_INVESTS}\s+(.+)", s, I)


def _attributes(s, firm):
    """How many database-style facts about their fund this sentence holds."""
    m = _invests(s, firm)
    if not m and not re.search(r"\byour\s+(?:\w+\s+){0,2}?(?:fund|portfolio|mandate|thesis|cheque|check|ticket)\b", s, I):
        return 0
    n = 0
    if re.search(r"[$\u00a3\u20ac]\s?\d", s):
        n += 2
    if re.search(r"\b(?:Fund|fund)\s+(?:I{1,3}|IV|V|VI|VII|\d)\b|\b\d+(?:st|nd|rd|th)\s+fund\b", s):
        n += 2
    if re.search(r"\b(?:over|more than|about|around)?\s*\d{2,}\+?\s+(?:\w+\s+){0,2}?(?:companies|startups|investments|deals|founders|portfolio)\b", s, I):
        n += 1
    if len(re.findall(_STAGE, s, I)):
        n += 1
    if len(re.findall(_STAGE, s, I)) > 1:
        n += 1
    if re.search(rf"\b{_REGION}\b", s):
        n += 1
    if m:
        n += 1
        tail = re.split(r"[,;](?=\s*(?:and|but|so|which)\b)", m.group(1))[0]
        if re.search(r"\w+(?:,\s+\w[\w -]*)*\s+and\s+\w+", tail):
            n += 1
    return n


_LOGISTICS = re.compile(r"\b(?:send|sending|sent|show|showing|tell|telling|give|giving|ask|thank|let|walk|bring|update|write to|writing to|help|join|with|for|to|see|meet|call|email|from) you\b(?!\s+(?:back|were|are|did|had|have)\b)|\byour\s+(?:time|help|thoughts?(?!\s+(?:on|about))|advice|inbox|reply|day|week|calendar)\b|\bif (?:you|you'd|you're)\b|\bwould you\b|\bthank you\b", I)


def about_them(email, investor=None):
    """Every statement about the investor, for a person to read. The patterns below only know the common shapes."""
    if email.kind in ("reply", "recap", "update", "intro"):  # an intro request goes to a friend
        return []
    firm = email.firm or (investor or {}).get("firm", "")
    return [s for s in email.sentences if not s.endswith("?") and not MISMATCH.search(s) and _about(_LOGISTICS.sub(" ", s), firm)]


def look(email, facts=None, investor=None, today=None):
    """Returns (name, message, sentence, fix) for each line that sounds crawled."""
    today = today or dt.date.today()
    cold = email.kind in ("first", "dm", "forwardable", "intro")
    firm = email.firm or (investor or {}).get("firm", "")
    out, seen = [], set()

    def hit(name, message, sentence, fix):
        if (name, sentence) not in seen:
            seen.add((name, sentence))
            out.append((name, message, sentence, fix))

    about = [(n, s) for n, s in enumerate(email.sentences) if _about(s, firm) and not s.endswith("?")]
    if email.kind in ("reply", "recap", "update"):
        about = []
    for n, s in about:
        honest = bool(MISMATCH.search(s))
        after = email.sentences[n + 1] if n + 1 < len(email.sentences) else ""
        attrs = _attributes(s, firm)
        # "I saw you invest in Ohio" and "which is why I'm writing" are how people talk, so they need more before they count.
        if attrs < 3 and (REASON.search(s) or NOTICED.search(s)):
            attrs = min(attrs, 1)
        piece = PIECE.search(s)
        unread = re.search(r"\b(?:haven't|never|nothing|anything|couldn't)\b", s, I)
        said = None if unread else SAID.search(s) or (piece and re.search(r"\b(?:says?|said|asks?|asked|argues?|admits?|calls?|describes?|walks?|walked|claims?)\b", s[piece.end():], I))
        career = None if re.search(r"\bled\b.{0,40}\b(?:seed|round|series|pre-?seed)\b", s, I) else CAREER.search(s)
        path = re.match(r"From\s+[A-Z]\w+.{0,60}\bto\s+.{2,60},\s*you\b", s)
        named_past = bool(path) or bool(career and (re.search(_CAP, re.sub(r"\b(?:I|I'm|I've|We|AI|CEO|CTO|SaaS|B2B)\b", "", career.group("rest"))) or re.search(r"\b(?:19|20)\d\d\b|\b\w+ years\b", career.group("rest"))))
        same = SAME.search(s) or (WE_THAT.search(after) if after else None)
        turn = TURN.search(s) and (attrs >= 2 or said or named_past or piece) and not CHANGED.search(s)
        if (same or turn) and not honest and not REASON.search(s):
            hit("mirror", "A fact about them, then a neat turn into the pitch.", s if SAME.search(s) or turn else f"{s} {after}",
                "Say the first half the way you'd remember it, or say why you're writing. You don't need both halves to match.")
        if attrs >= 2 and not honest:
            hit("their-fund", "Tells them about their own fund.", s, "They know their cheque size, stage and region. Keep the one thing that made you pick them.")
        if (GIVEN.search(s) or FIT.search(s)) and not honest and not UNSURE.search(s):
            hit("fit-claim", "Works out why they fit, then announces it.", s, "Whether it fits is their call. Say what made you think of them, or go straight to what you do.")
        if GUSH.search(s):
            hit("gushes", "Says you were moved without saying by what.", s, "Every template has this line. Say what you did or changed because of it, or cut it.")
        if DEAL.search(s) and not honest:
            hit("deal", "Opens on a deal they did.", s, "It's the easiest thing for a tool to look up. If one company really made you think of them, say why, loosely.")
        quoted = QUOTE.search(s)
        topic = re.match(r"\s*(?:,|on|about|that|where|arguing|saying|asking)\s+(.+)", s[piece.end():], I) if piece else None
        long_piece = topic and len(topic.group(1).split()) > 11 and not NOTICED.search(s)
        if quoted or (said and len(s.split()) > 6) or long_piece:
            hit("quote-back", "Repeats what they said back to them.", s, "Name the topic loosely and say what it changed for you. If it changed nothing, cut it.")
        if (named_past or JOB.search(s)) and not honest:
            hit("career", "Reads their CV back to them.", s, "One loose mention with a reason is fine (\"you used to run a plant\"). Names, titles and years aren't.")
        if re.search(r"\b(?:in|since|back in|from)\s+(?:19|20)\d\d\b", s) and not re.search(r"\b(?:we|our|I)\b", s.split(",")[0], I):
            hit("stacked", "Puts a date on their past.", s, "Drop the date. It's often wrong, and nobody remembers a stranger's dates.")
        hard = attrs >= 3
        parts = sum([bool(quoted), bool(named_past), hard, bool(re.search(r"\b(?:partner|principal|director|head of|general partner)\b", s, I) and named_past)])
        if parts >= 2:
            hit("stacked", "Several hard facts about them in one line.", s, "Keep the one you'd still remember tomorrow.")
        if EMOJI.search(s) or SUFFIX.search(s):
            hit("scraped-bits", "Looks pasted from a profile.", s, "Write the name the way people say it.")
    told = re.compile(rf"^(?:You\s+(?:also\s+|now\s+)?{_FACT_VERB}\b|You're\s+(?!welcome|busy|right|probably)\w+|You've\s+\w+|(?:Part\s+of\s+)?[Yy]our\s+(?!partner|colleague|associate|assistant|office|team|friend|old\b|former\b)(?:\w+\s+){{1,9}}?(?:is|was|says|said|are|were|has|puts?|asks?|calls?|suggests?|matched|shows?|would|makes?|gives?|tells?|means?|puts)\b|(?i:{_names(firm)})(?:'s)?(?:\s+[\w&'.]+){{0,3}}?\s+[a-z]+)")
    for n, s in about:
        if told.search(s) and not FIRST_PERSON.search(s) and not REASON.search(s) and not MISMATCH.search(s):
            hit("told-them", "Tells them a fact about themselves.", s, "They already know it. \"I saw you...\" with a reason sounds like a person. Leaving it out is fine too.")
    for s in email.sentences:
        if cold and re.search(r"\bcongrat|\b(?:great|exciting|wonderful|fantastic|amazing|impressive)\s+to\s+(?:see|read|hear)\b(?=.{0,60}\b(?:fund|close[ds]?|led|lead|joined?|launch\w*|award\w*|named|promot\w+|new role)\b)", s, I):
            hit("congrats", "Congratulates a stranger.", s, "It's the easiest line to automate, so it reads that way. Start with your company.")
        if SOURCE.search(s) and email.kind not in ("reply", "recap") and not re.search(r"\bsa(?:ys|id|y) (?:no|you don't|only|not)\b", s, I):
            hit("source-told", "Says where you looked them up.", s, "Say the thing itself, or leave it out.")
    if len({s for name, _, s, _ in out if name in RESEARCHED}) >= 2:
        both = [s for name, _, s, _ in out if name in RESEARCHED]
        hit("stacked", "More than one researched line about them.", both[0], "Keep one, or none.")
    day = parse_date(email.head.get("hook-date") or (investor or {}).get("hook_date"))
    dated = any(re.search(r"\b(?:a while (?:back|ago)|years? ago|back (?:in|when)|last year|used to|once|early on|(?:19|20)\d\d)\b", s, I) for _, s in about)
    if day and about and cold and not dated and (today - day).days > 365:
        hit("stale", f"The thing you mention is from {day.isoformat()}, over a year ago.", about[0][1], "Say when it was, find something current, or drop it.")
    for s in email.sentences:
        if email.kind == "reply":
            break
        ours = [x for x in numbers.find(s, _skip(facts, firm)) if not numbers.theirs(s, x.start, lambda part: _about(part, firm))]
        for x in ours:
            digits = re.sub(r"\D", "", re.search(r"\d[\d,.]*", x.raw).group(0)).strip("0")
            if (x.kind == "money" and len(digits) >= 4) or (x.kind == "count" and len(digits) >= 4 and x.value >= 1000) or (x.kind == "percent" and "." in x.raw and x.value >= 10):
                hit("too-exact", f"{x.raw} is more exact than anyone says out loud.", s, "Round it, and never up to a better-looking number.")
        if len(ours) >= 4:
            hit("number-string", f"{len(ours)} numbers in one sentence.", s, "Lead with the strongest one. The rest belong in the deck.")
    return out


def _skip(facts, firm):
    return ([firm] if firm else []) + (facts.names + [facts.company] if facts else [])


def shape(email):
    """The move the personal line makes, for spotting the same one across a batch."""
    names = {name for name, *_ in look(email)}
    for k in ("congrats", "gushes", "deal", "quote-back", "career", "their-fund", "fit-claim", "mirror", "told-them"):
        if k in names:
            return k
    return ""
