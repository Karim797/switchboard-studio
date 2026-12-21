"""The return wire. Each digit is a note, including repeated pitches."""
from itertools import product
import re

NOTES = {"1":"low", "2":"middle", "3":"high"}
PREFIX = ["".join(p) for k in range(3) for p in product("123", repeat=k)]
TUNES = ["".join(p) for p in product("123", repeat=3)]
WITNESSES = ["carriage","tower","ledger"]
KEEPER = "The night keeper"
DAWN = "The fourth line"
INVITE = "Wait. A fourth socket just lit up. Press four to send a signal into yesterday."
PROMPTS = [
    "May here. Before the train left, the glass rang {note}. That's the first note.",
    "Ellis. The second note came through the rails. {note}. I thought the track was singing.",
    "Iris here. The third note was {note}. A ticket just printed. It's dated tomorrow."
]


def parse_wire(text):
    words = text.lower().strip(" .!?")
    for i, choices in enumerate(("one|low|may|carriage","two|middle|medium|ellis|tower","three|high|iris|ledger"),1):
        if re.fullmatch(r"(?:play |connect |call |the )?("+choices+r")(?: note)?(?: please)?",words):
            return str(i)
    return {"repeat":"7","help":"8","hint":"8","restart":"9","again":"7","undo":"0","clear":"0"}.get(words,words)


def chapter(g):
    if g.ending == DAWN:
        return "dawn"
    if g.signal is None:
        return ""
    if len(g.signal)<3:
        return "compose"
    return "answer" if g.heard==7 else "receive"


def guide(g):
    mode = chapter(g)
    if mode=="receive":
        names = ["May, one", "Ellis, two", "Iris, three"]
        return "Call " + " or ".join(n for i,n in enumerate(names) if not g.heard & (1<<i)) + "."
    if mode=="dawn":
        return "Press nine for a new mystery."
    if mode=="answer":
        return f"Play the notes backwards. {len(g.answer)} of three entered. One low, two middle, three high. Eight reads the clues. Zero clears."
    return f"Write a three note signal. {len(g.signal)} entered. One low, two middle, three high. Zero clears."


def step(g, key):
    # Repeat retains the voice that spoke the preceding clue.
    mode = chapter(g)
    if key=="7":
        return g.last
    g.narrator = ""
    if mode=="dawn":
        return g.last
    if key=="0" and mode!="receive":
        if mode=="compose":
            g.signal=""
        else:
            g.answer=""
        return "Cleared. "+guide(g)
    if key not in NOTES:
        if mode=="answer":
            return "In time order. " + ", ".join(NOTES[n] for n in g.signal)+". "+guide(g)
        return guide(g)
    if mode=="compose":
        g.signal+=key
        if len(g.signal)<3:
            return NOTES[key].capitalize()+". "+guide(g)
        return ("The wire goes cold. Yesterday, three phones ring. Press star for a ticket to pass to another caller, or listen yourself. "+guide(g))
    if mode=="receive":
        i=int(key)-1
        g.heard |= 1<<i
        g.narrator=WITNESSES[i]
        return PROMPTS[i].format(note=NOTES[g.signal[i]])+" "+guide(g)
    g.answer+=key
    if len(g.answer)<3:
        return NOTES[key].capitalize()+". "+guide(g)
    if g.answer!=g.signal[::-1]:
        g.answer=""
        g.mistakes+=1
        return "The wire hums, then snaps. Start with Iris. "+guide(g)
    g.ending=DAWN
    return finale(g)


def finale(g):
    return ("I know that tune. "+", ".join(NOTES[n] for n in g.signal)+
            ". I used to hum it to May. The phone is ringing on the empty platform. "
            "For the first time in thirty years, I let it ring. May takes my hand. Twelve oh two.")


def view(g):
    mode=chapter(g)
    return dict(mode=mode, invite=g.ending==KEEPER and not mode,
                score=[NOTES[n] if mode in ("compose","dawn") or g.heard & (1<<i) else None
                       for i,n in enumerate(g.signal or "")],
                answer=[NOTES[n] for n in g.answer])


# 13 incomplete tunes, then 27 tunes × (7 partial masks + 13 answer prefixes + dawn).
SIZE=580
OFFSET=14000


def pack(g):
    if len(g.signal)<3:
        return PREFIX.index(g.signal)
    sub=20 if g.ending==DAWN else g.heard if g.heard<7 else 7+PREFIX.index(g.answer)
    return 13+21*TUNES.index(g.signal)+sub


def unpack(g, state):
    g.won=True
    g.ending=KEEPER
    if state<13:
        g.signal=PREFIX[state]
    else:
        tune, sub=divmod(state-13,21)
        g.signal=TUNES[tune]
        g.heard=min(sub,7)
        if sub==20:
            g.ending=DAWN
            g.answer=g.signal[::-1]
        elif sub>=7:
            g.answer=PREFIX[sub-7]
    g.last=finale(g) if g.ending==DAWN else step(g,"8")
