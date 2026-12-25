"""Wording that costs an investor email trust. This never says who or what wrote a line: people write all of these too."""
import re

I = re.I
# One of these alone is normal. Two different kinds in one short email is a pattern.
TELLS = [
    ("contrast", r"\b(?:is|are|was|we're|it's|this is|that's)(?:n't| not)\s+(?:just\s+|only\s+|merely\s+|about\s+)?[^.,;:!?]{2,45}[.,;:\u2014-]+\s*(?:it's|it is|they're|this is|but|we're)\b|\bnot\s+(?:just|only|merely)\b.{3,70}\b(?:but|it's)\b|\b(?:less|more) \w+, (?:more|less) \w+\b",
     "says what it isn't before what it is"),
    ("staccato", None, "three clipped sentences in a row"),
    ("three-adjectives", r"\b(?:faster|smarter|better|simpler|cheaper|safer|easier|simple|fast|secure|scalable|seamless|clear|reliable|powerful|intuitive|smart|modern)\b,\s+(?:\w+),?\s+and\s+\w+\b", "adjectives in threes"),
    ("tidy-closer", r"(?:^|[.!?]\s+)(?:that's (?:the (?:whole )?(?:point|idea|bet|gap)|it|why we)|and that matters|that changes (?:now|here|today)|period|full stop|it's that simple|simple as that)\b[^.?!]{0,30}[.!]", "a line written to be quoted"),
    ("self-question", r"\b(?:the (?:result|catch|kicker|best part|problem)|why|so what)\s*\?\s+[A-Z]", "asks itself a question"),
    ("dash", r"\u2014|\s--?\s|\s\u2013\s", "a dash holding the sentence together"),
    ("hype", r"\b(?:leverag\w+|seamless\w*|robust|synerg\w+|game[- ]chang\w+|revolutioni[sz]\w+|revolutionary|cutting[- ]edge|state[- ]of[- ]the[- ]art|best[- ]in[- ]class|world[- ]class|next[- ]gen(?:eration)?|unlock(?:s|ing)?|empower\w*|elevat\w+|supercharg\w+|reimagin\w+|redefin\w+|transformative|groundbreaking|delv\w+|holistic|paradigm|disrupt(?:ive|ing)|harness\w*|streamlin\w+|frictionless|effortless\w*|pivotal|testament|tapestry|democrati[sz]\w+|value proposition|at the intersection of|ai-powered|ai-driven|end-to-end)\b", "brochure words"),
    ("trailing-promise", r",\s+(?:enabling|empowering|driving|ensuring|unlocking|transforming|fostering|positioning us|paving the way|making it (?:easy|simple|possible))\b", "a promise hung on the end"),
    ("label", r"(?m)^\s*(?:\*\*)?(?:the (?:problem|solution|ask|company|team|opportunity|traction)|problem|solution|traction|ask|team|why (?:now|you|us)|quick context|context|tl;?dr|status|highlights)(?:\*\*)?\s*:", "labels instead of sentences"),
    ("model-words", r"\b(?:resonat\w+|align(?:s|ed)? (?:with|closely|perfectly)|deeply|genuinely|truly|fascinating|compelling|navigat\w+ the|landscape|journey|crucial|underscor\w+|showcas\w+|foster\w*)\b", "words AI drafts lean on"),
]
# These cost something on their own.
ALONE = [
    ("stock-opener", r"\bI hope (?:this|you)\b.{0,40}\b(?:finds?|well|great)\b|\bhope (?:you're|you are|all is|this finds)\b|\bquick question\b|\bI(?:'m| am| wanted to| just wanted to) reach(?:ing)? out\b|\bmy name is\b|\bI'll keep this (?:short|brief)\b|\bI know you're (?:very |super |really )?busy\b|\bsorry (?:to bother|for the cold)\b",
     "An opener everyone uses.", "Start with what your company does or why you picked them."),
    ("praise", r"\b(?:impressed|inspired|blown away) by your\b|\b(?:huge|big|long-?time) (?:fan|admirer) of\b|\b(?:I|we) (?:really |truly |deeply )?(?:admire|love|respect) (?:your|what you)\b|\byour (?:impressive|amazing|incredible|remarkable|visionary|inspiring|stellar|outstanding|unique)\b|\bthought leader\b",
     "Praise from a stranger.", "Cut it. A reason to write does more."),
    ("vague-traction", r"\b(?:strong|great|solid|impressive|significant|tremendous|massive|explosive|rapid|incredible) (?:early )?(?:traction|growth|momentum|interest|demand|pipeline|engagement|feedback)\b|\bgrowing (?:fast|rapidly|quickly)\b|\bmany (?:happy )?customers\b|\blots of (?:interest|momentum)\b|\bhuge (?:market|opportunity)\b",
     "No number behind this.", "Give the number, or say plainly that it's early."),
    ("no-competition", r"\b(?:no|zero) (?:direct |real |true )?(?:competitors|competition)\b|\b(?:no one|nobody) else (?:is|does|has)\b|\bthe only (?:\w+ ){0,2}(?:platform|company|solution|tool|product|startup)\b|\bfirst and only\b",
     "Claims nobody else does this.", "Name what the buyer uses today, even if it's a spreadsheet."),
    ("slice-of-market", r"\b(?:just|only|capture|get)(?: need| want| take)? (?:0\.\d+|1|2|5|one|two|five)\s?(?:%|percent) of (?:the |this |a )?(?:\S+ ){0,2}market\b", "Sizes the company as a slice of a big market.", "Count the buyers you can reach and what they pay."),
    ("promise", r"\bguarantee[sd]?\b|\brisk-free\b|\bcan't fail\b|\bonce-in-a\b|\bdon't miss\b", "Promises an outcome.", "Say what you expect and what it depends on."),
    ("nda", r"\bNDA\b|\bnon-disclosure\b", "Brings up an NDA.", "Leave it out of first contact. In a 2026 survey of VCs it came up as a later-stage ask."),
]
NAG = re.compile(r"\b(?:just )?(?:following up|follow(?:ing)?[- ]up on|circling back|bumping|bump this|checking in|check in|touching base|gentle reminder|friendly reminder|top of your inbox|in case (?:this|it|my) (?:got|was) (?:buried|missed)|per my last|did you (?:get|see) my)\b", I)
LEFTOVER = [
    ("placeholder", r"\[[^\]\n]{1,60}\](?!\()|\{\{?[^}\n]{1,60}\}?\}|<<[^>\n]+>>|>>>|<(?:first|last|name|firm|company|fund|city|your)[^>\n]*>|\bTODO\b|\bTBD\b|\bXX+\b|\$X+\b|\blorem ipsum\b|%[A-Z_]{3,}%", "A blank was never filled in."),
    ("chat-text", r"(?m)^\s*(?:sure|certainly|absolutely|of course)[!,.]|\bas an ai\b|\bhere(?:'s| is) (?:your|the|a|an) (?:\w+ )?(?:revised|updated|improved|polished|draft|version|rewrite|email)\b|\blet me know if you(?:'d| would) like (?:me|any|another)\b", "Text from an AI chat is still in here."),
    ("markdown", r"\*\*[^*\n]+\*\*|(?m)^#{1,4}\s|```|\]\(https?://".replace("(?m)", ""), "Formatting marks will show in the email."),
]


def tells(email):
    """{kind: (what, where)} for the patterns above."""
    found = {}
    for name, rx, what in TELLS:
        if rx is None:
            run = 0
            for s in email.sentences:
                run = run + 1 if len(s.split()) <= 5 and not s.endswith("?") else 0
                if run == 3:
                    found[name] = (what, s)
        else:
            for text in (email.core, email.subject):
                m = re.search(rx, text, I)
                if m:
                    found[name] = (what, text[max(0, m.start() - 20):m.end() + 30])
                    break
    return found
