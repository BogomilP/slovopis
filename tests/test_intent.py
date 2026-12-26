from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from intent import ask
class TestIntent(unittest.TestCase):
 def test_expected_topics(self):
  for q,id in [('when do I put the long version of the article on a masculine noun','article'),('пълната форма на думата след глагол','predicate'),('punctuation when someone speaks','turn'),('how to write compound expressions','map-09')]:
   with self.subTest(q=q):
    first=ask(q)['results'][0];self.assertEqual(id,first['id']);self.assertTrue(first['why']);self.assertTrue(first['url'].startswith('https://'))
 def test_unknown(self):self.assertEqual(ask('quasars neutrinos')['results'],[])
 def test_constraints(self):self.assertEqual(ask('')['results'],[]);self.assertLessEqual(len(ask('съюз')['results']),5)
if __name__=='__main__':unittest.main()
