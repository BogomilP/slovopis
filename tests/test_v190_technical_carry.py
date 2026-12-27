"""Exact unchanged v0.18 corpus and audit lineage, including adversarial metadata tampering."""
from pathlib import Path
from historical_corpus import historical_v200
import hashlib,json,shutil,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'references';sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'tools'))
from beron_coverage import load_audit
from build_beron_coverage import run
OLD='daa569d0d5e483c724c18fdceac5e12f7ec13c4701cda88bb596e2c3c35ecd91'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
class TechnicalCarry(unittest.TestCase):
 def clone(self,d):
  b=Path(d);rr=b/'references';rr.mkdir();shutil.copyfile(ROOT/'VERSION',b/'VERSION')
  for p in [*R.glob('BERON-*.json'),R/'editorial-cards.json',R/'TOPICS.json',R/'CORRECTION-EPOCH-v170.json',R/'CURATED-CASE-APPEND-v180.json']:shutil.copyfile(p,rr/p.name)
  (rr/'editorial-cards.json').write_bytes(canon(historical_v200()[:626]));(b/'VERSION').write_text('0.19.0\n',encoding='ascii');shutil.copyfile(rr/'BERON-COVERAGE-v190.json',rr/'BERON-COVERAGE.json')
  return b
 def test_exact_prior_archive_and_current_no_fresh_claim(self):
  with tempfile.TemporaryDirectory() as d:r=load_audit(self.clone(d))
  raw=(R/'BERON-COVERAGE-v180.json').read_bytes();old=json.loads(raw);self.assertEqual(sha(raw),OLD);self.assertEqual(r['edition'],'0.19.0');self.assertEqual(r['metrics'],old['metrics']);self.assertEqual(r['input_sha256'],old['input_sha256']);self.assertEqual(r['checked_utc'],old['checked_utc']);self.assertEqual(r['separate_source_crosswalk'],old['separate_source_crosswalk']);d=r['incremental_delta'];self.assertTrue(d['technical_review_carry_unchanged']);self.assertTrue(d['carry_forward_unchanged']);self.assertEqual(d['previous_source_check_edition'],'0.17.0');self.assertEqual(d['new_reference_ids'],[]);self.assertEqual(d['promoted_pointer_ids'],[]);self.assertEqual(d['previous_audit_sha256'],OLD)
 def test_hash_pinned_archive_and_inherited_claim_tamper(self):
  for mode in ('old_rehashed','card_rehashed','marker','carry_marker','false_fresh','false_independence','false_targeted','wrong_date','wrong_previous','crosswalk','scope_count'):
   with self.subTest(mode=mode),tempfile.TemporaryDirectory()as d:
    b=self.clone(d);rr=b/'references';p=rr/'BERON-COVERAGE.json';j=json.loads(p.read_bytes());delta=j['incremental_delta'];v=j['navigation_snapshot_validation']
    if mode=='old_rehashed':
     q=rr/'BERON-COVERAGE-v180.json';x=json.loads(q.read_bytes());x['snapshot_note']+=' changed';q.write_bytes(canon(x));delta['previous_audit_sha256']=sha(q.read_bytes())
    elif mode=='card_rehashed':
     q=rr/'editorial-cards.json';x=json.loads(q.read_bytes());x[-1]['body']+=' changed';q.write_bytes(canon(x));j['input_sha256']['editorial-cards.json']=sha(q.read_bytes())
    elif mode=='marker':delta.pop('technical_review_carry_unchanged')
    elif mode=='carry_marker':delta['carry_forward_unchanged']=False
    elif mode=='false_fresh':v['no_fresh_source_check']=False
    elif mode=='false_independence':v['independent_metadata_count_check']=True
    elif mode=='false_targeted':v['targeted_exact_reference_verification']=True
    elif mode=='wrong_date':j['checked_utc']='2077-01-01T00:00:00+00:00'
    elif mode=='wrong_previous':delta['previous_source_check_edition']='0.18.0'
    elif mode=='crosswalk':j['separate_source_crosswalk']['bridge_only_ids']+=1
    else:j['items'][0]['label_bg']+=' changed'
    p.write_bytes(canon(j));
    with self.assertRaises(ValueError):load_audit(b)
 def test_html_exact_current_lineage(self):
  with tempfile.TemporaryDirectory()as d:
   b=self.clone(d);run(b);h=(b/'BERON-COVERAGE.html').read_text(encoding='utf-8');self.assertEqual(sha(h.encode()),'68ba0619610cf780b6ca7251be3b48580ac30636318f31e1bc58a10bb692c2d8');self.assertIn('exact v0.18 card corpus and dated audit carried forward',h);self.assertIn('targeted /840 verification in v0.17.0',h);self.assertIn('not new numbered rule-navigation references or a fresh count',h);self.assertNotIn('<script',h)
if __name__=='__main__':unittest.main()
