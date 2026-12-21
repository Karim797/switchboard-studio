from unittest import TestCase
from unittest.mock import patch
import app
from fastapi.testclient import TestClient
class SessionExit(TestCase):
 def test_expiry_is_observable(self):
  with patch.object(app,'SESSION_SECONDS',.08), TestClient(app.app) as client:
   with client.websocket_connect('/practice') as ws:
    self.assertIn('ticket',ws.receive_json())
    msg=ws.receive()
    self.assertEqual((msg['type'],msg['code']),('websocket.close',1001))
 def test_partial_and_interrupted_choices(self):
  with TestClient(app.app) as client,client.websocket_connect('/practice') as ws:
   opening=ws.receive_json()
   for text in ('May','restart','twin lines'):
    ws.send_json({'type':'prompt','last':False,'voicePrompt':text})
   ws.send_json({'type':'interrupt','utteranceUntilInterrupt':'Blackwater'})
   ws.send_json({'type':'prompt','last':True,'voicePrompt':'finish that'})
   self.assertEqual(ws.receive_json()['ticket'],opening['ticket'])
 def test_phone_unconfigured(self):
  with patch.object(app,'auth',''),TestClient(app.app) as client:
   self.assertEqual(client.get('/health').status_code,200)
   self.assertEqual(client.post('/voice').status_code,503)
