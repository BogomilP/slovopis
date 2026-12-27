"""Independently source-checked 2024 historical verb-feature reference; never a grammar verdict."""
from pathlib import Path
import json,sys,subprocess,tempfile,unittest,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from test_mcp import Client
import verb_pattern as v
EXPECTED=[('е','а','е'),('е','а','а'),('е','о','а'),('е','о','е'),('е','Ø','е'),('и','и','а'),('и','и','е'),('и','а','а'),('и','а','е'),('а','а','а')]
PROFILES=(('transitive','imperfective',True,True),('transitive','perfective',True,False),('intransitive','imperfective',False,True),('intransitive','perfective',False,False))
def cli(**kw):
 cmd=[sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'verb-pattern']
 for k,x in kw.items():cmd.append('--'+k+'='+x)
 return json.loads(subprocess.check_output(cmd,cwd=ROOT))
class VerbPattern(unittest.TestCase):
 def test_source_features_full_grid_and_provenance(self):
  data=v.load_reference();self.assertEqual(data['source']['license'],'CC BY 4.0');self.assertEqual(data['source']['doi'],'10.47810/PIBL.XXXVII.24.01')
  self.assertEqual([tuple(c['thematic_values'][q]for q in ('present','aorist','imperfect'))for c in data['classes']],EXPECTED)
  self.assertEqual(data['historical_reported_counts']['reported_total_verb_types'],282);self.assertEqual(len(data['classes']),10);self.assertEqual(len(data['profiles']),4)
  r=v.lookup();self.assertEqual(r['candidate_count'],40);self.assertEqual(r['status'],'partial_candidates');self.assertEqual(len({x['id']for x in r['results']}),40)
  self.assertFalse(r['official_type_assignment']);self.assertFalse(r['normative_correctness_assessed']);self.assertFalse(r['automatic_edit_authorized']);self.assertTrue(r['requires_context_verification']);self.assertFalse(r['complete_refined_type_inventory_bundled'])
  for i,(p,a,m) in enumerate(EXPECTED,1):
   for t,s,n,y in PROFILES:
    with self.subTest(class_id=i,transitivity=t,aspect=s):
     z=v.lookup(present=p,aorist=a,imperfect=m,aspect=s,transitivity=t);self.assertEqual(z['status'],'exact_macrotype_reference');self.assertEqual(z['candidate_count'],1)
     row=z['results'][0];self.assertEqual(row['class_id'],i);self.assertEqual(row['profile']['passive_formant_nt_in_model'],n);self.assertEqual(row['profile']['gerund_formant_yki_in_model'],y)
     self.assertFalse(z['official_type_assignment']);self.assertFalse(z['automatic_edit_authorized'])
 def test_partial_and_explicit_abstention(self):
  self.assertEqual(v.lookup(present='е')['candidate_count'],20);self.assertEqual(v.lookup(aorist='Ø')['candidate_count'],4);self.assertEqual(v.lookup(aspect='perfective')['candidate_count'],20)
  self.assertEqual(v.lookup(present='а',aorist='и',imperfect='е')['status'],'no_table_match')
  self.assertEqual(v.lookup(aorist='е')['status'],'clarify_input')
  self.assertEqual(v.lookup(imperfect='я')['status'],'clarify_input');self.assertEqual(v.lookup(present='я')['candidate_count'],0)
  self.assertEqual(v.lookup(aspect='ambiguous')['status'],'clarify_input');self.assertEqual(v.lookup(transitivity='ambiguous')['candidate_count'],0)
  self.assertEqual(v.lookup(aorist='unknown')['candidate_count'],40);self.assertEqual(v.lookup(aorist='Ø',aspect='unknown')['candidate_count'],4)
  for args in ({'present':'e'},{'aorist':'zero'},{'transitivity':True},{'aspect':'perfective\n'},{'present':'обича'},{'imperfect':'-а-'}):
   with self.assertRaises(ValueError):v.lookup(**args)
 def test_cli_mcp_same_results_and_paginated(self):
  c=Client();self.addCleanup(c.close);c.initialize();schemas={x['name']:x for x in c.request('tools/list')['result']['tools']};self.assertTrue(schemas['bg_verb_pattern']['annotations']['readOnlyHint']);self.assertNotIn('query',schemas['bg_verb_pattern']['inputSchema']['properties'])
  for kw in ({},{'present':'и'},{'present':'е','aorist':'о','imperfect':'а','aspect':'perfective','transitivity':'transitive'},{'aorist':'е'},{'aspect':'ambiguous'}):
   r=cli(**kw);self.assertEqual(r,v.lookup(**kw));rows=[];offset=0
   while offset is not None:
    data=c.call('bg_verb_pattern',limit=7,offset=offset,**kw)['result']['structuredContent'];self.assertEqual(data['metadata'],{k:x for k,x in r.items()if k!='results'});rows.extend(data['items']);offset=data['next_offset']
   self.assertEqual(rows,r['results'])
  for kw in ({'query':'обича'},{'present':None},{'aorist':'е\n'},{'transitivity':True},{'aspect':'bad'},{'offset':True}):
   self.assertEqual(c.call('bg_verb_pattern',**kw)['error']['code'],-32602)
 def test_mutable_returns_do_not_change_next_lookup(self):
  kw={'present':'е','aorist':'а','imperfect':'е','aspect':'imperfective','transitivity':'transitive'}
  a=v.lookup(**kw);a['results'][0]['profile']['passive_formant_nt_in_model']=False;a['source']['license']='invalid';v.load_reference()['classes'][0]['thematic_values']['present']='и'
  b=v.lookup(**kw);self.assertTrue(b['results'][0]['profile']['passive_formant_nt_in_model']);self.assertEqual(b['source']['license'],'CC BY 4.0');self.assertEqual(b['results'][0]['thematic_values']['present'],'е')
 def test_reference_tamper_fails_closed(self):
  source=ROOT/'references/VERB-THEMATIC-CLASSES-2024.json';d=json.loads(source.read_bytes());d['classes'][0]['thematic_values']['aorist']='и'
  with tempfile.TemporaryDirectory()as tmp:
   p=Path(tmp)/source.name;p.write_bytes(source.read_bytes());self.assertEqual(v.load_reference(p)['source']['license'],'CC BY 4.0');p.write_text(json.dumps(d,ensure_ascii=False),encoding='utf-8')
   with self.assertRaises(ValueError):v.load_reference(p)
if __name__=='__main__':unittest.main()
