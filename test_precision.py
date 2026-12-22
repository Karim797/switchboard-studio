import unittest
from fastapi.testclient import TestClient
import app
from memory import encode
from story import Story,LINES,COLORS,SOUNDS
from dispatch import daily
from datetime import date,timedelta
class Precision(unittest.TestCase):
 def test_batched_taps(self):
  with TestClient(app.app) as client,client.websocket_connect('/practice') as ws:
   ws.receive_json()
   ws.send_json(dict(type='prompt',voicePrompt='secret knock',last=True));ws.receive_json()
   for ms in [100,300,900,1100,1700]:
    ws.send_json(dict(type='dtmf',digit='1',tapMs=ms))
    r=ws.receive_json()
   self.assertEqual(r['beat'],'choose')
   self.assertEqual(r['sounds'][0]['marks'],[0,260,780,1040,1560])
 def test_readback_all_layouts(self):
  with TestClient(app.app) as client,client.websocket_connect('/practice') as ws:
   ws.receive_json()
   def say(x):
    ws.send_json(dict(type='prompt',voicePrompt=x,last=True))
    return ws.receive_json()
   seen=set()
   for i in range(108):
    game=daily(date(2026,12,1)+timedelta(days=i))
    for line in LINES:game.advance(line);game.advance('rewind')
    code=encode(game);seen.add(code)
    self.assertEqual(say(code)['phase'],'route')
    color=game.solution
    other=next(c for c in COLORS if c!=color)
    correction=f'{other}, no, I mean {color}.'
    self.assertEqual(say(correction)['ticket'],code)
    self.assertEqual(say('cancel')['ticket'],code)
    self.assertEqual(say('confirm')['ticket'],code)
    self.assertIn('confirm',say(correction)['reply'])
    for q in ['why','compare red and blue','what if green','repeat']:
     held=say(q)
     self.assertEqual(held['ticket'],code)
     self.assertEqual(held['proposed'],color)
    r=say('confirm');self.assertEqual(r['phase'],'echo')
    sound=SOUNDS[game.target];wrong=next(x for x in SOUNDS if x!=sound)
    self.assertEqual(say(wrong+' make that '+sound)['ticket'],r['ticket'])
    self.assertEqual(say('are you sure?')['proposed'],sound)
    end=say('yes');self.assertTrue(end['won']);self.assertEqual(end['mistakes'],0)
   self.assertEqual(len(seen),108)
