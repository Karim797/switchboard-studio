import unittest
from fastapi.testclient import TestClient
import app

class Opening(unittest.TestCase):
    def test_cold_open(self):
        with TestClient(app.app) as client, client.websocket_connect('/practice') as ws:
            ws.receive_json()
            def say(text):
                ws.send_json(dict(type='prompt',voicePrompt=text,last=True))
                return ws.receive_json()
            say('Play case Scarlet Garden')
            self.assertIn('I hear a bell.', say('May')['reply'])
            for word in ('rewind','Ellis','rewind','Iris','rewind'):
                held=say(word)
            for answer in ('Drum.', 'The drum', "It's the drum!", 'Sound'):
                with self.subTest(answer=answer):
                    q=say('spot the lie')
                    self.assertTrue(q['reply'].startswith('One word is false. drum, pier, green.'))
                    for wrong in ('pier','green','drum or green','not drum','bell'):
                        retry=say(wrong)
                        self.assertEqual(retry['quiz'],q['quiz'])
                        self.assertEqual(retry['ticket'],held['ticket'])
                    result=say(answer)
                    self.assertEqual(result['ticket'],held['ticket'])
                    self.assertEqual(result['phase'],'route')
                    self.assertIsNone(result['quiz'])
                    self.assertIn('May gives us bell',result['reply'])
