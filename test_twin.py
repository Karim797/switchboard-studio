import unittest
from datetime import date,timedelta
from dispatch import daily
from twin import Pair,rooms
from story import SOUNDS,COLORS,PLACES
class TwinTests(unittest.TestCase):
 def test_all_layouts(self):
  for i in range(108):
   a,b,c=Pair(),Pair(),Pair()
   a.command('twin lines')
   r=a.room
   g=r['story']=daily(date(2027,1,1)+timedelta(i))
   b.command('join line')
   for d in r['code']:b.command(d)
   c.command('join line')
   self.assertIn('unavailable',c.command(r['code'])[0])
   b.command('1')
   self.assertEqual(r['stage'],0)
   self.assertIn('bounced',a.command(SOUNDS[(g.target+1)%3])[0])
   a.command(SOUNDS[g.target])
   self.assertEqual(b.view()[1],'tower')
   b.command(str(1+PLACES.index(g.landmarks[g.target])))
   self.assertEqual(a.view()[1],'ledger')
   a.command(g.solution)
   self.assertIn('home',b.view()[0])
   a.close()
   self.assertFalse(b.live())
   self.assertNotIn(r['code'],rooms)
 def test_expiring(self):
  a=Pair();a.command('twin lines');a.room['until']=0
  self.assertIn('timed out',a.view()[0])

class RelayPair(unittest.TestCase):
 def test_two_signed_relays(self):
  import re, app
  from unittest.mock import patch
  from xml.etree import ElementTree as ET
  from twilio.request_validator import RequestValidator
  from fastapi.testclient import TestClient
  with patch.object(app,'base','https://example.test'),patch.object(app,'auth','test-key'),TestClient(app.app) as client:
   def line(n):
    data={'CallSid':'CA'+n,'From':'+1000000000'+n}
    sig=RequestValidator(app.auth).compute_signature(app.base+'/voice',data)
    response=client.post('/voice',data=data,headers={'X-Twilio-Signature':sig})
    url=ET.fromstring(response.content).find('Connect/ConversationRelay').get('url')
    return client.websocket_connect(url.removeprefix('wss://example.test'))
   def speak(socket,msg):
    socket.send_json(dict(type='prompt',voicePrompt=msg,last=True))
   def hear(socket):return socket.receive_json()['token']
   with line('1') as a,line('2') as b:
    speak(a,'twin lines')
    code=''.join(re.findall('[0-9]',hear(a).split('.')[0]))
    self.assertEqual(len(code),6)
    speak(b,'join line')
    self.assertIn('six digits',hear(b))
    for digit in code:b.send_json(dict(type='dtmf',digit=digit))
    self.assertIn('pending',hear(b))
    sound=re.search(r'hear a (\w+)',hear(a))[1]
    speak(a,sound);self.assertIn('pending',hear(a))
    landmark=re.search(sound+r' at the (\w+)',hear(b))[1]
    speak(b,landmark);self.assertIn('pending',hear(b))
    color=re.search(landmark+r' takes (\w+)',hear(a))[1]
    a.send_json(dict(type='dtmf',digit=str(COLORS.index(color)+1)))
    self.assertEqual(hear(b),hear(a))

class EchoRelay(unittest.TestCase):
 def test_echo_calls(self):
  import app,re
  from unittest.mock import patch
  from fastapi.testclient import TestClient
  with patch.object(app,'base','https://example.test'),TestClient(app.app) as client:
   def line(n):
    app.tickets[n]=(10**12,None,None)
    return client.websocket_connect('/relay/'+n)
   def say(s,x):
    s.send_json(dict(type='prompt',voicePrompt=x,last=True))
    return s.receive_json()['token']
   with line('h') as a,line('g') as b:
    code=''.join(re.findall('[0-9]',say(a,'echo lines').split('.')[0]))
    say(b,'join line')
    self.assertIn('partner',say(b,code))
    self.assertIn('Invent',a.receive_json()['token'])
    self.assertIn('partner',say(a,'short long short long'))
    self.assertIn('Echo',b.receive_json()['token'])
    self.assertEqual(b.receive_json()['source'],'https://example.test/knocks/slsl/0.wav')
    self.assertIn('gap 2',say(b,'short short short long'))
    self.assertEqual(b.receive_json()['type'],'play')
    self.assertIn('Good match',say(b,'short long short long'))
    a.receive_json()
    say(b,'long short short short')
    a.receive_json()
    self.assertTrue(a.receive_json()['source'].endswith('/lsss/0.wav'))
    self.assertIn('Both signals',say(a,'long short short short'))
    self.assertIn('Both signals',b.receive_json()['token'])
