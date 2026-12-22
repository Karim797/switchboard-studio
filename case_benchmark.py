"""Compare the original scan to the testimony index on every reachable clue set."""
import time,statistics,itertools
from dispatch import CASES19,consistent19
def scan(clues):
 return [facts for testimony,facts in CASES19 if all(testimony.get(k)==v for k,v in clues.items())]
samples=[dict(sub) for facts,_ in CASES19 for count in range(4) for sub in itertools.combinations(facts.items(),count)]
if __name__=='__main__':
 assert len(samples)==864 and all(scan(s)==consistent19(s) for s in samples)
 times={fn:[] for fn in (scan,consistent19)}
 for i in range(8):
  for fn in list(times)[::(-1)**i]:
   start=time.perf_counter_ns()
   for s in samples:fn(s)
   times[fn].append((time.perf_counter_ns()-start)/1e6)
 print('864 lookups per batch, median of 8 batches (ms), scan and indexed:',*[round(statistics.median(t),3) for t in times.values()])
