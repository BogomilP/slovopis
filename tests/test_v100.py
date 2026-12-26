"""New case coverage and stable source distinctions."""
from pathlib import Path
import json,subprocess,sys,unittest,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from intent import ask
from test_mcp import Client
from beron_coverage import load_audit
def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))
class TestV100(unittest.TestCase):
 def test_new_card_count_and_prior_exact(self):
  cards=json.loads((ROOT/'references/editorial-cards.json').read_text())
  self.assertEqual(len(cards),494);self.assertEqual(len({c['id'] for c in cards}),494)
  self.assertEqual(hashlib.sha256((json.dumps(cards[:456],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),'b345662719552a154c83ed2f1532a294c44ffdc5d4886173b151de092de07f79')
  for prefix,count in [('orth',6),('gram',8),('comp',10),('punct',5),('cap',9)]:self.assertEqual(sum(c['id'].startswith(prefix+'-v100-') for c in cards[456:]),count)
 def test_exact_card_retrieval_and_source_qualification(self):
  ids=['gram-v100-count-day-exception','gram-v100-count-son-exception','cap-v100-symbolic-common-noun','cap-v100-numbered-document-name','comp-v100-negative-participle-function','orth-v100-break-initialism']
  for id in ids:
   r=ask(id,limit=1);self.assertEqual(r['results'][0]['id'],id)
   self.assertEqual(r['assessment']['selection'],'exact_reference');self.assertFalse(r['assessment']['automatic_edit_authorized'])
   self.assertTrue(r['results'][0]['url'].startswith('https://'))
  self.assertIn('stylistic',ask('cap-v100-symbolic-common-noun',1)['results'][0]['authority'])
 def test_incremental_source_delta_mcp(self):
  c=Client();self.addCleanup(c.close);c.initialize()
  p=c.call('bg_beron_coverage',limit=12)['result']['structuredContent']
  self.assertEqual(p['metadata']['metrics']['cited_cards_or_topics_ids'],246)
  self.assertEqual(len(p['metadata']['incremental_delta']['new_reference_ids']),8)
  self.assertEqual(p['metadata']['navigation_snapshot_validation']['method'],'incremental_verified_delta_from_v090')
  self.assertFalse(any(p['metadata']['official_data_offline'].values()))
  self.assertEqual(len(c.request('tools/list')['result']['tools']),22)
if __name__=='__main__':unittest.main()
