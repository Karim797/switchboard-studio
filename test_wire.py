from fastapi.testclient import TestClient
from unittest import TestCase
from unittest.mock import patch
from itertools import permutations
import app,wire
from memory import encode,decode
from test_memory import PhoneTests as _Phone
dial=_Phone.dial
del _Phone


class ReturnTests(TestCase):
    def test_all_codes(self):
        for i in range(108*wire.SIZE):
            body=f"{wire.OFFSET+i:05d}0499"
            code=body+str(sum(map(int,body))%10)
            self.assertEqual(encode(decode(code)),code)

    def test_all_melodies_and_orders(self):
        for tune in wire.TUNES:
            for order in permutations("123"):
                g=decode("0305804000")
                g.advance("wire")
                for digit in tune:
                    g.advance(digit)
                    g=decode(encode(g))
                self.assertEqual(wire.view(g)["score"],[None]*3)
                for digit in order:
                    g.advance(digit)
                    g=decode(encode(g))
                self.assertEqual(wire.chapter(g),"answer")
                for digit in tune[::-1]:
                    g.advance(digit)
                    g=decode(encode(g))
                self.assertEqual(g.ending,wire.DAWN)

    @patch.object(app,"base","https://example.test")
    @patch.object(app,"auth","offline-test")
    def test_two_calls(self):
        self.client=TestClient(app.app)
        def restore(s,code):
            for d in "#"+code:
                s.send_json(dict(type="dtmf",digit=d))
                if d=="#":s.receive_json()
            return s.receive_json()["token"]
        with dial(self,"anonymous")[1] as s:
            restore(s,"0305804000")
            for word in ["four","low","high","middle","save"]:
                s.send_json(dict(type="prompt",voicePrompt=word,last=True))
                token=s.receive_json()["token"]
            code="".join(c for c in token if c.isdigit())
        with dial(self,"anonymous")[1] as s:
            self.assertIn("fourth line",restore(s,code))
            for d in "321231":
                s.send_json(dict(type="dtmf",digit=d))
                token=s.receive_json()["token"]
            self.assertIn("Twelve oh two",token)

    def test_cross_exam(self):
        from story import crosscheck,Story,LINES
        game=Story()
        self.assertIn("Call Ellis",crosscheck(game,"Where is the bell?"))
        game.advance("carriage")
        self.assertIn("Rewind",crosscheck(game,"Where is the bell?"))
        game.advance("rewind")
        for line in LINES[1:]:
            game.advance(line)
            game.advance("rewind")
        before=encode(game)
        self.assertIn(game.landmarks[1],crosscheck(game,"Where is the bell?"))
        for i,p in enumerate(("pier","mill","orchard")):
            self.assertIn(game.routes[i],crosscheck(game,f"Which track serves the {p}?"))
            self.assertTrue(crosscheck(game,f"Is the {p} on {game.routes[i]}?").startswith("Yes"))
        self.assertEqual(before,encode(game))
