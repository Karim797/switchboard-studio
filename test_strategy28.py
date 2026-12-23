"""Compare every possible preview with an independent exhaustive decision tree."""
from itertools import product
import unittest
from audit_signal import SignalAudit,VALUES

rows=list(product(*VALUES))
def choices(pool):
    for i,group in enumerate(VALUES):
        for value in group:
            yes=[r for r in pool if r[i]==value]
            if 0<len(yes)<len(pool):
                yield value,yes,[r for r in pool if r[i]!=value]

def possible(pool,left):
    if len(pool)==1:return True
    if len(pool)>2**left:return False
    return any(possible(y,left-1) and possible(n,left-1) for _,y,n in choices(pool))

class Strategy(unittest.TestCase):
    def test_reachable_states(self):
        checked=0
        for claim in rows:
            pool=[r for r in rows if sum(x!=y for x,y in zip(r,claim))==1]
            todo=[(pool,())]
            while todo:
                worlds,path=todo.pop()
                if len(path)==3:continue
                a=SignalAudit(worlds[0],claim)
                for v in path:a.respond('check '+v)
                self.assertEqual(set(a.candidates),set(worlds))
                options=a.previews()
                for v,y,n in choices(worlds):
                    cost=1
                    while not (possible(y,cost-1) and possible(n,cost-1)):cost+=1
                    self.assertEqual(options[v],dict(yes=len(y),no=len(n),needed=cost,safe=cost<=3-len(path)))
                    checked+=1
                    for branch in (y,n):
                        if len(branch)>1:todo.append((branch,path+(v,)))
        print('Independent preview checks',checked)
