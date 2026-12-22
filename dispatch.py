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

def route_board(game):
    """Only draw connections after the three sources have been heard."""
    if game.phase!='route' or game.signal is not None:
        return []
    return [dict(track=color,place=place,sound=SOUNDS[game.landmarks.index(place)])
            for color,place in zip(game.routes,PLACES)]

def compare_tracks(game,command):
    words=' '.join(command.lower().strip(' .!?').split())
    if not re.match(r'^(?:please )?(?:compare|contrast|which (?:track|route) is better)\b',words):
        return None
    board=route_board(game)
    if not board:
        return 'No switch moved. '+game.guide()
    pair=re.fullmatch(r'(?:please )?(?:compare|contrast|which (?:track|route) is better) (?:the )?(red|blue|green)(?: track)? (?:and|with|versus|vs|or) (?:the )?(red|blue|green)(?: track)?',words)
    if not pair or pair[1]==pair[2]:
        return 'Name two different tracks. Try compare red and blue. No switch moved.'
    a,b=[next(row for row in board if row['track']==c) for c in pair.groups()]
    def trace(row):
        return f"{row['track'].title()} passes the {row['place']}, where Ellis heard a {row['sound']}."
    match=next((row['track'] for row in (a,b) if row['sound']==SOUNDS[game.target]),None)
    verdict=(match.title()+' matches.' if match else 'Neither matches. Check the third track.')
    return f"May heard a {SOUNDS[game.target]}. {trace(a)} {trace(b)} {verdict} No switch moved. Say a color to commit."

def alternate_call(game, command):
    """Change one premise while holding both other witnesses fixed."""
    if not re.match(r'^(?:what if|suppose|imagine) (?:may|she|the sound|i heard)\b', command):
        return None
    if not route_board(game):
        return 'We need the three statements and an open line first. No switch moved. '+game.guide()
    m=re.fullmatch(r'(?:what if|suppose|imagine) (?:(?:may|she) (?:had )?heard|the sound (?:was|were)|i heard) (?:a |the )?(bell|drum|whistle)(?: instead)?',command)
    if not m:
        return 'Change one sound. Try, what if May heard a bell? No switch moved.'
    def trace(sound):
        stop=game.landmarks[SOUNDS.index(sound)]
        return f"{sound} at the {stop}, {game.routes[PLACES.index(stop)]} track"
    actual=SOUNDS[game.target]
    if m[1]==actual:
        return "Same night. May actually heard that. "+trace(actual).capitalize()+". No switch moved."
    return f"Another night. A {trace(m[1])}. Tonight, a {trace(actual)}. No switch moved."
