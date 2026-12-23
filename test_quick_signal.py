import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
from fastapi.testclient import TestClient
from twilio.request_validator import RequestValidator
import app

class QuickSignal(unittest.TestCase):
    def test_unchanged_case_on_correct_retry_cancel_and_disconnect(self):
        with TestClient(app.app) as client, client.websocket_connect('/practice') as ws:
            start=ws.receive_json()
            def say(words, digit=False):
                ws.send_json({'type':'dtmf','digit':words} if digit else {'type':'prompt','voicePrompt':words,'last':True})
                return ws.receive_json()
            for stage in ('fresh','pinned','route'):
                if stage=='pinned':
                    say('play case scarlet garden')
                    held=say('pin bell mill green')
                elif stage=='route':
                    for word in ('May','rewind','Ellis','rewind','Iris','rewind'):
                        held=say(word)
                else:held=start
                for answer,digit in [('drum',False),('2',True),('cancel',False),('0',True)]:
                    prompt=say('quick test')
                    self.assertTrue(prompt['quickTest'])
                    self.assertIn('May heard bell',prompt['reply'])
                    for wrong in ('bell','green','not drum','drum or bell','1'):
                        r=say(wrong)
                        self.assertTrue(r['quickTest'])
                        self.assertEqual(r['ticket'],held['ticket'])
                    r=say(answer,digit)
                    self.assertFalse(r['quickTest'])
                    self.assertEqual(r['ticket'],held['ticket'])
                    self.assertEqual(r['watch'],held['watch'])
                    self.assertEqual(r['phase'],held['phase'])
                    self.assertEqual(r['clues'],held['clues'])
                    self.assertEqual(r['mistakes'],held['mistakes'])
                    self.assertEqual(r['quickFeedback'],'correct' if answer in ('drum','2') else 'cancelled')
            self.assertIn('second ticket',say('green')['reply'])
            self.assertEqual(say('bell')['ending'],'The thirteenth chime')

    @patch.object(app,'base','https://example.test')
    @patch.object(app,'auth','offline-test')
    def test_signed_phone_websocket_and_resume(self):
        with TestClient(app.app) as client:
            app.calls.clear()
            def dial():
                form={'From':'+12025550192'}
                sig=RequestValidator(app.auth).compute_signature(app.base+'/voice',form)
                response=client.post('/voice',data=form,headers={'X-Twilio-Signature':sig})
                node=ET.fromstring(response.content).find('Connect/ConversationRelay')
                return node.get('welcomeGreeting'),client.websocket_connect(node.get('url').removeprefix('wss://example.test'))
            greeting,line=dial()
            self.assertIn('quick test',greeting)
            self.assertLessEqual(len(greeting.split()),20)
            with line as ws:
                def say(words):
                    ws.send_json({'type':'prompt','voicePrompt':words,'last':True})
                    return ws.receive_json()['token']
                self.assertIn('Practice signal',say('quick test'))
                ws.send_json({'type':'prompt','last':False,'voicePrompt':'bell'})
                ws.send_json({'type':'interrupt','utteranceUntilInterrupt':'Practice signal.'})
                self.assertIn('You caught me',say('drum'))
                self.assertIn('I hear',say('May'))
                self.assertIn('Practice signal',say('quick test'))
            greeting,line=dial()
            self.assertNotIn('Practice signal',greeting)
            with line as ws:
                ws.send_json({'type':'dtmf','digit':'0'})
                self.assertIn('Blackwater',ws.receive_json()['token'])
                ws.send_json({'type':'prompt','last':True,'voicePrompt':'quick test'})
                self.assertIn('Practice signal',ws.receive_json()['token'])
                ws.send_json({'type':'prompt','last':True,'voicePrompt':'private mode'})
                self.assertIn('off for this call',ws.receive_json()['token'])
            self.assertIsNone(app.recall(app.caller_key('+12025550192'),app.time.monotonic()))
