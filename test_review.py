import asyncio
import unittest
import check_intents
from story import Story, interpret, LINES, SOUNDS
from memory import encode, decode

class Review(unittest.TestCase):
    def test_regression(self):
        self.assertFalse(asyncio.run(check_intents.run()))

    def test_memory_across_ticket(self):
        g=Story()
        g.advance("tower")
        g.advance("rewind")
        g=decode(encode(g))
        self.assertIn("Ellis",g.advance(*asyncio.run(interpret("Do you remember me?",g.phase))))
        self.assertNotIn("Iris",g.last)

    def test_echo_cannot_mistake_a_person_for_a_sound(self):
        for target in range(3):
            g=Story(target=target)
            for line in LINES:
                g.advance(line)
                g.advance("rewind")
            g.advance(g.solution)
            for words in ["Please call May","Is it the bell?","Rewind","Can you hear the drum?", "Connect Iris", "Don't leave her", "go back to Ada"]:
                ticket=encode(g)
                g.advance(*asyncio.run(interpret(words,g.phase)))
                self.assertEqual(ticket,encode(g))
            g.advance(*asyncio.run(interpret("May heard a "+SOUNDS[target],g.phase)))
            self.assertEqual(g.ending,"The thirteenth chime")
