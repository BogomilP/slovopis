#!/usr/bin/env python3
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from lexmean import index, meaning

class TestReverseMeaning(unittest.TestCase):
 def test_scope_and_integrity(self):
  I=index(); self.assertEqual(len(I['d']),35280); self.assertEqual(len(I['p']),24944)
  self.assertEqual(len(I['b']),13697); self.assertEqual(len(I['a']),161)
  self.assertTrue(all(0<=i<len(I['d']) for posting in I['p'].values() for i in posting))
 def test_ranked_search(self):
  queries=[('person who repairs leaking pipes','водопроводчик'),('човек който поправя тръби','водопроводчик'),('something that keeps you dry in rain','чадър'),('предмет който пази от дъжда','чадър'),('mark my place in a book','книгоразделител'),('отбелязва страница в книга','книгоразделител'),('heavy snow with strong winds','виелица'),('снежна буря','виелица'),('someone who keeps financial records','счетоводител'),('човек който води счетоводството','счетоводител'),('a red insect with black spots','калинка'),('червено насекомо с черни точки','калинка'),('land surrounded by water','остров'),('суша заобиколена от вода','остров'),('a person who does not speak much','мълчалив'),('the opposite of hot','студен')]
  for query,word in queries:
   with self.subTest(query=query):
    r=meaning(query,3);self.assertEqual(r['results'][0]['headword'],word);self.assertEqual(r['results'][0]['rank'],1)
    self.assertFalse(r['results'][0]['provenance']['official_beron']); self.assertEqual(r['results'][0]['provenance']['license'],'CC BY-SA 4.0')
    self.assertIn('query_group_coverage',r['results'][0]);self.assertEqual(r['status'],'candidate_matches');self.assertLessEqual(len(r['results']),3)
 def test_generic_not_predefined(self):
  r=meaning('a narrow strip of land connecting two larger pieces of land',3)
  self.assertFalse(r['concept_bridges']);self.assertEqual(r['results'][0]['headword'],'провлак')
 def test_unknown(self):
  self.assertEqual(meaning('asdfqzxw')['status'],'no_match');self.assertEqual(meaning('asdfqzxw')['results'],[])
 def test_limits(self):
  for q,n in [('a'*501,1),('cat',0),('cat',31)]:
   with self.assertRaises(ValueError):meaning(q,n)

if __name__=='__main__':unittest.main(verbosity=2)
