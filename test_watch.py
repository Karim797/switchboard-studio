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
   for who in ('May','Ellis','Iris'):
    say(who);final=say('rewind')
   self.assertIn(final['watch']['state'],('Proven','Contradicted'))
   self.assertEqual(say('my prediction')['ticket'],final['ticket'])
   self.assertIsNone(say('clear theory')['watch'])
