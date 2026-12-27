"""Append-only case evidence across the immutable v0.17 correction epoch."""
from pathlib import Path
from historical_corpus import historical_v200
import hashlib,json,shutil,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'references';sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'tools'))
from beron_coverage import load_audit,reference_ids,reconstruct_v160_corpus
from build_beron_coverage import run
OLD='48614ed11835f14fa7d323abbdde1da7845a54b3a17ff209c4de158d5c741883';NEW='4e9b7bfef2aa06ed0d6841d9a7095c5055e49c123eb3d07239eb4e682b16a807';OLD_AUDIT='f3faf6c11dca29c7142384a441918f068b2e64792b912208c52101ae350430ab'
LEDGER='CURATED-CASE-APPEND-v180.json';LEDGER_SHA='f262f800917216aac7a0a15bcd637c4ec3f84cdfd93eb1c76847bda58d39d964'
METRICS={'navigation_nodes':339,'cited_cards_ids':264,'cited_cards_or_topics_ids':267,'content_nodes':321,'cited_content_ids':263,'leaf_nodes':266,'cited_leaf_ids':246}
def load(p):return json.loads(Path(p).read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
class V180Audit(unittest.TestCase):
 def clone(self,d):
  b=Path(d);rr=b/'references';rr.mkdir();shutil.copyfile(ROOT/'VERSION',b/'VERSION')
  for p in [*R.glob('BERON-*.json'),R/'editorial-cards.json',R/'TOPICS.json',R/'CORRECTION-EPOCH-v170.json',R/LEDGER]:shutil.copyfile(p,rr/p.name)
  (rr/'editorial-cards.json').write_bytes(canon(historical_v200()[:626]));(b/'VERSION').write_text('0.18.0\n',encoding='ascii');shutil.copyfile(rr/'BERON-COVERAGE-v180.json',rr/'BERON-COVERAGE.json')
  return b
 def test_latest_archive_lineage_unchanged_rule_navigation(self):
  with tempfile.TemporaryDirectory() as d:r=load_audit(self.clone(d))
  self.assertEqual(r['edition'],'0.18.0');self.assertEqual(r['metrics'],METRICS);self.assertEqual(r['original_card_count'],626)
  self.assertEqual(sha((R/'BERON-COVERAGE-v170.json').read_bytes()),OLD_AUDIT);old=load(R/'BERON-COVERAGE-v170.json');self.assertEqual(r['checked_utc'],old['checked_utc']);self.assertEqual(r['metrics'],old['metrics'])
  d=r['incremental_delta'];self.assertTrue(d['rule_navigation_append_unchanged']);self.assertEqual(d['appended_case_count'],12);self.assertEqual(d['appended_beron_lexical_primary_count'],1);self.assertEqual(d['new_reference_ids'],[]);self.assertEqual(d['promoted_pointer_ids'],[]);self.assertEqual(d['previous_source_check_edition'],'0.17.0');self.assertFalse(d['previous_audit_was_carry_forward'])
  v=r['navigation_snapshot_validation'];self.assertTrue(v['no_fresh_source_check']);self.assertFalse(v['targeted_exact_reference_verification']);self.assertFalse(v['independent_metadata_count_check']);self.assertTrue(v['inherited_independent_metadata_count_check']);self.assertEqual(r['separate_source_crosswalk'],old['separate_source_crosswalk'])
  cards=historical_v200()[:626];self.assertEqual(sha(canon(cards)),NEW);self.assertEqual(sha(canon(cards[:614])),OLD);self.assertEqual(reference_ids(cards),reference_ids(cards[:614]));self.assertEqual(len(reconstruct_v160_corpus(cards[:614],R)),600);self.assertEqual(sha((R/LEDGER).read_bytes()),LEDGER_SHA)
 def test_current_lexeme_is_not_a_numbered_rule(self):
  cards=historical_v200()[:626];lex=[c for c in cards[614:]if c['url'].startswith('https://beron.mon.bg/leksema/')];self.assertEqual([x['id']for x in lex],['gram-v180-conditional-person-agreement']);self.assertFalse(reference_ids(cards[614:]));self.assertEqual(lex[0]['url'],'https://beron.mon.bg/leksema/ef5db6d4523eec4d1bc618d27e7f2940')
 def test_tamper_fails_even_rehashing_immediate_inputs(self):
  modes=('ledger','previous','card_old','card_new','source','marker','lexical_count','fresh_check_claim','targeted_claim','date','crosswalk','new_reference','prior_epoch_marker')
  for mode in modes:
   with self.subTest(mode=mode),tempfile.TemporaryDirectory()as d:
    b=self.clone(d);rr=b/'references';report=rr/'BERON-COVERAGE.json';j=load(report);delta=j['incremental_delta']
    if mode=='ledger':p=rr/LEDGER;k=load(p);k['appended_ids'][0]='bogus';p.write_bytes(canon(k));delta['case_append_ledger_sha256']=sha(p.read_bytes())
    elif mode in ('previous','prior_epoch_marker'):
     p=rr/'BERON-COVERAGE-v170.json';k=load(p)
     if mode=='previous':k['snapshot_note']+=' changed'
     else:k['incremental_delta']['corrected_corpus_epoch']=False
     p.write_bytes(canon(k));delta['previous_audit_sha256']=sha(p.read_bytes())
    elif mode in ('card_old','card_new','source'):
     p=rr/'editorial-cards.json';cards=load(p)
     if mode=='source':cards[-1]['url']='https://evil.example/grammar'
     else:cards[0 if mode=='card_old' else -1]['body']+=' changed'
     p.write_bytes(canon(cards));j['input_sha256']['editorial-cards.json']=sha(p.read_bytes())
    elif mode=='marker':delta.pop('rule_navigation_append_unchanged')
    elif mode=='lexical_count':delta['appended_beron_lexical_primary_count']=0
    elif mode=='fresh_check_claim':j['navigation_snapshot_validation']['no_fresh_source_check']=False
    elif mode=='targeted_claim':j['navigation_snapshot_validation']['targeted_exact_reference_verification']=True
    elif mode=='date':j['checked_utc']='2077-01-01T00:00:00+00:00'
    elif mode=='crosswalk':j['separate_source_crosswalk']['bridge_only_ids']+=1
    else:delta['new_reference_ids']=[{'id':840,'root_id':818,'source_url':'https://beron.mon.bg/rechnik/840','content_node':True,'leaf_node':False}]
    report.write_bytes(canon(j));
    with self.assertRaises(ValueError):load_audit(b)
 def test_html_distinguishes_lexical_source_from_nav_check(self):
  with tempfile.TemporaryDirectory()as d:
   b=self.clone(d);run(b);html=(b/'BERON-COVERAGE.html').read_text(encoding='utf-8');self.assertEqual(sha(html.encode()),'7eb156f44d5b0fabd8efbe865fe8734844b1f799d5d97bc2ad6c1f86416d4b18');self.assertIn('267/339',html);self.assertIn('12 original source-reviewed case notes',html);self.assertIn('one verified official lexical example',html);self.assertIn('no new numbered rule-navigation reference',html);self.assertIn('The separate v0.14.0 crosswalk is inherited unchanged.',html);self.assertNotIn('independent metadata observation through v0.17.0',html);self.assertNotIn('<script',html)
if __name__=='__main__':unittest.main()
