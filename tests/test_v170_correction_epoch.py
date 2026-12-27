"""Exact correction epoch, historical recursion and narrow targeted source verification."""
from pathlib import Path
import hashlib,json,shutil,sys,tempfile,unittest,copy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from beron_coverage import load_audit,reference_ids
from historical_corpus import historical_v170
R=ROOT/'references'
CARD_SHA='48614ed11835f14fa7d323abbdde1da7845a54b3a17ff209c4de158d5c741883'
OLD_SHA='337245af6173e44b29510dcd8f7d28f1f20c67389846c2639a719b4cadbae27f'
OLD_AUDIT_SHA='feef56ccdeb335d8747751d1cbe0c38695ea6ec257ebbec6fc2392440810f8d4'
LEDGER='CORRECTION-EPOCH-v170.json'
OBS='BERON-TARGETED-OBSERVATION-v170.json'
METRICS={'navigation_nodes':339,'cited_cards_ids':264,'cited_cards_or_topics_ids':267,'content_nodes':321,'cited_content_ids':263,'leaf_nodes':266,'cited_leaf_ids':246}
def digest(data):return hashlib.sha256(data).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
class EpochTests(unittest.TestCase):
 def clone(self,d):
  b=Path(d);rr=b/'references';rr.mkdir();shutil.copyfile(ROOT/'VERSION',b/'VERSION')
  for p in list(R.glob('BERON-*.json'))+[R/'editorial-cards.json',R/'TOPICS.json',R/LEDGER]:shutil.copyfile(p,rr/p.name)
  (b/'VERSION').write_text('0.17.0\n',encoding='ascii');(rr/'editorial-cards.json').write_bytes(canon(historical_v170()));shutil.copyfile(rr/'BERON-COVERAGE-v170.json',rr/'BERON-COVERAGE.json')
  return b
 def test_latest_validates_exact_new_source_and_historical_ledger(self):
  with tempfile.TemporaryDirectory() as d:r=load_audit(self.clone(d))
  self.assertEqual(r['edition'],'0.17.0');self.assertEqual(r['metrics'],METRICS)
  self.assertTrue(r['incremental_delta']['corrected_corpus_epoch']);self.assertEqual(r['incremental_delta']['new_reference_ids'],[{'id':840,'root_id':818,'source_url':'https://beron.mon.bg/rechnik/840','content_node':True,'leaf_node':False}]);self.assertEqual(r['incremental_delta']['promoted_pointer_ids'],[])
  self.assertEqual(digest((R/'BERON-COVERAGE-v160.json').read_bytes()),OLD_AUDIT_SHA);self.assertEqual(r['previous_edition'],'0.16.0');self.assertEqual(r['input_sha256']['editorial-cards.json'],CARD_SHA)
  v=r['navigation_snapshot_validation'];self.assertFalse(v['independent_metadata_count_check']);self.assertFalse(v['no_fresh_source_check']);self.assertTrue(v['targeted_exact_reference_verification']);self.assertTrue(v['inherited_independent_metadata_count_check'])
 def test_reconstruct_previous_bytes_for_all_existing_historical_checks(self):
  from beron_coverage import reconstruct_v160_corpus
  current=historical_v170();old=reconstruct_v160_corpus(current,R)
  self.assertEqual(digest(canon(old)),OLD_SHA);self.assertEqual(len(old),600);self.assertEqual(len(current),614)
  self.assertEqual([x['id']for x in old],[x['id']for x in current[:600]])
  self.assertEqual({a['id']for a,b in zip(old,current)if a!=b},{'tag','gram-v110-article-direct-address'})
  self.assertEqual(reference_ids(current)-reference_ids(old),{840})
  with tempfile.TemporaryDirectory() as d:
   b=self.clone(d);(b/'VERSION').write_text('0.16.0\n',encoding='ascii');(b/'references/editorial-cards.json').write_bytes(canon(old));shutil.copyfile(b/'references/BERON-COVERAGE-v160.json',b/'references/BERON-COVERAGE.json');self.assertEqual(load_audit(b)['edition'],'0.16.0')
 def test_current_html_describes_targeted_nonterminal_and_inherited_crosswalk(self):
  sys.path.insert(0,str(ROOT/'tools'));from build_beron_coverage import run
  with tempfile.TemporaryDirectory()as d:
   b=self.clone(d);run(b);html=(b/'BERON-COVERAGE.html').read_text(encoding='utf-8')
   self.assertEqual(digest(html.encode()),'42b847f328c4ebc8a5ef8a7a6c55d790aa792071ffccea1ccbc45af2ec39a93a')
   self.assertIn('267/339',html);self.assertIn('263/321',html);self.assertIn('246/266',html)
   self.assertIn('one newly cited exact nonterminal reference',html);self.assertIn('no new independent full-navigation count',html)
   self.assertIn('v0.14.0 crosswalk is inherited unchanged',html)
   self.assertNotIn('independent in-memory metadata-only count consistency check confirms',html)
   self.assertNotIn('<script',html)
 def test_tampered_current_records_rejected_even_rehashed(self):
  for mode in ('unreviewed-old','reviewed-current','append','reordered','duplicate','removed'):
   with self.subTest(mode=mode),tempfile.TemporaryDirectory()as d:
    b=self.clone(d);p=b/'references/editorial-cards.json';cards=json.loads(p.read_bytes())
    if mode=='unreviewed-old':cards[0]['body']+=' changed'
    elif mode=='reviewed-current':next(x for x in cards if x['id']=='tag')['body']+=' changed'
    elif mode=='append':cards[-1]['body']+=' changed'
    elif mode=='reordered':cards[0],cards[1]=cards[1],cards[0]
    elif mode=='duplicate':cards[-1]['id']=cards[-2]['id']
    else:cards.pop();
    p.write_bytes(canon(cards));a=b/'references/BERON-COVERAGE.json';j=json.loads(a.read_bytes());j['input_sha256']['editorial-cards.json']=digest(p.read_bytes());a.write_bytes(canon(j))
    with self.assertRaises(ValueError):load_audit(b)
 def test_tampered_ledger_observation_and_archive_rejected_even_rehashed(self):
  for mode in ('ledger','observation','archive','crosswalk'):
   with self.subTest(mode=mode),tempfile.TemporaryDirectory()as d:
    b=self.clone(d);rr=b/'references';a=rr/'BERON-COVERAGE.json';j=json.loads(a.read_bytes())
    if mode=='ledger':p=rr/LEDGER;k=json.loads(p.read_bytes());k['corrections'][0]['original_index']+=1;field='correction_ledger_sha256'
    elif mode=='observation':p=rr/OBS;k=json.loads(p.read_bytes());k['leaf_node']=True;field='targeted_source_observation_sha256'
    elif mode=='archive':p=rr/'BERON-COVERAGE-v160.json';k=json.loads(p.read_bytes());k['snapshot_note']+=' changed';field='previous_audit_sha256'
    else:p=rr/'BERON-SOURCE-CROSSWALK.json';k=json.loads(p.read_bytes());k['rows'][0]['scope_note_bg']+=' changed';field=None
    p.write_bytes(canon(k))
    if field:j['incremental_delta'][field]=digest(p.read_bytes())
    else:j['separate_source_crosswalk']['sha256']=digest(p.read_bytes())
    a.write_bytes(canon(j))
    with self.assertRaises(ValueError):load_audit(b)
 def test_tampered_epoch_markers_and_verification_rejected(self):
  for mode in ('missing','false','both','wrong-delta','wrong-root','wrong-leaf','wrong-independence','wrong-date','crosswalk'):
   with self.subTest(mode=mode),tempfile.TemporaryDirectory()as d:
    b=self.clone(d);p=b/'references/BERON-COVERAGE.json';j=json.loads(p.read_bytes());delta=j['incremental_delta'];v=j['navigation_snapshot_validation']
    if mode=='missing':delta.pop('corrected_corpus_epoch')
    elif mode=='false':delta['corrected_corpus_epoch']=False
    elif mode=='both':delta['non_beron_append_unchanged']=True
    elif mode=='wrong-delta':delta['new_reference_ids']=[]
    elif mode=='wrong-root':delta['new_reference_ids'][0]['root_id']=1213
    elif mode=='wrong-leaf':delta['new_reference_ids'][0]['leaf_node']=True
    elif mode=='wrong-independence':v['independent_metadata_count_check']=True
    elif mode=='wrong-date':j['checked_utc']='2077-01-01T00:00:00+00:00'
    else:j['separate_source_crosswalk']['bridge_only_ids']+=1
    p.write_bytes(canon(j));
    with self.assertRaises(ValueError):load_audit(b)

if __name__=='__main__':unittest.main()
