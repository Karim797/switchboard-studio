from dispatch import *
import unittest
class Proof(unittest.TestCase):
 def test_evidence(self):
  for facts,chain in CASES19:
   for mask in range(8):
    clues={k:facts[k] for i,k in enumerate(LINES) if mask>>i&1}
    rows=consistent19(clues)
    self.assertEqual(len(rows),(1 if mask&1 else 3)*(1 if mask&2 else 6)*(1 if mask&4 else 6))
    self.assertIn(chain,rows)
    g=Story();g.clues=clues
    for c in COLORS:
     msg=deduction19(g,'could it be '+c)
     self.assertTrue(msg.startswith(('Proven.' if chain[2]==c else 'Ruled out.') if mask==7 else 'Possible,'))
    self.assertEqual(g.clues,clues)
 def test_joint(self):
  g=Story();g.clues={'tower':g.evidence()['tower']}
  self.assertIn('Ruled out',deduction19(g,'could it be whistle at '+g.landmarks[1]))
  self.assertIn('one positive',deduction19(g,'could it be red or blue'))
