"""Read-only synthetic checks with no phone, provider key or chargeable call."""
from websockets.sync.client import connect
from websockets.exceptions import InvalidStatus
from urllib.request import urlopen
import json
import unittest

BASE = "https://voice-rc30-production.up.railway.app"
WSS = BASE.replace("https:", "wss:")

class Public(unittest.TestCase):
    def test_health(self):
        with urlopen(BASE+"/health",timeout=30) as response:
            self.assertEqual(json.load(response)["status"],"ok")

    def test_practice(self):
        with connect(WSS+"/practice",origin=BASE,open_timeout=25) as ws:
            first=json.loads(ws.recv(timeout=20))["reply"]
            ws.send(json.dumps(dict(type="prompt",voicePrompt="help",last=True)))
            second=json.loads(ws.recv(timeout=20))["reply"]
            self.assertTrue(first and second)
            self.assertNotEqual(first,second)

    def test_other_origin(self):
        with self.assertRaises(InvalidStatus) as exc:
            with connect(WSS+"/practice",origin="https://example.invalid",open_timeout=25):
                self.fail("Unexpected cross-origin session")
        self.assertEqual(exc.exception.response.status_code,403)

if __name__=="__main__":
    unittest.main()
