from unittest import TestCase
from unittest.mock import patch
from knock import *
from fastapi.testclient import TestClient
from twilio.request_validator import RequestValidator
from xml.etree import ElementTree as ET
import app

class RhythmTests(TestCase):
 def test_recognition(self):
  rng=random.Random(42)
  for p in PATTERNS:
   for tempo in (.16,.24,.32,.48,.62):
    for _ in range(20):
     times=[0]
     for c in p:times.append(times[-1]+tempo*rng.uniform(.9,1.1)*(1 if c=='s' else 2))
     self.assertEqual(quantize(times),p)
  self.assertIsNone(quantize([0,.2,.4,.6,.8]))
 def test_five_taps_are_not_a_guess(self):
  for pattern in PATTERNS:
   k=Knock();k.answer('secret knock')
   moments=[0]
   for c in pattern:moments.append(moments[-1]+(.2 if c=='s' else .45))
   with patch('knock.time',side_effect=None) as timer:
    timer.monotonic.side_effect=moments
    for _ in range(5):reply=k.answer('1')
   self.assertEqual((k.turns,k.mode,k.pattern,len(reply[2])),(0,'choose',pattern,4))
   self.assertEqual(k.answer('not number one')[2],[])
   self.assertEqual(k.answer('repeat')[2],reply[2])
   k.answer('I choose window '+['one','two','three'][k.lines.index(pattern)]+' please.')
   self.assertEqual(k.mode,'won')
 def test_media(self):
  c=TestClient(app.app)
  for p in PATTERNS:
   for pitch in [0,1]:
    res=c.get('/knocks/'+p+'/'+str(pitch)+'.wav')
    self.assertEqual(res.status_code,200)
    with wave.open(io.BytesIO(res.content)) as w:
     self.assertEqual(w.getframerate(),8000)
     self.assertEqual(w.getnframes(),8*(offsets(p,pitch)[-1]+230))
  self.assertEqual(c.get('/knocks/aaaa/0.wav').status_code,404)
 def test_branches(self):
  for p in PATTERNS:
   k=Knock();k.answer('secret knock')
   _,_,sounds=k.answer(' '.join('short' if c=='s' else 'long' for c in p))
   self.assertEqual(len(set(k.lines)),3)
   self.assertEqual(k.answer('7')[2],sounds)
   j=k.lines.index(p)
   k.answer(str((j+1)%3+1));self.assertEqual(k.mode,'choose')
   k.answer(str(j+1));self.assertEqual(k.mode,'won')
 @patch.object(app,'base','https://example.test')
 @patch.object(app,'auth','test')
 @patch.object(app,'FIRST_HELP_SECONDS',.04)
 def test_relay(self):
  with TestClient(app.app) as client:
   data={'CallSid':'CA123'}
   sig=RequestValidator(app.auth).compute_signature(app.base+'/voice',data)
   resp=client.post('/voice',data=data,headers={'X-Twilio-Signature':sig})
   path=ET.fromstring(resp.content).find('Connect/ConversationRelay').get('url').removeprefix('wss://example.test')
   with client.websocket_connect(path) as ws:
    self.assertIn('Press one',ws.receive_json()['token'])
    for cmd in ['secret knock']:
     ws.send_json(dict(type='prompt',voicePrompt=cmd,last=True))
     self.assertEqual(ws.receive_json()['type'],'text')
    with patch('knock.time') as timer:
     timer.monotonic.side_effect=[0,.2,.4,.9,1.1]
     for _ in range(5):ws.send_json(dict(type='dtmf',digit='1'))
     self.assertIn('Three windows',ws.receive_json()['token'])
    patterns=[]
    for n in range(4):
     self.assertEqual(ws.receive_json()['type'],'text')
     r=ws.receive_json()
     self.assertEqual(r['type'],'play')
     patterns.append(r['source'].split('/')[-2])
    ws.send_json(dict(type='dtmf',digit=str(patterns.index(patterns[0],1))))
    self.assertIn('home',ws.receive_json()['token'])
