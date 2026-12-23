"""Optional voice investigation. Exactly one claim is corrupted; the archive answers truthfully.
All candidates derive from the public claim and probe answers, never from the hidden truth."""
from dataclasses import dataclass, field
from math import log2
from secrets import choice
import re
from story import SOUNDS, PLACES, COLORS

FIELDS=('sound','place','track')
VALUES=tuple(tuple(v) for v in (SOUNDS,PLACES,COLORS))
VALUE_FIELD={value:i for i,group in enumerate(VALUES) for value in group}
LIMIT=3

from functools import lru_cache

@lru_cache(maxsize=4096)
def depth28(rows):
    """Minimax number of truthful archive checks to isolate one candidate."""
    if len(rows)<=1:return 0
    return min(1+max(depth28(y),depth28(n)) for _,y,n in partitions28(rows))

def partitions28(rows):
    for value,i in VALUE_FIELD.items():
        y=tuple(r for r in rows if r[i]==value)
        if y and len(y)<len(rows):
            yield value,y,tuple(r for r in rows if r[i]!=value)

@dataclass
class SignalAudit:
    truth: tuple[str,str,str]
    claim: tuple[str,str,str]
    candidates: list = field(init=False)
    history: list = field(default_factory=list)
    status: str = 'active'

    def __post_init__(self):
        if len(self.truth)!=3 or len(self.claim)!=3 or any(
            self.truth[i] not in VALUES[i] or self.claim[i] not in VALUES[i] for i in range(3)
        ) or sum(a!=b for a,b in zip(self.truth,self.claim))!=1:
            raise ValueError('Exactly one corrupted claim is required')
        self.candidates=[self.claim[:i]+(v,)+self.claim[i+1:]
                         for i,values in enumerate(VALUES) for v in values if v!=self.claim[i]]

    @classmethod
    def fresh(cls):
        truth=tuple(choice(values) for values in VALUES)
        i=choice(range(3))
        claim=truth[:i]+(choice([x for x in VALUES[i] if x!=truth[i]]),)+truth[i+1:]
        return cls(truth,claim)

    def best(self):
        # Select the yes/no question with the greatest expected reduction in entropy.
        n=len(self.candidates)
        if n<2 or len(self.history)>=LIMIT:return None
        best=None
        for i,values in enumerate(VALUES):
            for v in values:
                yes=sum(r[i]==v for r in self.candidates)
                if not 0<yes<n:continue
                p=yes/n
                bits=-p*log2(p)-(1-p)*log2(1-p)
                item={'field':FIELDS[i],'value':v,'yes':yes,'no':n-yes,'bits':round(bits,3)}
                if best is None or bits>best[0]+1e-10:best=(bits,item)
        return best[1] if best else None

    def repair(self):
        if len(self.candidates)!=1:return None
        row=self.candidates[0]
        i=next(i for i in range(3) if self.claim[i]!=row[i])
        return {'field':FIELDS[i],'before':self.claim[i],'after':row[i]}

    def previews(self):
        left=LIMIT-len(self.history)
        if self.status!='active' or left<=0:return {}
        return {v:dict(yes=len(y),no=len(n),needed=cost,safe=cost<=left)
                for v,y,n in partitions28(tuple(self.candidates))
                for cost in [1+max(depth28(y),depth28(n))]}

    def view(self):
        return {'preview':self.previews(),'claim':list(self.claim),'candidates':[list(c) for c in self.candidates],
                'history':[dict(r) for r in self.history],'remaining':LIMIT-len(self.history),
                'best':self.best() if self.status=='active' else None,'repair':self.repair(),
                'status':self.status}

    def summary(self):
        r=self.repair()
        if r:
            return f"One possible truth remains. Replace {r['before']} with {r['after']}. Say confirm repair or press three."
        n=len(self.candidates)
        if len(self.history)>=LIMIT:
            return f"{n} possible truths remain. The archive budget is used. No safe repair. Say cancel or new audit."
        best=self.best()
        return f"{n} possible truths remain. {LIMIT-len(self.history)} checks left. Best check: {best['value']} splits them {best['yes']} versus {best['no']}. Say best check or press one. Ask why or press four."

    def opening(self):
        return "Red flag audit. One of these three claims is false: "+", ".join(self.claim)+". "+self.summary()

    def respond(self,words):
        words=words.lower().strip(' .!?')
        if words in ('0','zero','cancel','exit','stop','leave'):
            self.status='cancelled';return 'Audit cancelled. Your train is unchanged.'
        if words in ('repeat','repeat last','say that again','finish that','what did i miss','last check','7','seven'):
            if not self.history:return self.opening()
            last=self.history[-1]
            answer='yes' if last['answer'] else 'no'
            return f"Last check: {last['value']}, {answer}. From {last['before']} to {last['after']} possibilities. No check spent. "+self.summary()
        if words in ('2','two','report','audit report','suggest check'):
            return self.opening()
        if words in ('3','three','confirm','confirm repair'):
            if not self.repair():return 'Cannot confirm while the evidence is ambiguous. '+self.summary()
            self.status='verified'
            r=self.repair()
            return f"Repair verified: {r['before']} becomes {r['after']}. All remaining evidence agrees. No switch moved."
        trial=re.fullmatch(r'(?:preview|what if i check|simulate) (?:the )?(\w+)',words)
        if trial or words in ('why','why that check','4','four'):
            best=self.best()
            if not best:return self.summary()
            v=trial[1] if trial else best['value']
            plan=self.previews().get(v)
            if not plan:return 'No useful split there. No check spent. '+self.summary()
            if plan['safe']:verdict='Within budget.'
            elif self.previews()[best['value']]['safe']:verdict='Risk of running out. Try '+best['value']+'.'
            else:verdict='No guaranteed solution left. Ask for a new audit or continue.'
            return (f"Preview only. {v}: yes leaves {plan['yes']}, no leaves {plan['no']}. "
                    f"At worst, {plan['needed']} checks including this one. {verdict} No check spent.")
        if words in ('1','one','best check','check best'):
            best=self.best()
            if not best:return self.summary()
            v=best['value']
        else:
            m=re.fullmatch(r'(?:check|verify|is it) (?:(sound|place|track) )?(?:the )?(\w+)',words)
            if not m or m[2] not in VALUE_FIELD or (m[1] and FIELDS[VALUE_FIELD[m[2]]]!=m[1]):
                return 'Name an archive check or ask for the best check. '+self.summary()
            v=m[2]
        if len(self.history)>=LIMIT or self.repair():return self.summary()
        i=VALUE_FIELD[v]
        yes=sum(c[i]==v for c in self.candidates)
        if yes in (0,len(self.candidates)):return 'That is already settled by the evidence. '+self.summary()
        before=len(self.candidates)
        answer=self.truth[i]==v
        self.candidates=[c for c in self.candidates if (c[i]==v)==answer]
        self.history.append({'field':FIELDS[i],'value':v,'answer':answer,'before':before,'after':len(self.candidates)})
        hint=' Press seven to hear that again.' if len(self.history)==1 else ''
        return f"Archive: {v}, {'yes' if answer else 'no'}."+hint+' '+self.summary()
