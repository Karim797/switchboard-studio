from datetime import date,timedelta
from unittest import TestCase
from dispatch import daily,nudge,theory,resume_text
from memory import encode
from story import LINES,SOUNDS
from app import app
from fastapi.testclient import TestClient

class Daily(TestCase):
    def test_calendar(self):
        self.assertEqual(len({encode(daily(date(2027,1,1)+timedelta(i))) for i in range(108)}),108)
    def test_theories(self):
        for i in range(108):
            g=daily(date(2027,1,1)+timedelta(i))
            sentence=f'my theory is {SOUNDS[g.target]} at the {g.landmarks[g.target]} means {g.solution}'
            for l in LINES:
                self.assertIn('still need',theory(g,sentence))
                g.advance(l);g.advance('rewind')
            before=encode(g)
            self.assertIn('agree',theory(g,sentence))
            self.assertEqual(len(set(nudge(g,n) for n in [1,2,3])),3)
            self.assertEqual(before,encode(g))
    def test_interrupt(self):
        self.assertEqual(resume_text('One. Two. Three.','One. Tw'),'Two. Three.')
        self.assertEqual(resume_text('One. Two.','Fake'),'One. Two.')
        with TestClient(app).websocket_connect('/practice') as ws:
            ws.receive_json()
            def ask(text):
                ws.send_json(dict(type='prompt',voicePrompt=text,last=True))
                return ws.receive_json()
            self.assertIn('UTC',ask('daily mystery')['reply'])
            a=ask('1')
            ws.send_json(dict(type='interrupt',utteranceUntilInterrupt=a['reply'].partition('. ')[0]+'. '))
            b=ask('finish that')
            self.assertEqual(a['ticket'],b['ticket'])
            self.assertEqual(a['speaker'],b['speaker'])
            self.assertNotEqual(a['reply'],b['reply'])
            self.assertIn('save first',ask('daily mystery')['reply'])
