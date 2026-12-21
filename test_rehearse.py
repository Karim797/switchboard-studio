from itertools import permutations,product
from fastapi.testclient import TestClient
from app import app
from dispatch import rehearsed_route, Story, SOUNDS, PLACES, COLORS, LINES
from memory import encode
import unittest

class RouteTest(unittest.TestCase):
    def test_all(self):
        for routes,places,i,mask,c in product(permutations(COLORS),permutations(PLACES),range(3),range(8),COLORS):
            g=Story(routes=list(routes),landmarks=list(places),target=i)
            g.clues={line:g.evidence()[line] for j,line in enumerate(LINES) if mask & 1<<j}
            ticket=encode(g)
            r=rehearsed_route(g,'what if we take '+c)
            self.assertEqual(encode(g),ticket)
            self.assertEqual('matches' in r,mask==7 and g.solution==c)
            if mask!=7:self.assertFalse(any(v in r for v in SOUNDS+PLACES))
    def test_practice(self):
        with TestClient(app).websocket_connect('/practice') as ws:
            ws.receive_json()
            for word in ['1','0','2','0','3','0','what if red or blue','what if we take red']:
                ws.send_json(dict(type='prompt',voicePrompt=word,last=True))
                data=ws.receive_json()
                if word=='0':ticket=data['ticket']
                if word.startswith('what'):
                    self.assertEqual(ticket,data['ticket'])
                    self.assertEqual(data['phase'],'route')
            self.assertIn('No switch moved',data['reply'])
