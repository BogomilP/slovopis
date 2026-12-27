"""New case coverage and stable source distinctions."""
from pathlib import Path
import json,subprocess,sys,unittest,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from intent import ask
from test_mcp import Client
from beron_coverage import load_audit
from historical_corpus import historical_v160
def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))
class TestV100(unittest.TestCase):
 def test_new_card_count_and_prior_exact(self):
  cards=historical_v160()
  self.assertEqual(len(cards),600);self.assertEqual(len({c['id'] for c in cards}),600)
  self.assertEqual(hashlib.sha256((json.dumps(cards[:456],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),'b345662719552a154c83ed2f1532a294c44ffdc5d4886173b151de092de07f79')
  for prefix,count in [('orth',6),('gram',8),('comp',10),('punct',5),('cap',9)]:self.assertEqual(sum(c['id'].startswith(prefix+'-v100-') for c in cards[456:494]),count)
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
  # Preserve the frozen v0.10 snapshot, independently of the current MCP view.
  raw=(ROOT/'references/BERON-COVERAGE-v100.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw).hexdigest(),'e3ae1762b5a7a5dce25d20829871f004cdab8a18fb8e706f5a28832cf6abd024')
  historical=json.loads(raw)
  self.assertEqual(historical['edition'],'0.10.0')
  self.assertEqual(historical['metrics']['cited_cards_or_topics_ids'],246)
  self.assertEqual(len(historical['incremental_delta']['new_reference_ids']),8)
  self.assertEqual(historical['navigation_snapshot_validation']['method'],'incremental_verified_delta_from_v090')
  # The v0.11 eleven-link gain and one promotion are historical, not a v0.12 gain.
  raw110=(ROOT/'references/BERON-COVERAGE-v110.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw110).hexdigest(),'b393f79833a8ff858f818412b55c89b36f4202da34c2bf3db50844dc9bba00fd')
  historical110=json.loads(raw110)
  self.assertEqual(historical110['edition'],'0.11.0')
  self.assertEqual(historical110['metrics']['cited_cards_or_topics_ids'],257)
  self.assertEqual(len(historical110['incremental_delta']['new_reference_ids']),11)
  self.assertEqual([x['id'] for x in historical110['incremental_delta']['promoted_pointer_ids']],[96])
  # Preserve the frozen v0.12 zero-delta audit, separately from v0.13.
  raw120=(ROOT/'references/BERON-COVERAGE-v120.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw120).hexdigest(),'7e7384ddd51ad48b34e4459eae83f1a342b393e824086862741097b790abaa66')
  historical120=json.loads(raw120)
  self.assertEqual(historical120['edition'],'0.12.0')
  self.assertEqual(historical120['metrics'],historical110['metrics'])
  self.assertEqual(historical120['incremental_delta']['new_reference_ids'],[])
  self.assertEqual(historical120['incremental_delta']['promoted_pointer_ids'],[])
  self.assertTrue(historical120['incremental_delta']['carry_forward_unchanged'])
  self.assertEqual(historical120['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw110).hexdigest())
  raw130=(ROOT/'references/BERON-COVERAGE-v130.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw130).hexdigest(),'bf160435cc722c15a5dab448510e55a888af97be68919c767d672c8d264a90fe')
  historical130=json.loads(raw130)
  self.assertEqual(historical130['edition'],'0.13.0')
  self.assertEqual(historical130['metrics'],{'navigation_nodes':339,'cited_cards_ids':260,'cited_cards_or_topics_ids':263,'content_nodes':321,'cited_content_ids':259,'leaf_nodes':266,'cited_leaf_ids':243})
  self.assertEqual([x['id'] for x in historical130['incremental_delta']['new_reference_ids']],[558,1264,1300,1485,1518,2983])
  self.assertEqual(historical130['incremental_delta']['promoted_pointer_ids'],[])
  self.assertEqual(historical130['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw120).hexdigest())
  raw140=(ROOT/'references/BERON-COVERAGE-v140.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw140).hexdigest(),'4f0be6c02ace83709055335a5c9a67dfc095b6c4d554fa19c48b32e5b890a5d7')
  historical140=json.loads(raw140)
  self.assertEqual(historical140['edition'],'0.14.0')
  self.assertEqual([x['id'] for x in historical140['incremental_delta']['new_reference_ids']],[1122,1133,1729])
  self.assertEqual(historical140['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw130).hexdigest())
  self.assertEqual(p['metadata']['edition'],'0.21.1')
  self.assertEqual(p['metadata']['metrics'],{'navigation_nodes':339,'cited_cards_ids':264,'cited_cards_or_topics_ids':267,'content_nodes':321,'cited_content_ids':263,'leaf_nodes':266,'cited_leaf_ids':246})
  self.assertEqual([x['id'] for x in p['metadata']['incremental_delta']['new_reference_ids']],[])
  self.assertTrue(p['metadata']['incremental_delta']['in_place_correction_epoch'])
  self.assertEqual(p['metadata']['incremental_delta']['corrected_record_count'],2)
  self.assertEqual(p['metadata']['incremental_delta']['promoted_pointer_ids'],[])
  raw150=(ROOT/'references/BERON-COVERAGE-v150.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw150).hexdigest(),'7c2bf793d2e5ad61fbc446198345681eacb50bcbe67fa85682526e3d78833353')
  self.assertEqual(json.loads(raw150)['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw140).hexdigest())
  raw160=(ROOT/'references/BERON-COVERAGE-v160.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw160).hexdigest(),'feef56ccdeb335d8747751d1cbe0c38695ea6ec257ebbec6fc2392440810f8d4')
  self.assertEqual(json.loads(raw160)['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw150).hexdigest())
  raw170=(ROOT/'references/BERON-COVERAGE-v170.json').read_bytes();self.assertEqual(hashlib.sha256(raw170).hexdigest(),'f3faf6c11dca29c7142384a441918f068b2e64792b912208c52101ae350430ab');old170=json.loads(raw170);self.assertEqual(old170['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw160).hexdigest());self.assertEqual([x['id'] for x in old170['incremental_delta']['new_reference_ids']],[840]);self.assertTrue(old170['incremental_delta']['corrected_corpus_epoch']);raw180=(ROOT/'references/BERON-COVERAGE-v180.json').read_bytes();self.assertEqual(hashlib.sha256(raw180).hexdigest(),'daa569d0d5e483c724c18fdceac5e12f7ec13c4701cda88bb596e2c3c35ecd91');old180=json.loads(raw180);self.assertEqual(old180['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw170).hexdigest());self.assertTrue(old180['incremental_delta']['rule_navigation_append_unchanged']);raw190=(ROOT/'references/BERON-COVERAGE-v190.json').read_bytes();self.assertEqual(hashlib.sha256(raw190).hexdigest(),'48f9c5fc0e21198070b064edd23618147f8684bb58a9607c922c08d7a4f22c10');old190=json.loads(raw190);self.assertEqual(old190['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw180).hexdigest());self.assertTrue(old190['incremental_delta']['technical_review_carry_unchanged']);raw200=(ROOT/'references/BERON-COVERAGE-v200.json').read_bytes();self.assertEqual(hashlib.sha256(raw200).hexdigest(),'4e6d8231387d9de790358dc71d885d6c444d3363f6ab70e5c632f5576b2caa3f');old200=json.loads(raw200);self.assertEqual(old200['edition'],'0.20.0');self.assertEqual(old200['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw190).hexdigest());self.assertTrue(old200['incremental_delta']['ledger_gap_append_unchanged']);self.assertEqual(p['metadata']['incremental_delta']['previous_audit_sha256'],hashlib.sha256(raw200).hexdigest())
  self.assertEqual(p['metadata']['separate_source_crosswalk']['bridge_only_ids'],20)
  self.assertFalse(p['metadata']['separate_source_crosswalk']['included_in_standard_audit'])
  self.assertFalse(any(p['metadata']['official_data_offline'].values()))
  self.assertEqual(len(c.request('tools/list')['result']['tools']),24)
if __name__=='__main__':unittest.main()
