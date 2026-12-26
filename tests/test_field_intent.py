"""Contract checks for the selected, frozen deterministic fielded ranking."""
from pathlib import Path
import json,sys,subprocess,unittest,tempfile,hashlib,os
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'tools'))
import intent,semantic_intent
from test_mcp import Client

class FieldIntentTests(unittest.TestCase):
 def test_new_relevance_metadata_and_context_gate(self):
  r=intent.ask('Как да пиша подобно на автор, но не за негова собствена творба?',limit=5,ranking='fielded')
  self.assertTrue(r['results']);self.assertIn('Fielded',r['method']);self.assertEqual(r['ranking'],{'requested':'fielded','used':'fielded','reason':'fielded_lexical'})
  self.assertTrue(all(x['confidence']=='possible match' and 'fielded lexical evidence' in x['why'] and x['url'].startswith('https://') for x in r['results']))
  self.assertTrue(r['assessment']['requires_context_verification']);self.assertFalse(r['assessment']['automatic_edit_authorized']);self.assertFalse(r['assessment']['normative_correctness_assessed'])
  self.assertEqual(r['assessment']['recommended_action'],'clarify_or_verify')
 def test_exact_outside_scope_and_abstention_unchanged(self):
  for q,scope in [('gram-v110-article-direct-address','grammar'),('gram-v110-article-direct-address','formatting'),('3080',None),('zqxvzzqvv zqxvzzqvv',None)]:
   with self.subTest(q=q,scope=scope):
    r=intent.ask(q,scope=scope,ranking='fielded');meta=r.pop('ranking');self.assertEqual(meta['used'],'classic');self.assertIn(meta['reason'],('exact_reference','no_legacy_candidates'));self.assertEqual(r,intent.legacy_ask(q,scope=scope));self.assertEqual(intent.ask(q,scope=scope),intent.legacy_ask(q,scope=scope))
 def test_field_port_equivalence_on_ad_hoc_inputs(self):
  # Frozen research module is included only for reproducibility. Redirect
  # its baseline call to the original engine; no new fixture-based tuning.
  sys.path.insert(0,str(ROOT/'research/retrieval-v120'));import rankers
  qs=[('Тя се поколеба: „ами защо?“',None),('Can I refer to a named district in an adjective?','capitalization'),
      ('How to write plural forms of a word like “лекар”?','grammar'),('Пунктуация: 10 000 и ١٢',None),
      ('София—север, „синьо“ / теменуга', 'names'),('Как напиша \u045d вместо и?','orthography')]
  for q,g in qs:
   with self.subTest(q=q,g=g):
    with patch.object(rankers.intent,'ask',intent.legacy_ask):ranks,_=rankers.lexical_ranks(q,scope=g)
    actual=intent.ask(q,25,scope=g,ranking='fielded')
    self.assertEqual([x['id'] for x in actual['results']],ranks['field'])
 def test_cli_mcp_same_field_payload_and_scope(self):
  q='When a person is described as having a particular author’s style'
  x=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'ask','--scope','compounds','--ranking','fielded',q],encoding='utf-8'))
  c=Client();self.addCleanup(c.close);c.initialize()
  r=c.call('bg_ask',query=q,scope='compounds',ranking='fielded')['result']['structuredContent']
  self.assertEqual(r['items'],x['results']);self.assertEqual(r['metadata']['assessment'],x['assessment']);self.assertEqual(r['metadata']['scope'],x['scope']);self.assertEqual(r['metadata']['ranking'],x['ranking'])
  tools=c.request('tools/list')['result']['tools'];self.assertEqual(len(tools),22)
  schema=next(t for t in tools if t['name']=='bg_ask')['inputSchema'];self.assertEqual(schema['properties']['ranking']['enum'],['classic','fielded']);self.assertNotIn('ranking',schema['required'])
  for value in ('unknown','',False,42):self.assertEqual(c.request('tools/call',{'name':'bg_ask','arguments':{'query':q,'ranking':value}})['error']['code'],-32602)
  self.assertEqual(c.request('tools/call',{'name':'bg_word','arguments':{'query':'дума','ranking':'fielded'}})['error']['code'],-32602)
 def test_oversize_and_invalid_new_index_fallback(self):
  q='образуване на дума '+'описание '*78
  self.assertGreater(len(q),512);r=intent.ask(q,ranking='fielded');self.assertEqual(r.pop('ranking')['reason'],'query_bound');self.assertEqual(r,intent.legacy_ask(q))
  import field_intent
  q='Как да определя глаголна форма?'
  with patch.object(field_intent,'load_index',side_effect=ValueError('bad index')):
   r=intent.ask(q,ranking='fielded')
  old=intent.legacy_ask(q);self.assertEqual(r['ranking']['reason'],'index_unavailable')
  self.assertEqual(r['results'],old['results']);self.assertEqual(r['assessment'],old['assessment']);self.assertIn('Fielded index unavailable',r['method'])
 def test_index_rebuild_and_integrity(self):
  import build_field_intent,field_intent
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'field-intent.js';build_field_intent.build(ROOT,out)
   self.assertEqual(out.read_bytes(),(ROOT/'data/field-intent.js').read_bytes())
  data=field_intent.load_index();self.assertEqual(len(data['documents']),607)
  self.assertEqual(data['input_sha256']['references/editorial-cards.json'],'7ce4a6148203ab9e73d272fa81477d1d816dfff018dcdde069cfd0a3e23c66fb')
 @unittest.skipUnless(os.environ.get('SLOVOPIS_TEST_SEMANTIC_PACK'),'optional validated local model pack not supplied')
 def test_fused_and_supplement_retain_classic_and_explicit_fielded_bypasses_model(self):
  p=os.environ['SLOVOPIS_TEST_SEMANTIC_PACK'];raw=(ROOT/'tests/V110-HELDOUT-RESULT.json').read_bytes()
  self.assertEqual(hashlib.sha256(raw).hexdigest(),'7ac1a579ffb319878742f7ed17481200e3f3994d4f23939b00c65ecac71223ce')
  report=json.loads(raw)
  historical=hashlib.sha256((ROOT/'references/editorial-cards.json').read_bytes()).hexdigest()=='a9ddcbe027c2ffa7c1a8a91e1867c8dbc32043fb49aa864e83bc410337750caa'
  if historical:
   for c in report['results']['fused']['cases'][::12]:
    q=c['query'];r=semantic_intent.ask(q,p)
    ranks=[{'id':i['id'],'url':i['url'],'score':i['score'],'confidence':i['confidence']} for i in r['results']]
    self.assertEqual(ranks,c['ranked']);self.assertEqual(r['assessment'],c['assessment'])
  else:
   # The expanded corpus has a different validated model pack; compare
   # the advisory contract, not frozen ranks from a previous corpus.
   r=semantic_intent.ask('Как да пиша изречение, в което се обръщам към някого?',p)
   self.assertTrue(r['results'])
   self.assertTrue(all(x['url'].startswith('https://') for x in r['results']))
   self.assertTrue(r['assessment']['requires_context_verification'])
   self.assertFalse(r['assessment']['automatic_edit_authorized'])
   self.assertFalse(r['assessment']['normative_correctness_assessed'])
  q='членуване на дума при обръщение';s=semantic_intent.ask(q,p,strategy='supplement')
  self.assertEqual(s['results'],intent.ask(q)['results']);self.assertEqual(s['assessment'],intent.ask(q)['assessment'])
  f=intent.ask(q,ranking='fielded')
  with patch.object(semantic_intent,'_load',side_effect=AssertionError('model must not execute')):
   r=semantic_intent.ask(q,p,ranking='fielded')
  self.assertEqual(r['results'],f['results']);self.assertEqual(r['assessment'],f['assessment']);self.assertEqual(r['ranking'],f['ranking']);self.assertEqual(r['semantic']['status'],'not_needed')
 def test_classic_default_and_explicit_classic_keep_behavioral_contract(self):
  q='when I omit part of a quotation';old=intent.legacy_ask(q);self.assertEqual(intent.ask(q),old)
  self.assertIn('https://beron.mon.bg/rechnik/3401',[x['url'] for x in old['results'][:3]])
  explicit=intent.ask(q,ranking='classic');self.assertEqual(explicit.pop('ranking'),{'requested':'classic','used':'classic','reason':'explicit_classic'});self.assertEqual(explicit,old)
  # This is a known observed tradeoff, not a basis for tuning.
  field=intent.ask(q,ranking='fielded');self.assertNotIn('https://beron.mon.bg/rechnik/3401',[x['url'] for x in field['results'][:3]])
  for mode in ('unknown','',False,42):
   with self.assertRaises(ValueError):intent.ask(q,ranking=mode)

if __name__=='__main__':unittest.main()
