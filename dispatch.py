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

# Each candidate stores only public facts that could be revealed by a witness.
# The filter never reads the hidden solution, seed or unvisited lines.
def make_cases():
    for t in range(3):
        for places in permutations(PLACES):
            for colors in permutations(COLORS):
                world=Story(target=t,landmarks=list(places),routes=list(colors))
                yield (world.evidence(),(SOUNDS[t],places[t],world.solution))
CASES19=tuple(make_cases())

# Index only built-in evidence. Keep ordering and duplicate solutions intact.
from itertools import combinations
_CASE_INDEX={}
for _facts,_answer in CASES19:
    for _size in range(len(_facts)+1):
        for _subset in combinations(_facts.items(),_size):
            _CASE_INDEX.setdefault(frozenset(_subset),[]).append(_answer)

def consistent19(clues):
    return list(_CASE_INDEX.get(frozenset(clues.items()),()))

def deduction19(game,words):
    words=' '.join(re.findall('[a-z]+',words.lower()))
    if not re.match(r'^(?:could (?:it|that|the train|the route) be|is it possible|can we rule out|check the clues|what can we prove|what do we know for sure)\b',words):
        return
    if game.phase not in ('listen','route') or game.signal is not None:return game.guide()
    live=consistent19(game.clues)
    if not live:return 'The statements do not line up. Repeat the last clue.'
    groups=[SOUNDS,PLACES,COLORS]
    terms=words.split()
    picks=[[t for t in group if t in terms] for group in groups]
    if any(len(p)>1 for p in picks) or set(terms)&{'not','never','except','or','without'}:
        return 'Try one positive claim at a time. No switch moved.'
    claims=[(i,p[0]) for i,p in enumerate(picks) if p]
    if not claims and not words.startswith(('check the clues','what can','what do')):
        return 'Name a sound, landmark or color. No switch moved.'
    missing=[name for k,name in zip(LINES,['May','Ellis','Iris']) if k not in game.clues]
    next_line=(' Rewind first.' if game.plugged else '')+(' Ask '+missing[0]+' next.' if missing else ' No switch moved.')
    if not claims:
        fixed=[next(iter(values)) for values in (set(r[i] for r in live) for i in range(3)) if len(values)==1]
        return ('Proven: '+', '.join(fixed)+'.' if fixed else 'No single route is proven yet.')+f' {len(live)} possible stories.'+next_line
    remaining=live
    for i,term in claims:
        keep=[r for r in remaining if r[i]==term]
        if not keep:
            return 'Ruled out. '+term.capitalize()+' conflicts with the evidence. That link allows only '+ ' or '.join(sorted({r[i] for r in remaining}))+'.'+next_line
        remaining=keep
    status='Proven.' if len(remaining)==len(live) else 'Possible, not proven.'
    return f'{status} {len(remaining)} of {len(live)} stories fit that claim.'+next_line

# The watch lives in a single call. Evidence alone decides which links fail.
def watch20(clues,guess):
    if not guess:return None
    rows=consistent19(clues)
    if not rows:return None
    # Each link can be tested independently once its witness is known.
    # Ellis and Iris can contradict a pair even if each value is possible alone.
    failures=[]
    for i,line in enumerate(LINES):
        if line not in clues:continue
        idx=(0,) if i==0 else (i-1,i)
        if not any(all(r[j]==guess[j] for j in idx) for r in consistent19({line:clues[line]})):
            failures.append(('May','Ellis','Iris')[i])
    fits=sum(r==guess for r in rows)
    state='Contradicted' if not fits else 'Proven' if fits==len(rows) else 'Open'
    repairs=min(sum(x!=y for x,y in zip(guess,r)) for r in rows)
    return dict(chain=guess,state=state,matches=fits,total=len(rows),failures=failures,changes=repairs)

def watch_words20(w):
    if not w:return 'No theory pinned. Say, pin bell, mill, red.'
    if w['failures']:
        count=w['changes']
        return 'Theory broken by '+', '.join(w['failures'])+f'. Change at least {count} '+('detail.' if count==1 else 'details.')
    if w['state']=='Proven':return 'All three witnesses confirm your theory. The switch is still yours.'
    return f"Still possible. {w['matches']} of {w['total']} stories fit."

def pin20(text):
    words=re.findall('[a-z]+',text.lower())
    if not words or words[0] not in ('pin','track','remember'):return
    if words[0]!='pin' and words[1:3]!=['my','theory']:return
    groups=[SOUNDS,PLACES,COLORS]
    terms=[[w for w in words if w in g] for g in groups]
    allowed=set(SOUNDS+PLACES+COLORS+'pin track remember my theory the a at on to is takes and'.split())
    if any(len(t)!=1 for t in terms) or set(words)-allowed:return ()
    return tuple(t[0] for t in terms)

def question21(game,guess,words):
    m=re.fullmatch(r'(?:please )?(?:challenge|question|cross[ -]?examine|ask) (may|ellis|iris)(?: about (?:my|the) (?:theory|prediction))?',words)
    if not m:return
    name=m[1]
    i=['may','ellis','iris'].index(name)
    line=LINES[i]
    if not guess:return ('Pin a theory first. Say pin bell, mill, red.', '')
    if line not in game.clues:return (name.title()+" hasn't testified yet. "+game.guide(),'')
    # Isolate this one statement. No hidden truth or other witness can fill a gap.
    rows=consistent19({line:game.clues[line]})
    if i:rows=[r for r in rows if r[i-1]==guess[i-1]]
    values={r[i] for r in rows}
    if len(values)!=1:return ('That line is unclear. Please repeat the clue.', '')
    actual=next(iter(values))
    claim=guess[i]
    if i==0:
        speech=f"It's May. You said {claim}. I heard a {actual} through the glass."
    elif i==1:
        speech=f"Ellis here. For a {guess[0]}, you marked the {claim}. My tower log puts it at the {actual}."
    else:
        speech=f"Iris here. You gave the {guess[1]} the {claim} track. My ledger says {actual}."
    return speech+(" That link holds." if actual==claim else " That link breaks.")+" Your prediction stays pinned.",line

def revision22(guess,words):
    """An explicit edit never doubles as a track selection."""
    if not re.match(r'^(?:please )?(?:change|correct|edit|replace) (?:my |the )?(?:sound|place|track)\b',words):return
    m=re.fullmatch(r'(?:please )?(?:change|correct|edit|replace) (?:my |the )?(sound|place|track) (?:to|with) (?:the )?([a-z]+)',words)
    if not m or not guess:return ()
    i=['sound','place','track'].index(m[1])
    if m[2] not in (SOUNDS,PLACES,COLORS)[i]:return ()
    return (*guess[:i],m[2],*guess[i+1:])

# A public puzzle identifier, never a checkpoint or a bearer credential.
FIRST23='silver amber quiet lucky velvet frozen copper golden scarlet midnight winter distant'.split()
LAST23='moon star lantern bridge river cloud harbor garden castle'.split()
_PUBLIC_ROUTES=tuple(permutations(COLORS))
_PUBLIC_LANDMARKS=tuple(permutations(PLACES))
_ROUTE_INDEX={route:i for i,route in enumerate(_PUBLIC_ROUTES)}
_LANDMARK_INDEX={landmarks:i for i,landmarks in enumerate(_PUBLIC_LANDMARKS)}

def case_name(game):
    n=_ROUTE_INDEX[tuple(game.routes)]*18+_LANDMARK_INDEX[tuple(game.landmarks)]*3+game.target
    return FIRST23[n//9]+' '+LAST23[n%9]

def open_case(name):
    a,b=name.split()
    n=FIRST23.index(a)*9+LAST23.index(b)
    return Story(routes=list(_PUBLIC_ROUTES[n//18]),
                 landmarks=list(_PUBLIC_LANDMARKS[n//3%6]),target=n%3)

def false_signal(clues):
    """Build the challenge from testimony, never from a hidden ticket."""
    if set(clues)!=set(LINES):return
    rows=consistent19(clues)
    if len(rows)!=1:return
    truth=rows[0]
    groups=[SOUNDS,PLACES,COLORS]
    i=sum(g.index(x) for g,x in zip(groups,truth))%3
    fake=list(truth)
    fake[i]=groups[i][(groups[i].index(truth[i])+1)%3]
    return dict(field=('sound','place','track')[i],real=truth[i],claim=', '.join(fake),witness=('May','Ellis','Iris')[i])
