import unittest
from itertools import permutations,product
from story import Story, COLORS, SOUNDS, PLACES, LINES, casebook
from memory import encode,decode
from fastapi.testclient import TestClient
from app import app

class SpokenNotes(unittest.TestCase):
    def test_no_spoilers(self):
        for routes,features,target,mask in product(permutations(COLORS),permutations(PLACES),range(3),range(8)):
            game=Story(routes=list(routes),landmarks=list(features),target=target)
            game.clues={line:game.evidence()[line] for i,line in enumerate(LINES) if mask & 1<<i}
            before=encode(game)
            text=casebook(decode(before),'my notes')
            self.assertEqual(SOUNDS[target] in text,bool(mask&1))
            self.assertEqual(features[target] in text,mask&3==3)
            self.assertEqual(casebook(game,'slowly choose red'),None)
            self.assertEqual(encode(game),before)

    def test_read_notes(self):
        with TestClient(app).websocket_connect('/practice') as ws:
            ws.receive_json()
            for cmd in ['1','read my notes','slow down']:
                ws.send_json({'type':'prompt','voicePrompt':cmd,'last':True})
                data=ws.receive_json()
                if cmd=='1':ticket=data['ticket']
                else:
                    self.assertEqual(ticket,data['ticket'])
                    self.assertIn('May heard',data['reply'])
