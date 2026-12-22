import unittest
from dispatch import FIRST23,LAST23,case_name,open_case,Story
from fastapi.testclient import TestClient
import app
class CaseTests(unittest.TestCase):
 def test_all_names(self):
  seen=set()
  for first in FIRST23:
   for last in LAST23:
    name=first+' '+last
    g=open_case(name)
    self.assertEqual(case_name(g),name)
    seen.add((tuple(g.routes),tuple(g.landmarks),g.target))
    self.assertFalse(g.clues or g.mistakes or g.won)
  self.assertEqual(len(seen),108)
 def test_replay(self):
  with TestClient(app.app) as c,c.websocket_connect('/practice') as ws:
   ws.receive_json()
   def say(s):
    ws.send_json(dict(type='prompt',voicePrompt=s,last=True))
    return ws.receive_json()
   self.assertIn('silver moon',say('play case silver moon')['reply'])
   heard=say('May')
   self.assertEqual(heard['challenge'],'silver moon')
   for cmd in ['share case','play case broken','play case amber star']:
    self.assertEqual(say(cmd)['ticket'],heard['ticket'])
   self.assertFalse(say('start case silver moon')['clues'])
   self.assertEqual(say('May')['clues'],heard['clues'])

class LieTests(unittest.TestCase):
 def test_all(self):
  from dispatch import CASES19,false_signal,LINES
  for evidence,truth in CASES19:
   q=false_signal(evidence)
   self.assertEqual(sum(a!=b for a,b in zip(q['claim'].split(', '),truth)),1)
   self.assertEqual(q['real'],truth[['sound','place','track'].index(q['field'])])
   for missing in LINES:
    self.assertIsNone(false_signal({k:v for k,v in evidence.items() if k!=missing}))
