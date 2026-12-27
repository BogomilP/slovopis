"""Verify the fixed v0.19 prefix and reject rehashed v0.20 audit tampering."""
from pathlib import Path
import hashlib,json,shutil,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'references';sys.path.insert(0,str(ROOT/'scripts'))
from beron_coverage import load_audit,reference_ids,restore_v211_previous_cards
OLD='48f9c5fc0e21198070b064edd23618147f8684bb58a9607c922c08d7a4f22c10'
PREFIX='4e9b7bfef2aa06ed0d6841d9a7095c5055e49c123eb3d07239eb4e682b16a807'
CURRENT='c2657809d9dd0094ced11a956a252d87fb835506c7e9f4a2ef544d45e1d6f760'
LEDGER='FACT-CLOSURE-v200.json';LEDGER_SHA='0a2bd38f21428814963f3887daff40b68422942ed6d169c5e3a517c10a47e8f4'
def load(p):return json.loads(Path(p).read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
class V200Audit(unittest.TestCase):
 def clone(self,d):
  b=Path(d);rr=b/'references';rr.mkdir();(b/'VERSION').write_text('0.20.0\n',encoding='ascii')
  for p in [*R.glob('BERON-*.json'),R/'editorial-cards.json',R/'TOPICS.json',R/'CORRECTION-EPOCH-v170.json',R/'CURATED-CASE-APPEND-v180.json',R/LEDGER]:shutil.copyfile(p,rr/p.name)
  (rr/'editorial-cards.json').write_bytes(canon(restore_v211_previous_cards(load(R/'editorial-cards.json'),R)));shutil.copyfile(rr/'BERON-COVERAGE-v200.json',rr/'BERON-COVERAGE.json')
  return b
 def test_exact_append_and_inherited_claim(self):
  with tempfile.TemporaryDirectory()as d:r=load_audit(self.clone(d))
  old=load(R/'BERON-COVERAGE-v190.json');cards=restore_v211_previous_cards(load(R/'editorial-cards.json'),R);ledger=load(R/LEDGER)
  self.assertEqual(len(cards),637);self.assertEqual(len({c['id']for c in cards}),637);self.assertEqual(sha(canon(cards[:626])),PREFIX);self.assertEqual(sha(canon(cards)),CURRENT);self.assertEqual(sha((R/'BERON-COVERAGE-v190.json').read_bytes()),OLD);self.assertEqual(sha((R/LEDGER).read_bytes()),LEDGER_SHA)
  self.assertEqual(ledger['appended_card_ids'],[c['id']for c in cards[626:]]);self.assertEqual(len(ledger['closed_selected_checks']),10);self.assertFalse(reference_ids(cards[626:]));self.assertEqual(r['edition'],'0.20.0');self.assertEqual(r['metrics'],old['metrics']);self.assertEqual(r['checked_utc'],old['checked_utc']);self.assertEqual(r['separate_source_crosswalk'],old['separate_source_crosswalk']);d=r['incremental_delta'];self.assertTrue(d['ledger_gap_append_unchanged']);self.assertEqual(d['appended_case_count'],11);self.assertEqual(d['closed_selected_checks'],10);self.assertEqual(d['previous_audit_sha256'],OLD);self.assertEqual(d['previous_source_check_edition'],'0.17.0');self.assertTrue(r['navigation_snapshot_validation']['no_fresh_source_check'])
 def test_rehashed_tampering_and_false_claims_fail(self):
  for mode in ('prefix','new_card','new_source','prior','ledger','count','closed_checks','marker','fake_fresh','fake_targeted','date','crosswalk','new_ref','wrong_prior_edition'):
   with self.subTest(mode=mode),tempfile.TemporaryDirectory()as d:
    b=self.clone(d);rr=b/'references';p=rr/'BERON-COVERAGE.json';j=load(p);delta=j['incremental_delta']
    if mode in ('prefix','new_card','new_source'):
     q=rr/'editorial-cards.json';x=load(q)
     if mode=='new_source':x[-1]['url']='https://beron.mon.bg/rechnik/840'
     else:x[0 if mode=='prefix' else -1]['body']+=' changed'
     q.write_bytes(canon(x));j['input_sha256']['editorial-cards.json']=sha(q.read_bytes())
    elif mode=='prior':
     q=rr/'BERON-COVERAGE-v190.json';x=load(q);x['snapshot_note']+=' changed';q.write_bytes(canon(x));delta['previous_audit_sha256']=sha(q.read_bytes())
    elif mode=='ledger':
     q=rr/LEDGER;x=load(q);x['closed_selected_checks'][0]['check_id']='fake';q.write_bytes(canon(x));delta['fact_closure_ledger_sha256']=sha(q.read_bytes())
    elif mode=='count':delta['appended_case_count']=10
    elif mode=='closed_checks':delta['closed_selected_checks']=11
    elif mode=='marker':delta.pop('ledger_gap_append_unchanged')
    elif mode=='fake_fresh':j['navigation_snapshot_validation']['no_fresh_source_check']=False
    elif mode=='fake_targeted':j['navigation_snapshot_validation']['targeted_exact_reference_verification']=True
    elif mode=='date':j['checked_utc']='2077-01-01T00:00:00+00:00'
    elif mode=='crosswalk':j['separate_source_crosswalk']['bridge_only_ids']+=1
    elif mode=='new_ref':delta['new_reference_ids']=[{'id':840}]
    else:delta['previous_source_check_edition']='0.19.0'
    p.write_bytes(canon(j))
    with self.assertRaises(ValueError):load_audit(b)
if __name__=='__main__':unittest.main()
