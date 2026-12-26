"""Opt-in scope constraints: explicit caller intent, no implicit reranking or rights."""
from pathlib import Path
import json,sys,subprocess,unittest,os
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent

def registry():return json.loads((ROOT/'references/LANGUAGE-COVERAGE.json').read_text(encoding='utf-8'))['groups']
class ScopeTests(unittest.TestCase):
 def check_scope(self,r,group):
  ids=set(registry()[group]['card_ids'])
  self.assertEqual(r['scope']['group'],group)
  self.assertEqual(r['scope']['cards_in_scope'],len(ids))
  self.assertTrue(r['scope']['explicit_caller_choice'])
  self.assertTrue(r['scope']['online_topic_pointers_excluded'])
  self.assertTrue(all(x['kind']=='card' and x['id'] in ids for x in r['results']))
  a=r['assessment'];self.assertTrue(a['requires_context_verification']);self.assertFalse(a['automatic_edit_authorized']);self.assertFalse(a['normative_correctness_assessed'])
  self.assertTrue(a['scope_restricted']);self.assertEqual(a['scope_group'],group)
  self.assertEqual([x['id'] for x in a['evidence']],[x['id'] for x in r['results'][:3]])
 def test_opt_in_scope_filters_before_limit(self):
  q='When should I use a hyphen or dash in Bulgarian?'
  for g in ('compounds','punctuation'):
   r=intent.ask(q,5,scope=g);self.check_scope(r,g)
   self.assertTrue(r['results'])
 def test_exact_card_inside_scope_keeps_exact_resolution(self):
  r=intent.ask('gram-article-soft',scope='grammar');self.check_scope(r,'grammar')
  self.assertEqual(r['results'][0]['id'],'gram-article-soft')
  self.assertEqual(r['assessment']['selection'],'exact_reference')
 def test_exact_locator_in_wrong_scope_abstains_instead_of_guessing(self):
  for q in ('gram-article-soft','https://beron.mon.bg/rechnik/3080','map-01'):
   r=intent.ask(q,scope='names');self.check_scope(r,'names')
   self.assertEqual(r['status'],'no_supported_match');self.assertEqual(r['results'],[])
   self.assertTrue(r['scope']['exact_reference_outside_scope'])
   self.assertEqual(r['assessment']['recommended_action'],'abstain_request_context')
 def test_unknown_scope_invalid_not_silent_broadening(self):
  for g in ('all','',None,42,'../grammar'):
   if g is None:continue
   with self.subTest(g=g),self.assertRaises(ValueError):intent.ask('член',scope=g)
 def test_omitted_scope_keeps_wire_contract(self):
  r=intent.ask('пълен член');self.assertNotIn('scope',r);self.assertNotIn('scope_restricted',r['assessment'])
 def test_optional_fallback_preserves_scope(self):
  r=semantic_intent.ask('When should I use a hyphen or dash in Bulgarian?',scope='compounds')
  self.check_scope(r,'compounds');self.assertEqual(r['semantic']['status'],'fallback')
  base=intent.ask(r['query'],scope='compounds')
  self.assertEqual(r['results'],base['results']);self.assertEqual(r['assessment'],base['assessment'])
 def test_cli_mcp_same_scope_and_enum_validation(self):
  from test_mcp import Client
  q='как да напиша дума с цифра и окончание'
  r=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'ask','--scope','compounds',q]))
  self.check_scope(r,'compounds')
  c=Client();self.addCleanup(c.close);c.initialize()
  tools=c.request('tools/list')['result']['tools']
  ask=next(t for t in tools if t['name']=='bg_ask')
  self.assertEqual(set(ask['inputSchema']['properties']['scope']['enum']),set(registry()))
  self.assertNotIn('scope',ask['inputSchema']['required'])
  p=c.call('bg_ask',query=q,scope='compounds')['result']['structuredContent']
  self.assertEqual(p['items'],r['results']);self.assertEqual(p['metadata']['scope'],r['scope']);self.assertEqual(p['metadata']['assessment'],r['assessment'])
  for g in ('unknown','',False,42):self.assertEqual(c.request('tools/call',{'name':'bg_ask','arguments':{'query':q,'scope':g}})['error']['code'],-32602)
  self.assertEqual(c.request('tools/call',{'name':'bg_word','arguments':{'query':q,'scope':'grammar'}})['error']['code'],-32602)
 @unittest.skipUnless(os.environ.get('SLOVOPIS_TEST_SEMANTIC_PACK'),'optional validated local model pack not supplied')
 def test_local_semantic_scope_and_outside_exact(self):
  pack=os.environ['SLOVOPIS_TEST_SEMANTIC_PACK']
  for strategy in ('fused','supplement'):
   r=semantic_intent.ask('How do I use a dash or hyphen?',pack,scope='compounds',strategy=strategy)
   self.check_scope(r,'compounds');self.assertTrue(r['results'])
   self.assertIn(r['semantic']['status'],('active','abstained'))
   self.assertTrue(all(x['id'] in set(registry()['compounds']['card_ids']) for x in r['semantic'].get('candidates',[])))
  r=semantic_intent.ask('gram-article-soft',pack,scope='names');self.check_scope(r,'names')
  self.assertEqual(r['status'],'no_supported_match');self.assertTrue(r['scope']['exact_reference_outside_scope'])
  self.assertEqual(r['semantic']['status'],'not_needed')
if __name__=='__main__':unittest.main()
