"""A four-interval call-and-response. Only symbolic patterns enter the audio renderer."""
import io,math,random,re,time,wave
from array import array
from functools import lru_cache
from itertools import product

PATTERNS=[''.join(p) for p in product('sl',repeat=4) if len(set(p))==2]

def quantize(taps):
    gaps=[b-a for a,b in zip(taps,taps[1:])]
    if len(gaps)!=4 or min(gaps)<.085 or max(gaps)>2.5:return None
    # Fit short and long durations jointly, allowing a different tempo per caller.
    order=sorted(gaps)
    def error(split):
        return sum((x-sum(g)/len(g))**2 for g in (order[:split],order[split:]) for x in g)
    k=min(range(1,4),key=error)
    if order[k]<1.38*order[k-1]:return None
    return ''.join('s' if x<order[k] else 'l' for x in gaps)

def offsets(pattern,voice):
    marks=[0]
    for ch in pattern:marks.append(marks[-1]+(260 if voice==0 else 205)*(1 if ch=='s' else 2))
    return marks

@lru_cache(maxsize=28)
def tone(pattern,voice):
    if pattern not in PATTERNS or voice not in (0,1):raise ValueError()
    marks=offsets(pattern,voice)
    data=array('h',[0])*((marks[-1]+230)*8)
    freq=(440,660)[voice]
    pulse=[int(16200*(1-math.exp(-k/10))*math.exp(-k/210)*(math.sin(2*math.pi*freq*k/8000)+.45*math.sin(2*math.pi*freq*1.7*k/8000))) for k in range(1400)]
    for start in marks:data[start*8:start*8+len(pulse)]=array('h',pulse)
    out=io.BytesIO()
    with wave.open(out,'wb') as w:
        w.setparams((1,2,8000,0,'NONE','not compressed'));w.writeframes(data.tobytes())
    return out.getvalue()

class Knock:
    def __init__(self):
        self.mode='idle';self.taps=[];self.pattern='';self.lines=[];self.turns=0

    def answer(self,cmd,tap_at=None):
        cmd=' '.join(cmd.lower().strip(' .!?').split())
        if self.mode=='idle':
            if cmd not in ('secret knock','knock knock','the secret knock'):return None
            self.mode='tap'
        if cmd in ('leave','exit','zero','0','cancel'):
            self.__init__();return ('Your solo ticket is safe.','',[])
        if cmd in ('retry','new knock','9','nine'):
            self.__init__();self.mode='tap'
        if self.mode=='tap':
            parts=re.sub('[,.-]',' ',cmd).split()
            if cmd in ('1','one','tap'):
                t=time.monotonic() if tap_at is None else tap_at
                if self.taps and not 0<t-self.taps[-1]<=2.5:self.taps=[]
                self.taps.append(t)
                if len(self.taps)<5:return ('','',[])
                self.pattern=quantize(self.taps);self.taps=[]
            elif len(parts)==4 and all(x in ('short','long') for x in parts):
                self.taps=[]
                self.pattern=''.join(x[0] for x in parts)
            else:
                return ("May knows your knock. Tap one five times, mixing short and long gaps. Or say short, short, long, short. Zero leaves.",'',[])
            if self.pattern not in PATTERNS:
                self.pattern='';self.taps=[]
                return ('I need two different gaps. Try saying long, short, short, long.','',[])
            # Never use the same rhythm, or a one-interval variation, as a decoy.
            other=[p for p in PATTERNS if sum(x!=y for x,y in zip(p,self.pattern))>=2]
            self.lines=random.sample(other,2)+[self.pattern]
            random.shuffle(self.lines);self.mode='choose'
            # The fifth keypad digit belongs only to the capture phase.
            return self.challenge()
        if self.mode=='won':return ("I'm on the platform. Your knock brought me home. Nine plays again. Zero returns.",'carriage',[])
        if cmd in ('repeat','replay','again','7','seven','play again','say that again'):
            return self.challenge()
        match=re.fullmatch(r"(?:(?:i choose|i pick|i think it is|it's|try) )?(?:the )?(?:(?:window|line) )?(?:number )?(one|two|three|[123]|first|second|third)(?: window)?(?: please)?",cmd)
        if not match:
            return ('Pick window one, two or three. Seven plays the knocks again. Zero returns to Ada.','',[])
        cmd=match[1]
        pick={'first':0,'second':1,'third':2,'one':0,'two':1,'three':2,'1':0,'2':1,'3':2,'line one':0,'line two':1,'line three':2}.get(cmd)
        if pick is not None:
            self.turns+=1
            if self.lines[pick]==self.pattern:
                self.mode='won'
                return ("It's May. I knew it was you. I tapped it back through the glass. We're home. Zero returns. Nine plays again.",'carriage',[('Home',self.pattern,1)])
            return ('That was an empty carriage. Listen for the same gaps at a faster pace. Seven replays the lines.','',[])
    def challenge(self):
        return ('Three windows answer. Which one is May? Say one, two or three. Seven repeats.','',[('You',self.pattern,0)]+[(str(i+1),p,1) for i,p in enumerate(self.lines)])
