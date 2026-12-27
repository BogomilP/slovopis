"""Finite review inventory: exact scope and citation arithmetic, never an official completeness percentage."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,unittest,shutil
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'tools'))
import fact_coverage
class FactCoverage(unittest.TestCase):
 def test_counts_source_depth_and_all_original_inventory(self):
  x=fact_coverage.load_matrix();self.assertEqual(x['edition'],'0.19.0');self.assertEqual(x['baseline_edition'],'0.18.0');self.assertEqual(x['counts']['original_notes'],626);self.assertEqual(x['counts']['scoped_notes'],623);self.assertEqual(x['counts']['orientation_notes'],3);self.assertEqual(x['counts']['themes'],34);self.assertEqual(x['counts']['review_checks'],102);self.assertEqual(x['counts']['check_statuses'],{'explicit_selected_fact':65,'related_only':5,'source_checked_gap':10,'uncertain':19,'external_dataset_missing':3});self.assertFalse(x['official_factual_completeness_measured']);self.assertIsNone(x['official_total_fact_denominator']);self.assertFalse(x['automatic_edit_authorized'])
  cards=json.loads((ROOT/'references/editorial-cards.json').read_bytes());self.assertEqual([z['id']for z in x['inventory']],[z['id']for z in cards]);self.assertEqual({z['id']for z in x['inventory']if not z['scopes']},{'preface','citation','home'});self.assertTrue(all(z['primary_url']==c['url'] and z['supporting_urls']==c.get('supporting_urls',[])for z,c in zip(x['inventory'],cards)))
  a=x['navigation_summary'];self.assertEqual((a['observed_navigation'],a['structured_navigation'],a['bridge_only_terminal'],a['uncited_nonterminal_navigation']), (339,267,20,52));self.assertEqual((a['observed_content'],a['structured_content'],a['observed_terminal'],a['structured_terminal']), (321,263,266,246));self.assertEqual(sum(r['bridge_only_terminal'] for r in x['navigation_roots']),20);self.assertEqual(sum(r['uncited_nonterminal_navigation'] for r in x['navigation_roots']),52);self.assertTrue(all(r['bridge_only_terminal']==r['observed_terminal']-r['structured_terminal'] for r in x['navigation_roots']));self.assertFalse(x['new_numbered_navigation_source_check'])
  event=next(t for t in x['themes']if t['id']=='official-event-names');self.assertEqual(event['checks'][0]['status'],'explicit_selected_fact');self.assertIn('cap-v070-ordinal-form-of-name',event['checks'][0]['card_ids'])
  known={z['id']for z in x['inventory']};self.assertTrue(all(set(c['card_ids'])<=known for t in x['themes']for c in t['checks']));self.assertTrue(all(c['additional_source_urls']for t in x['themes']for c in t['checks']if c['status']=='source_checked_gap'))
 def test_exact_matrix_rebuild_and_tamper(self):
  self.assertEqual(fact_coverage.make_matrix(ROOT),fact_coverage.load_matrix());
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'FACT-COVERAGE.html';from build_fact_coverage import render;render(fact_coverage.load_matrix(),p);self.assertEqual(p.read_bytes(),(ROOT/'FACT-COVERAGE.html').read_bytes());self.assertIn('not the total number of Bulgarian language rules',p.read_text());self.assertNotIn('<script',p.read_text())
  # Verify changed checked bytes are rejected rather than quietly accepted.
  original=fact_coverage.load_matrix();mut=json.loads(json.dumps(original));mut['counts']['review_checks']=1000
  with self.assertRaises(ValueError):fact_coverage.validate_matrix(mut,ROOT)
 def test_exact_lookup_filters_and_cli_mcp_parity(self):
  c=Client();self.addCleanup(c.close);c.initialize();schemas={x['name']:x for x in c.request('tools/list')['result']['tools']};self.assertTrue(schemas['bg_fact_coverage']['annotations']['readOnlyHint'])
  for q,count in [('',34),('inventory',626),('gaps',37),('scope:grammar',8),('official-event-names',1),('cap-v070-ordinal-form-of-name',1),('obshchi-ne-existing-qzx',0)]:
   with self.subTest(q=q):
    expected=fact_coverage.lookup(q);ret=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'fact-coverage',q],encoding='utf-8'));self.assertEqual(ret,expected);self.assertEqual(len(ret['results']),count)
    if q=='inventory':continue # Full offline CLI inventory above; MCP pagination sampled below.
    offset=0;allrows=[]
    while offset is not None:
     p=c.call('bg_fact_coverage',query=q,limit=4,offset=offset)['result']['structuredContent'];self.assertEqual(p['metadata'],{k:v for k,v in ret.items()if k!='results'});allrows.extend(p['items']);offset=p['next_offset']
    self.assertEqual(allrows,ret['results'])
  a=c.call('bg_fact_coverage',query='inventory',offset=620,limit=10)['result']['structuredContent'];self.assertEqual(a['total'],626);self.assertEqual(a['items'],fact_coverage.lookup('inventory')['results'][620:]);self.assertIsNone(a['next_offset'])
  self.assertEqual(c.call('bg_fact_coverage',query='q',fetch=True)['error']['code'],-32602)
 def test_source_checked_gap_does_not_inflate_structured_rule_citations(self):
  gap=fact_coverage.lookup('status:source_checked_gap')['results'];self.assertEqual(len(gap),10);self.assertTrue(all(x['status']=='source_checked_gap' for x in gap))
  url='https://ibl.bas.bg/ezikovispravki/vaprosi/obshchi-pravila-v-slozhnoto-izrechenie-10/2461';rows=fact_coverage.lookup(url)['results'];self.assertEqual([x['id'] for x in rows],['simple-and-embedded-punctuation.03']);self.assertEqual(rows[0]['status'],'source_checked_gap');self.assertIn(url,rows[0]['additional_source_urls']);self.assertNotIn(url,rows[0]['local_note_source_urls'])
  nav=fact_coverage.lookup('navigation')['results'];self.assertEqual(len(nav),12);self.assertEqual(sum(r['bridge_only_terminal']for r in nav),20);self.assertEqual(sum(r['structured_navigation']for r in nav),267)
if __name__=='__main__':unittest.main()
