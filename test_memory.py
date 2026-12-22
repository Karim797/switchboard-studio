import itertools
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from fastapi.testclient import TestClient
from twilio.request_validator import RequestValidator

import app
from memory import encode, decode
from story import Story, CAST, LINES, COLORS, PLACES, SOUNDS


class TicketTests(unittest.TestCase):
    def check_ticket(self, game):
        restored = decode(encode(game))
        self.assertEqual(restored.phase, game.phase)
        self.assertEqual(restored.solution, game.solution)
        self.assertEqual(restored.clues, game.clues)
        self.assertEqual(restored.plugged, game.plugged)
        self.assertEqual(restored.ending, game.ending)
        self.assertEqual(restored.loop, game.loop)
        self.assertEqual(restored.mistakes, game.mistakes)

    def test_every_layout_and_line_order(self):
        for routes, places, target, order in itertools.product(
            itertools.permutations(COLORS), itertools.permutations(PLACES),
            range(3), itertools.permutations(LINES)
        ):
            game = Story(routes=routes, landmarks=places, target=target)
            for line in order:
                game.advance(line)
                self.check_ticket(game)
                game.advance("rewind")
                self.check_ticket(game)
            game.advance(game.solution)
            self.check_ticket(game)
            other = decode(encode(game))
            other.advance("stay")
            self.check_ticket(other)
            game.advance(SOUNDS[target])
            self.check_ticket(game)

    def test_bad_ticket(self):
        for code in ["123", "9999999999", "0000000000", "0000100000"]:
            with self.assertRaises(ValueError):
                decode(code)


@patch.object(app, "base", "https://example.test")
@patch.object(app, "auth", "offline-test")
class PhoneTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app.app)
        app.calls.clear()

    def dial(self, number):
        form = {"From":number}
        signature = RequestValidator(app.auth).compute_signature(app.base + "/voice", form)
        res = self.client.post("/voice", data=form, headers={"X-Twilio-Signature":signature})
        relay = ET.fromstring(res.content).find("Connect/ConversationRelay")
        self.assertEqual(len(relay.findall("Language")), 3)
        self.assertEqual(relay.get("reportInputDuringAgentSpeech"),"any")
        self.assertIn("Scarlet Garden",relay.get("hints"))
        path = relay.get("url").removeprefix("wss://example.test")
        return relay.get("welcomeGreeting"), self.client.websocket_connect(path)

    def test_interruption_and_quiz(self):
        _,session=self.dial("+12025550116")
        with session as ws:
            def say(text):
                ws.send_json(dict(type="prompt",voicePrompt=text,last=True))
                return ws.receive_json()["token"]
            say("play case scarlet garden")
            self.assertIn("three witnesses",say("spot the lie"))
            for digit in "102030":
                ws.send_json(dict(type="dtmf",digit=digit))
                ws.receive_json()
            ws.send_json(dict(type="prompt",voicePrompt="blue",last=False))
            ws.send_json(dict(type="interrupt",utteranceUntilInterrupt="Your handwriting"))
            self.assertIn("drum, pier, green",say("spot the lie"))
            self.assertIn("One word is false",say("green"))
            self.assertIn("matches",say("place"))
            ws.send_json(dict(type="dtmf",digit="1"))
            self.assertIn("May gives us bell",ws.receive_json()["token"])
            self.assertIn("second ticket",say("green"))
            self.assertIn("bell",say("bell").lower())

    def test_compare_by_phone(self):
        _, session = self.dial("+12025550118")
        with session as ws:
            for digit in "102030":
                ws.send_json({"type":"dtmf","digit":digit})
                ws.receive_json()
            def prompt(word):
                ws.send_json({"type":"prompt","voicePrompt":word,"last":True})
                return ws.receive_json()["token"]
            r=prompt("Compare red and blue.")
            self.assertIn("Red passes", r)
            self.assertIn("Blue passes", r)
            self.assertIn("No switch moved", r)
            self.assertIn("Green passes",prompt("Compare blue with green."))

    def test_return_and_isolation(self):
        number = "+12025550115"
        greeting, session = self.dial(number)
        with session as ws:
            for i, line in enumerate(LINES, 1):
                ws.send_json({"type":"dtmf","digit":str(i)})
                msg = ws.receive_json()
                self.assertEqual(msg["lang"], CAST[line][2])
                ws.send_json({"type":"prompt","voicePrompt":"Who are you?", "last":True})
                self.assertIn(CAST[line][0], ws.receive_json()["token"])
                ws.send_json({"type":"dtmf","digit":"0"})
                self.assertEqual(ws.receive_json()["lang"],"en-US")
            ws.send_json({"type":"dtmf","digit":"*"})
            ticket = ''.join(c for c in ws.receive_json()["token"] if c.isdigit())
        self.assertIn("Loop 4", self.dial(number)[0])
        self.assertEqual(greeting, self.dial("+12025550116")[0])
        greeting2, anon = self.dial("anonymous")
        self.assertEqual(greeting, greeting2)
        with anon as ws:
            ws.send_json({"type":"dtmf","digit":"#"})
            ws.receive_json()
            for digit in ticket:
                ws.send_json({"type":"dtmf","digit":digit})
            self.assertIn("Loop 4", ws.receive_json()["token"])
        self.assertEqual(greeting, self.dial("anonymous")[0])
        with self.dial(number)[1] as ws:
            ws.send_json({"type":"dtmf","digit":"9"})
            ws.receive_json()
        self.assertEqual(greeting, self.dial(number)[0])

    def test_expiration(self):
        key = app.caller_key("+12025550115")
        app.remember(key, Story())
        self.assertIsNone(app.recall(key, app.time.monotonic()+86401))

    def test_private_mode(self):
        number='+12025550118'
        greeting,line=self.dial(number)
        with line as sock:
            sock.send_json({'type':'dtmf','digit':'1'})
            sock.receive_json()
            sock.send_json({'type':'prompt','last':True,'voicePrompt':'private mode'})
            self.assertIn('off for this call',sock.receive_json()['token'])
            sock.send_json({'type':'dtmf','digit':'0'})
            sock.receive_json()
        self.assertEqual(self.dial(number)[0],greeting)
