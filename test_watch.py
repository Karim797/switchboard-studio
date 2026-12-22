import unittest
from dispatch import *
from itertools import product
class Pin(unittest.TestCase):
 def test_claims(self):
  self.assertEqual(pin20('Pin the bell at the mill on red'),('bell','mill','red'))
  self.assertFalse(pin20('pin red or blue'))
  for facts,real in CASES19:
   for guess in product(SOUNDS,PLACES,COLORS):
    w=watch20(facts,guess)
    self.assertEqual(w['changes'],sum(x!=y for x,y in zip(real,guess)))
    self.assertEqual(bool(w['failures']),real!=guess)
    self.assertEqual(w['state']=='Proven',real==guess)
 def test_voice(self):
  from fastapi.testclient import TestClient
  import app
  with TestClient(app.app) as client,client.websocket_connect('/practice') as ws:
   first=ws.receive_json()
   def say(x):
    ws.send_json(dict(type='prompt',voicePrompt=x,last=True))
    return ws.receive_json()
   w=say('Pin bell, mill, red')
   self.assertEqual(w['watch']['matches'],4)
   self.assertEqual(w['ticket'],first['ticket'])
   self.assertEqual(say('change place to pier')['watch']['chain'],['bell','pier','red'])
   self.assertEqual(say('change track to green or blue')['watch']['chain'],['bell','pier','red'])
   self.assertEqual(say('undo edit')['watch']['chain'],['bell','mill','red'])
   self.assertEqual(say('undo edit')['ticket'],first['ticket'])
   for who in ('May','Ellis','Iris'):
    say(who);final=say('rewind')
   self.assertEqual(len(final['clues']),3)
   self.assertIn(final['watch']['state'],('Proven','Contradicted'))
   self.assertEqual(say('my prediction')['ticket'],final['ticket'])
   self.assertIsNone(say('clear theory')['watch'])
 def test_interviews(self):
  for facts,real in CASES19:
   g=Story()
   for i,name in enumerate(('may','ellis','iris')):
    q='challenge '+name
    g.clues={}
    self.assertEqual(question21(g,real,q)[1],'')
    g.clues={LINES[i]:facts[LINES[i]]}
    for value in (SOUNDS,PLACES,COLORS)[i]:
     guess=list(real);guess[i]=value
     text,line=question21(g,guess,q)
     self.assertEqual(line,LINES[i])
     self.assertIn(real[i],text)
     self.assertEqual('link holds' in text,real[i]==value)
 def test_pending_interview(self):
  from fastapi.testclient import TestClient
  import app
  with TestClient(app.app) as client,client.websocket_connect('/practice') as ws:
   ws.receive_json()
   def say(x):
    ws.send_json(dict(type='prompt',voicePrompt=x,last=True));return ws.receive_json()
   say('pin bell mill red')
   for n in ('May','Ellis','Iris'):say(n);say('rewind')
   before=say('red I mean blue')
   after=say('challenge Ellis')
   self.assertEqual(after['proposed'],'blue')
   self.assertEqual(before['ticket'],after['ticket'])
   self.assertEqual(after['speaker'],'Ellis')

class EditTests(unittest.TestCase):
 def test_single_slot(self):
  for row in product(SOUNDS,PLACES,COLORS):
   for i,(name,group) in enumerate(zip(('sound','place','track'),(SOUNDS,PLACES,COLORS))):
    for value in group:
     expected=list(row);expected[i]=value
     self.assertEqual(revision22(row,'change the '+name+' to '+value),tuple(expected))
     self.assertEqual(revision22(row,'change '+name+' to '+value+' or red'),())
