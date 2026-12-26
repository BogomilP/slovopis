"""Formatting scope coverage and stable parent/child source retrieval."""
from pathlib import Path
import json,sys,subprocess,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from intent import ask
class TestFormatting(unittest.TestCase):
 def test_formatting_scope(self):
  scope=json.loads((ROOT/'references/FORMATTING-COVERAGE.json').read_text(encoding='utf-8'));cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))
  self.assertEqual(len(cards),576);self.assertEqual(len(set(x['id'] for x in cards)),576)
  self.assertEqual(len(scope['directly_linked_pages']),30);self.assertEqual(len(scope['additional_child_pages']),5)
  self.assertEqual(scope['sections']['3080']['count'],73);self.assertEqual(scope['sections']['3080']['card_ids'][0],'formatting-map')
  self.assertTrue(all(x['count']>0 for x in scope['sections'].values()))
  cli=ROOT/'scripts/bgref.py'
  for query in ('3080','https://beron.mon.bg/rechnik/3080'):
   data=json.loads(subprocess.check_output([sys.executable,'-B',str(cli),'section',query]))
   self.assertEqual([x['id'] for x in data],scope['sections']['3080']['card_ids'])
 def test_topics_current(self):
  t=json.loads((ROOT/'references/TOPICS.json').read_text(encoding='utf-8'));self.assertGreaterEqual(len(t),25);self.assertTrue(any(x['url'].endswith('/3080') and '73' in x['coverage'] for x in t));self.assertFalse(any(x['url'].endswith('/3608') and 'online pointer' in x['coverage'] for x in t))
 def test_formatting_queries(self):
  for q,source in [('how to format a Bulgarian text','3080'),('what to do with an epigraph','3125'),('накрая на цитат и въпросителна','3647'),('when I omit part of a quotation','3401')]:
   with self.subTest(q=q):self.assertIn(source,[r['url'].rsplit('/',1)[1] for r in ask(q)['results'][:3]])
if __name__=='__main__':unittest.main()
