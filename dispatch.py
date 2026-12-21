"""Voice-only shortcuts. No audio or caller identifiers are retained here."""
from datetime import datetime,timezone,date
from itertools import permutations
import re
from story import Story, COLORS, PLACES, LINES, SOUNDS, casebook

def daily(day=None):
    day=day or datetime.now(timezone.utc).date()
    # 37 and 108 are coprime. Every layout appears once in a 108-day cycle.
    n=((day-date(2026,12,1)).days*37+17)%108
    return Story(routes=list(list(permutations(COLORS))[n//18]),
                 landmarks=list(list(permutations(PLACES))[n//3%6]),target=n%3)

def resume_text(reply,spoken):
    if not spoken or not reply.startswith(spoken):
        return reply
    # Replay from the last sentence boundary. Never echo unverified event text.
    start=max(spoken.rfind('. '),spoken.rfind('? '),spoken.rfind('! '))
    return reply[start+2:] if start>=0 and reply[start+2:].strip() else reply

def nudge(game,level):
    if game.signal is not None or game.won:
        return game.guide()
    if game.routed:
        return 'Think back to the carriage. Say the sound, or press eight to hear it again.'
    if level==1:
        return 'Listen for three links. A sound, a place, a color. '+game.guide()
    if level==2 or len(game.clues)<3:
        return casebook(game,'my notes')
    place=game.landmarks[game.target]
    return f"Follow the {SOUNDS[game.target]} to the {place}. Iris said: "+game.clues['ledger']+' '+game.guide()

def theory(game,words):
    if game.routed or game.won or game.signal is not None:return
    m=re.fullmatch(r'(?:my theory is |check my theory |i think )(?:the )?(whistle|bell|drum) (?:at|means|leads to) (?:the )?(pier|mill|orchard)(?: (?:means|leads to|takes) (?:the )?(red|blue|green)(?: track)?)?',words)
    if not m:return
    sound,place,color=m.groups()
    for line in LINES[:3 if color else 2]:
        if line not in game.clues:return 'We still need the '+line+'. '+game.guide()
    if sound!=SOUNDS[game.target]:return 'That sound differs from May’s. Check the carriage again.'
    if place!=game.landmarks[game.target]:return 'Right sound. Check Ellis’s landmark again.'
    if color and color!=game.solution:return 'Right landmark. Check the color in Iris’s ledger.'
    return ('All three clues agree. ' if color else 'That sound and landmark match. ')+game.guide()

def rehearsed_route(game, command):
    """Trace a proposed route backwards, using only collected testimony."""
    if not re.match(r'^(what if|suppose|test track|preview track)\b',command):
        return None
    match=re.fullmatch(r'(?:what if|suppose|test track|preview track) (?:(?:we|i) (?:take|choose|pick) )?(?:the )?(red|blue|green)(?: (?:line|track))?',command)
    if not match:
        return "Try one track at a time. Say, what if red? Nothing moved."
    if game.phase!='route' or game.signal is not None:
        return "No switch moved. "+game.guide()
    track=match[1]
    stop=PLACES[game.routes.index(track)]
    sound=SOUNDS[game.landmarks.index(stop)]
    result=("That matches May's call." if sound==SOUNDS[game.target]
            else f"But May heard a {SOUNDS[game.target]}.")
    return f"The {track} track passes the {stop}. Ellis heard a {sound} there. {result} No switch moved. Say a color to commit."
