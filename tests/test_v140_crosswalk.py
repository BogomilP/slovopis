"""Exact-source navigation without duplicating cards or broad official source contents."""
import hashlib,json,subprocess,sys,unittest
from pathlib import Path
from test_mcp import Client
from historical_corpus import historical_v160
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
IDS={93,479,549,982,996,1017,1122,1126,1133,1137,1549,1574,1619,1623,1635,1729,2398,2404,2647,2823,2830,2846,2957}

def cli(*args):
 return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))

class CrosswalkTests(unittest.TestCase):
 def setUp(self):
  self.source=json.loads((ROOT/'references/BERON-SOURCE-CROSSWALK.json').read_text(encoding='utf-8'))
  self.rows=self.source['rows']
  self.cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))
  self.by_id={x['id']:x for x in self.cards}
 def test_no_reconstruction_and_two_distinct_cards(self):
  from collections import Counter
  self.assertEqual(len(self.rows),23)
  self.assertEqual({r['source_id'] for r in self.rows},IDS)
  self.assertEqual(Counter(x['status'] for x in self.rows),{'related':18,'partial':2,'new_note':3})
  self.assertEqual(len(self.cards),626);old=historical_v160()
  self.assertEqual(hashlib.sha256((json.dumps(old[:576],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),'7ce4a6148203ab9e73d272fa81477d1d816dfff018dcdde069cfd0a3e23c66fb')
  self.assertEqual(hashlib.sha256((ROOT/'references/BERON-SOURCE-CROSSWALK.json').read_bytes()).hexdigest(),'31baa03cd00172fc9875c1b060a36f79b49849f02509029232d2fde039436f05')
  self.assertEqual(hashlib.sha256((json.dumps(old[:574],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),'a795e3aebbf2fa462ccbe115c4b020c0fc64fa176bd6f7a9ad1da6b187d125cc')
  self.assertEqual({x['id'] for x in old[574:576]},{'cap-v140-standalone-heading-table','comp-v140-ni-predicate'})
  for r in self.rows:
   self.assertEqual(r['source_url'],f'https://beron.mon.bg/rechnik/{r["source_id"]}')
   self.assertTrue(set(r['card_ids'])<=self.by_id.keys())
   self.assertEqual(len(r['card_ids']),len(set(r['card_ids'])))
   self.assertIn('Not an official source transcription',r['authority'])
  self.assertEqual(self.source['metadata_observation']['leaf_nodes'],266)
 def test_source_registry_and_exact_lookup_integrity(self):
  from source_crosswalk import lookup,compile_crosswalk
  registry=json.loads((ROOT/'references/LANGUAGE-COVERAGE.json').read_text(encoding='utf-8'))
  expected=compile_crosswalk(self.source, self.by_id, registry['groups'])
  self.assertEqual(registry['source_crosswalk'],expected)
  for r in self.rows:
   self.assertEqual(lookup(registry,str(r['source_id'])),r)
   self.assertEqual(lookup(registry,' '+r['source_url']+'/ '),r)
  for q in ['https://example.org/rechnik/93','93 and 479','https://beron.mon.bg/rechnik/93?x=1','99999999','3080','quote','']:
   self.assertIsNone(lookup(registry,q))
  stale={**registry,'source_crosswalk':{**expected,'93':{**expected['93'],'card_ids':['does-not-exist']}}}
  with self.assertRaises(ValueError): lookup(stale,'93')
  duplicate={**self.source,'rows':[*self.rows,self.rows[0]]}
  with self.assertRaises(ValueError): compile_crosswalk(duplicate,self.by_id,registry['groups'])
 def test_all_23_exact_cli_and_mcp_source_mappings(self):
  c=Client();self.addCleanup(c.close);c.initialize()
  for expected in self.rows:
   with self.subTest(id=expected['source_id']):
    n=str(expected['source_id']);url=expected['source_url']
    rows=cli('section',n)
    self.assertEqual([x['id'] for x in rows],expected['card_ids'])
    self.assertEqual(rows,cli('section',url+'/'))
    self.assertTrue(all(x['source_crosswalk']==expected for x in rows))
    self.assertEqual([{k:v for k,v in x.items() if k!='source_crosswalk'} for x in rows],[self.by_id[i] for i in expected['card_ids']])
    result=c.call('bg_section',query=n,limit=25)['result']['structuredContent']
    self.assertEqual(result['items'],rows)
    coverage=cli('coverage',url)
    self.assertEqual(len(coverage),1)
    self.assertEqual(coverage[0]['source_crosswalk'],expected)
    self.assertEqual(coverage[0]['card_ids'],expected['card_ids'])
    self.assertIn(url,coverage[0]['source_urls'])
    found=c.call('bg_coverage',query=n,limit=25)['result']['structuredContent']
    self.assertEqual(found['items'],coverage)
 def test_previous_contracts_are_not_redirected(self):
  prior=cli('section','3080')
  self.assertEqual(len(prior),73)
  self.assertEqual(len(cli('section','3520')),9)
  self.assertFalse(any('source_crosswalk' in x for x in prior))
  self.assertEqual(cli('section','https://example.org/rechnik/93'),[])
  self.assertTrue(cli('coverage','grammar'))
  self.assertFalse(any('source_crosswalk' in x for x in cli('coverage','grammar')))
  safe=cli('ask','--scope','formatting','gram-v130-conjugation-diagnostic')
  self.assertFalse(safe['results'])
  self.assertFalse(safe['assessment']['automatic_edit_authorized'])

if __name__=='__main__':unittest.main()
