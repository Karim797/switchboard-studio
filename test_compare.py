from dispatch import *
from memory import encode
from datetime import timedelta
import unittest
class Compare(unittest.TestCase):
 def test_explanations(self):
  for day in range(108):
   g=daily(date(2026,12,1)+timedelta(days=day))
   for line in LINES:
    g.advance(line)
    self.assertFalse(route_board(g))
    self.assertNotIn('passes',compare_tracks(g,'compare red and blue'))
    g.advance('rewind')
   ticket=encode(g)
   for a,b in permutations(COLORS,2):
    reply=compare_tracks(g,f'compare {a} and {b}')
    self.assertIn(g.solution.title()+' matches.' if g.solution in [a,b] else 'Neither matches.',reply)
    self.assertEqual(ticket,encode(g))
   for words in ('compare red and red','compare red and blue or green','compare red'):
    self.assertIn('two different',compare_tracks(g,words))
