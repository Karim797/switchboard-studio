from checkpoints import Checkpoints
from tempfile import TemporaryDirectory
import time,unittest
from unittest.mock import patch
import app
from story import Story
from memory import encode
class Persistence(unittest.TestCase):
 def test_reopen_and_forget(self):
  with TemporaryDirectory() as folder:
   path=folder+'/checkpoints.db'
   store=Checkpoints(path)
   with patch.object(app,'calls',store):
    g=Story();g.advance('tower');app.remember(b'key',g)
   store.db.close()
   reopened=Checkpoints(path)
   with patch.object(app,'calls',reopened):
    self.assertEqual(encode(app.recall(b'key',time.monotonic())),encode(g))
    self.assertIsNone(app.recall(b'other',time.monotonic()))
    reopened.forget(b'key')
    self.assertIsNone(app.recall(b'key',time.monotonic()))
   reopened.db.close()
 def test_cap_and_purge(self):
  db=Checkpoints(':memory:',limit=2)
  for key in [b'a',b'b',b'c']:db.put(key,'abc',60)
  self.assertIsNone(db.get(b'a',time.time()))
  self.assertEqual(db.get(b'b',time.time()),'abc')
  self.assertIsNone(db.get(b'b',time.time()+70))
  db.db.close()
