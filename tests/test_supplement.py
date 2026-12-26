"""Open supplemental data, licensing and offline parsing regression."""
from collections import Counter
from pathlib import Path
import hashlib, sys, unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import supplement as s
class TestSupplement(unittest.TestCase):
 def test_counts(self):
  roots,rules=s.spell_data();self.assertEqual(sum(len(x) for x in rules.values()),1626);self.assertEqual(len(roots),78238)
  th=s.thesaurus_data();self.assertEqual(len(th),22889);self.assertEqual(sum(len(v[1]) for v in th.values()),51763)
  self.assertEqual(sum(len(syn) for _,v in th.values() for _,syn in v),208935)
  wn,_=s.wordnet_data();self.assertEqual(len(wn),4959);self.assertEqual(sum(len(x['lemmas']) for x in wn.values()),8936);self.assertEqual(sum(len(x['definitions']) for x in wn.values()),4969)
  self.assertEqual(len(s.freq_data()),50000)
 def test_spelling_and_forms(self):
  self.assertEqual(s.spelling('книга')['results'][0]['kind'],'dictionary-root')
  self.assertEqual(s.spelling('книгите')['results'][0]['root'],'книга')
  self.assertFalse(s.spelling('кллкнига')['results'])
  self.assertIn('книгите',[x['surface'] for x in s.affixes('книга')['results']])
  self.assertTrue(s.spelling('Кни́га')['results'])
 def test_synonyms(self):
  r=s.synonyms('красив')['results'];self.assertIn('хубав',r[0]['synonyms']);self.assertTrue(any(x['kind']=='synset' for x in r));self.assertTrue(s.synonyms('книгите')['results'])
  self.assertFalse(s.synonyms('__нормално_не_съществува__')['results'])
 def test_bulgarian_definition(self):
  r=s.define_bg('сграда за книги')['results'];self.assertIn('библиотека',r[0]['lemmas'])
  self.assertIn('остров',s.define_bg('суша заобиколена от вода')['results'][0]['lemmas'])
  self.assertIn('остров',s.define_bg('остров')['results'][0]['lemmas'])
  self.assertFalse(s.define_bg('zzqxv blttyr')['results'])
 def test_hyphenation(self):
  r=s.hyphenate('литература');self.assertEqual(r['all_breaks'],'ли·те·ра·ту·ра');self.assertTrue(all(2<=x['position']<=len('литература')-2 for x in r['results']))
  self.assertFalse(s.hyphenate('../../etc/passwd')['results'])
 def test_frequency(self):
  r=s.frequency('КНИГА')['results'][0];self.assertEqual((r['rank'],r['observed_tokens']),(1043,19704));self.assertFalse(s.frequency('zzryxx')['results'])
 def test_source_data_clean(self):
  wn=(s.WN/'lemmas-defs.tab').read_text(encoding='utf-8');self.assertNotIn('\tbul:exe\t',wn);self.assertFalse((s.WN/'wn-data-bul.tab').exists())
  self.assertEqual(hashlib.sha256((s.LO/'bg_BG.dic').read_bytes()).hexdigest(),'416f956a6e8f607565113eafc8bd35a4a5720df28c100b20e023845868b963cb')
if __name__=='__main__':unittest.main()
