"""Finite review inventory: exact scope and citation arithmetic, never an official completeness percentage."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,unittest,shutil
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'tools'))
import fact_coverage
class FactCoverage(unittest.TestCase):
 def test_counts_source_depth_and_all_original_inventory(self):
  x=fact_coverage.load_matrix();self.assertEqual(x['edition'],'0.20.0');self.assertEqual(x['baseline_edition'],'0.19.0');self.assertEqual(x['counts']['original_notes'],637);self.assertEqual(x['counts']['scoped_notes'],634);self.assertEqual(x['counts']['orientation_notes'],3);self.assertEqual(x['counts']['themes'],34);self.assertEqual(x['counts']['review_checks'],102);self.assertEqual(x['counts']['check_statuses'],{'explicit_selected_fact':75,'related_only':5,'source_checked_gap':0,'uncertain':19,'external_dataset_missing':3});self.assertFalse(x['official_factual_completeness_measured']);self.assertIsNone(x['official_total_fact_denominator']);self.assertFalse(x['automatic_edit_authorized'])
  cards=json.loads((ROOT/'references/editorial-cards.json').read_bytes());self.assertEqual([z['id']for z in x['inventory']],[z['id']for z in cards]);self.assertEqual({z['id']for z in x['inventory']if not z['scopes']},{'preface','citation','home'});self.assertTrue(all(z['primary_url']==c['url'] and z['supporting_urls']==c.get('supporting_urls',[])for z,c in zip(x['inventory'],cards)))
  a=x['navigation_summary'];self.assertEqual((a['observed_navigation'],a['structured_navigation'],a['bridge_only_terminal'],a['uncited_nonterminal_navigation']), (339,267,20,52));self.assertEqual((a['observed_content'],a['structured_content'],a['observed_terminal'],a['structured_terminal']), (321,263,266,246));self.assertEqual(sum(r['bridge_only_terminal'] for r in x['navigation_roots']),20);self.assertEqual(sum(r['uncited_nonterminal_navigation'] for r in x['navigation_roots']),52);self.assertTrue(all(r['bridge_only_terminal']==r['observed_terminal']-r['structured_terminal'] for r in x['navigation_roots']));self.assertFalse(x['new_numbered_navigation_source_check'])
  event=next(t for t in x['themes']if t['id']=='official-event-names');self.assertEqual(event['checks'][0]['status'],'explicit_selected_fact');self.assertIn('cap-v070-ordinal-form-of-name',event['checks'][0]['card_ids'])
  known={z['id']for z in x['inventory']};self.assertTrue(all(set(c['card_ids'])<=known for t in x['themes']for c in t['checks']));self.assertTrue(all(c['additional_source_urls']for t in x['themes']for c in t['checks']if c['status']=='source_checked_gap'))
 def test_exact_matrix_rebuild_and_tamper(self):
  self.assertEqual(fact_coverage.make_matrix(ROOT),fact_coverage.load_matrix());
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'FACT-COVERAGE.html';from build_fact_coverage import render;render(fact_coverage.load_matrix(),p);self.assertEqual(p.read_bytes(),(ROOT/'FACT-COVERAGE.html').read_bytes());self.assertIn('not the total number of Bulgarian language rules',p.read_text());self.assertNotIn('<script',p.read_text());self.assertIn('634 notes have thematic scopes',p.read_text());self.assertIn('Selected check closures · 10',p.read_text());self.assertIn('Authority domains · separate units of measurement',p.read_text());self.assertIn('MORPHOSYNTAX-AUTHORITY-AUDIT.json',p.read_text());self.assertIn('FACT-CLOSURE-v200.json',p.read_text())
  # Verify changed checked bytes are rejected rather than quietly accepted.
  original=fact_coverage.load_matrix();mut=json.loads(json.dumps(original));mut['counts']['review_checks']=1000
  with self.assertRaises(ValueError):fact_coverage.validate_matrix(mut,ROOT)
 def test_exact_lookup_filters_and_cli_mcp_parity(self):
  c=Client();self.addCleanup(c.close);c.initialize();schemas={x['name']:x for x in c.request('tools/list')['result']['tools']};self.assertTrue(schemas['bg_fact_coverage']['annotations']['readOnlyHint'])
  for q,count in [('',34),('inventory',637),('gaps',27),('authority',6),('morphology',4),('syntax',1),('closure',10),('scope:grammar',8),('official-event-names',1),('cap-v070-ordinal-form-of-name',1),('obshchi-ne-existing-qzx',0)]:
   with self.subTest(q=q):
    expected=fact_coverage.lookup(q);ret=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'fact-coverage',q],encoding='utf-8'));self.assertEqual(ret,expected);self.assertEqual(len(ret['results']),count)
    if q=='inventory':continue # Full offline CLI inventory above; MCP pagination sampled below.
    offset=0;allrows=[]
    while offset is not None:
     p=c.call('bg_fact_coverage',query=q,limit=4,offset=offset)['result']['structuredContent'];self.assertEqual(p['metadata'],{k:v for k,v in ret.items()if k!='results'});allrows.extend(p['items']);offset=p['next_offset']
    self.assertEqual(allrows,ret['results'])
  a=c.call('bg_fact_coverage',query='inventory',offset=630,limit=10)['result']['structuredContent'];self.assertEqual(a['total'],637);self.assertEqual(a['items'],fact_coverage.lookup('inventory')['results'][630:]);self.assertIsNone(a['next_offset'])
  self.assertEqual(c.call('bg_fact_coverage',query='q',fetch=True)['error']['code'],-32602)
 def test_closed_selected_checks_and_archived_input_hashes(self):
  x=fact_coverage.load_matrix();R=ROOT/'references';ledger=json.loads((R/'FACT-CLOSURE-v200.json').read_bytes());old=json.loads((R/'FACT-REVIEW-CHECKS-v190.json').read_bytes());new=json.loads((R/'FACT-REVIEW-CHECKS.json').read_bytes())
  self.assertEqual(x['closure'],ledger['closed_selected_checks']);self.assertEqual(len(x['closure']),10);self.assertEqual(fact_coverage.lookup('closure')['results'],x['closure'])
  for key,file in [('prior_checklist_sha256','FACT-REVIEW-CHECKS-v190.json'),('prior_matrix_sha256','FACT-COVERAGE-v190.json'),('previous_audit_sha256','BERON-COVERAGE-v190.json'),('current_checklist_sha256','FACT-REVIEW-CHECKS.json'),('current_corpus_sha256','editorial-cards.json'),('editorial_review_sha256','V200-EDITORIAL-REVIEW.json'),('topics_sha256','TOPICS.json'),('crosswalk_sha256','BERON-SOURCE-CROSSWALK.json')]:
   with self.subTest(file=file):self.assertEqual(hashlib.sha256((R/file).read_bytes()).hexdigest(),ledger[key])
  oldchecks={c['id']:c for t in old['themes'] for c in t['checks']};newchecks={c['id']:c for t in new['themes'] for c in t['checks']};self.assertEqual(set(oldchecks),set(newchecks))
  changed={k for k in oldchecks if oldchecks[k]!=newchecks[k]};self.assertEqual(changed,{z['check_id'] for z in x['closure']});self.assertEqual(changed,{k for k,v in oldchecks.items() if v['status']=='source_checked_gap'})
  inventory={z['id']:z for z in x['inventory']};new_ids=[]
  for row in x['closure']:
   i=row['check_id'];self.assertEqual(row['prior_check'],oldchecks[i]);self.assertEqual(row['current_check'],newchecks[i]);self.assertEqual(row['current_check']['status'],'explicit_selected_fact');new_ids.extend(row['new_card_ids']);self.assertEqual(set(row['new_card_ids']),set(newchecks[i]['card_ids'])-set(oldchecks[i]['card_ids']))
   urls={u for cid in row['new_card_ids'] for u in [inventory[cid]['primary_url'],*inventory[cid]['supporting_urls']]};self.assertEqual(set(row['exact_new_source_urls']),urls)
  self.assertEqual(new_ids,ledger['appended_card_ids']);self.assertEqual(list(inventory)[-11:],new_ids)
  self.assertEqual(fact_coverage.lookup('status:source_checked_gap')['results'],[])
  url='https://ibl.bas.bg/ezikovispravki/vaprosi/obshchi-pravila-v-slozhnoto-izrechenie-10/2461';rows=fact_coverage.lookup(url)['results'];byid={r.get('id'):r for r in rows};self.assertIn('punct-v200-osven-da-ako',byid);self.assertIn('simple-and-embedded-punctuation.03',byid);self.assertEqual(byid['simple-and-embedded-punctuation.03']['status'],'explicit_selected_fact');self.assertIn(url,byid['simple-and-embedded-punctuation.03']['local_note_source_urls'])
  nav=fact_coverage.lookup('navigation')['results'];self.assertEqual(len(nav),12);self.assertEqual(sum(r['bridge_only_terminal']for r in nav),20);self.assertEqual(sum(r['structured_navigation']for r in nav),267)
 def test_exact_authority_domains_and_nonadditive_scope(self):
  x=fact_coverage.load_matrix();a=json.loads((ROOT/'references/MORPHOSYNTAX-AUTHORITY-AUDIT.json').read_bytes());self.assertEqual(x['authority_domains'],a['domains']);self.assertEqual(fact_coverage.lookup('authority')['results'],a['domains']);self.assertEqual(fact_coverage.lookup('morphology')['results'],a['domains'][:4]);self.assertEqual(fact_coverage.lookup('syntax')['results'],[a['domains'][4]])
  for q in ['', 'authority','morphology','syntax','closure']:
   r=fact_coverage.lookup(q);self.assertNotIn('authority_domains',r);self.assertNotIn('closure',r);self.assertIsNone(r['official_total_fact_denominator']);self.assertFalse(r['official_factual_completeness_measured'])
class FeatureOnlyKnowledge(unittest.TestCase):
 PIN='e35ecf5ffe8d907ab37f3c1d662c9a47d51a3cbe090105abd14482b25d80a2bf'
 MARKER='references/KNOWLEDGE-EDITION.json'
 def test_exact_feature_release_and_tamper_fails_closed(self):
  from beron_coverage import knowledge_edition,load_audit
  marker=(ROOT/self.MARKER).read_bytes();self.assertEqual(hashlib.sha256(marker).hexdigest(),self.PIN)
  scope=json.loads(marker);self.assertEqual(scope['release_edition'],'0.21.0');self.assertEqual(scope['knowledge_edition'],'0.20.0');self.assertEqual(scope['new_fact_count'],0);self.assertIs(scope['new_source_check'],False);self.assertEqual(len(scope['pinned_sha256']),41)
  with tempfile.TemporaryDirectory() as d:
   b=Path(d);(b/'VERSION').write_text('0.21.0\n',encoding='ascii')
   for name,h in scope['pinned_sha256'].items():
    raw=(ROOT/name).read_bytes();self.assertEqual(hashlib.sha256(raw).hexdigest(),h,name);q=b/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
   # The runtime manifest is release-versioned (not a knowledge pin), but
   # the unchanged closure validator also reads its descriptive counts.
   shutil.copyfile(ROOT/'data/manifest.json',b/'data/manifest.json')
   m=b/self.MARKER;m.write_bytes(marker)
   expected=json.loads((ROOT/'references/FACT-COVERAGE.json').read_bytes());expected_audit=json.loads((ROOT/'references/BERON-COVERAGE.json').read_bytes())
   self.assertEqual(knowledge_edition(b),'0.20.0');self.assertEqual(fact_coverage.make_matrix(b),expected);self.assertEqual(load_audit(b),expected_audit)
   # Every pin is a release invariant, including generated indexes and ledgers.
   for name in scope['pinned_sha256']:
    with self.subTest(file=name):
     q=b/name;raw=q.read_bytes()
     try:
      q.write_bytes(raw+b' ')
      with self.assertRaises(ValueError):knowledge_edition(b)
      with self.assertRaises(ValueError):load_audit(b)
      with self.assertRaises(ValueError):fact_coverage.make_matrix(b)
      replacement=json.loads(marker);replacement['pinned_sha256'][name]=hashlib.sha256(q.read_bytes()).hexdigest();m.write_text(json.dumps(replacement),encoding='utf-8')
      with self.assertRaises(ValueError):knowledge_edition(b)
     finally:
      q.write_bytes(raw);m.write_bytes(marker)
   m.unlink()
   for loader in (knowledge_edition,load_audit,fact_coverage.make_matrix):
    with self.assertRaises(ValueError):loader(b)
   m.write_bytes(marker);(b/'VERSION').write_text('0.20.0\n',encoding='ascii')
   with self.assertRaises(ValueError):knowledge_edition(b)
   # The historic v0.20 behavior remains exact when no feature scope is present.
   m.unlink();self.assertEqual(knowledge_edition(b),'0.20.0');self.assertEqual(load_audit(b),expected_audit);self.assertEqual(fact_coverage.make_matrix(b),expected)
   (b/'VERSION').write_text('0.22.0\n',encoding='ascii')
   with self.assertRaises(ValueError):load_audit(b)
   with self.assertRaises(ValueError):fact_coverage.make_matrix(b)
if __name__=='__main__':unittest.main()
