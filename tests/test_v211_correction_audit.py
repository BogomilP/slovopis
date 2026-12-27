"""Exact in-place errata lineage, without a new numbered navigation claim."""
from pathlib import Path
import hashlib,json,shutil,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'references';sys.path.insert(0,str(ROOT/'scripts'))
from beron_coverage import load_audit,reference_ids,restore_v211_previous_cards
OLD='4e6d8231387d9de790358dc71d885d6c444d3363f6ab70e5c632f5576b2caa3f'
PRIOR='c2657809d9dd0094ced11a956a252d87fb835506c7e9f4a2ef544d45e1d6f760'
CURRENT='21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8'
LEDGER='CORRECTION-EPOCH-v211.json';LEDGER_SHA='25664af6d3227f644461b9b262b5329dbebc20845cbbf18b2d7c325587eb568d'
AUDIT='242fdbadcdbc60b0662e014d7ac8716ee0787e67289681ae7e2fae232e7be644'
HIST='HISTORICAL-RESTORE-v211.json.gz';HIST_SHA='6f56a1f2c801a5619689f47fa38102753513d89b139e481c96b33b61790610d1'
SCOPE='KNOWLEDGE-EDITION-v210-PATTERNS.json';SCOPE_SHA='e35ecf5ffe8d907ab37f3c1d662c9a47d51a3cbe090105abd14482b25d80a2bf'
def load(p):return json.loads(Path(p).read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
class CorrectionAudit(unittest.TestCase):
 def clone(self,d):
  b=Path(d);rr=b/'references';rr.mkdir();(b/'VERSION').write_text('0.21.1\n',encoding='ascii')
  for p in [*R.glob('BERON-*.json'),R/'editorial-cards.json',R/'TOPICS.json',R/'CORRECTION-EPOCH-v170.json',R/'CURATED-CASE-APPEND-v180.json',R/'FACT-CLOSURE-v200.json',R/LEDGER,R/SCOPE,R/HIST]:shutil.copyfile(p,rr/p.name)
  return b
 def test_exact_restoration_and_unchanged_numbered_coverage(self):
  cards=load(R/'editorial-cards.json');prior=restore_v211_previous_cards(cards,R);report=load_audit();old=load(R/'BERON-COVERAGE-v200.json')
  self.assertEqual(len(cards),len(prior));self.assertEqual(len(cards),637);self.assertEqual(sha(canon(prior)),PRIOR);self.assertEqual(sha(canon(cards)),CURRENT);self.assertEqual(sha((R/LEDGER).read_bytes()),LEDGER_SHA);self.assertEqual(sha((R/SCOPE).read_bytes()),SCOPE_SHA);self.assertEqual(sha((R/'BERON-COVERAGE.json').read_bytes()),AUDIT);self.assertEqual(sha((R/'BERON-COVERAGE-v200.json').read_bytes()),OLD)
  self.assertEqual(sha((R/HIST).read_bytes()),HIST_SHA)
  ledger=load(R/LEDGER);self.assertEqual(ledger['historical_restore_archive'],{'path':'references/'+HIST,'sha256':HIST_SHA,'normative_current_guidance':False,'ordinary_lookup_returns_old_bodies':False})
  for entry in ledger['replacements']:
   self.assertNotIn('prior_record',entry);self.assertEqual(entry['historical_record_archive'],'references/'+HIST)
   old_record=prior[entry['index']];old_hash=sha(json.dumps(old_record,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8'));self.assertEqual(old_hash,entry['prior_record_sha256'])
   self.assertNotIn(old_record['body'],(R/'BERON-COVERAGE.json').read_text(encoding='utf-8'));self.assertNotIn(old_record['body'],(ROOT/'BERON-COVERAGE.html').read_text(encoding='utf-8'))
  self.assertEqual([(i,c['id'])for i,c in enumerate(cards)if c!=prior[i]],[(170,'gram-count-broken'),(501,'gram-v110-reflexive-short-speaker')]);self.assertEqual(reference_ids(cards),reference_ids(prior))
  self.assertEqual(report['metrics'],old['metrics']);self.assertEqual(report['checked_utc'],old['checked_utc']);self.assertEqual(report['separate_source_crosswalk'],old['separate_source_crosswalk']);self.assertEqual(report['cards_with_direct_beron_main_url'],384)
  d=report['incremental_delta'];self.assertTrue(d['in_place_correction_epoch']);self.assertEqual(d['corrected_record_count'],2);self.assertEqual(d['new_cards'],0);self.assertEqual(d['existing_numbered_source_ids'],[491,540]);self.assertFalse(d['new_reference_ids']);self.assertFalse(d['promoted_pointer_ids']);self.assertTrue(report['navigation_snapshot_validation']['no_fresh_source_check'])
 def test_tampering_with_same_count_or_rehash_fails(self):
  with tempfile.TemporaryDirectory()as d:
   b=self.clone(d);rr=b/'references';p=rr/'BERON-COVERAGE.json';raw=p.read_bytes()
   for mode in ('prefix','corrected','reorder','old','ledger','scope','marker','count','date','fresh','new_ref','primary','whitespace'):
    with self.subTest(mode=mode):
     j=json.loads(raw);delta=j['incremental_delta'];q=None;backup=None
     try:
      if mode in ('prefix','corrected','reorder'):
       q=rr/'editorial-cards.json';backup=q.read_bytes();x=json.loads(backup)
       if mode=='reorder':x[170],x[501]=x[501],x[170]
       else:x[0 if mode=='prefix'else 501]['body']+=' changed'
       q.write_bytes(canon(x));j['input_sha256']['editorial-cards.json']=sha(q.read_bytes())
      elif mode in ('old','ledger','scope'):
       q=rr/({'old':'BERON-COVERAGE-v200.json','ledger':LEDGER,'scope':SCOPE}[mode]);backup=q.read_bytes();x=json.loads(backup)
       if mode=='old':x['snapshot_note']+=' changed'
       elif mode=='ledger':x['replacements'][0]['index']=171
       else:x['new_fact_count']=1
       q.write_bytes(canon(x));delta[{'old':'previous_audit_sha256','ledger':'correction_ledger_sha256','scope':'prior_feature_scope_sha256'}[mode]]=sha(q.read_bytes())
      elif mode=='marker':delta.pop('in_place_correction_epoch')
      elif mode=='count':delta['corrected_record_count']=3
      elif mode=='date':j['checked_utc']='2077-01-01T00:00:00+00:00'
      elif mode=='fresh':j['navigation_snapshot_validation']['no_fresh_source_check']=False
      elif mode=='new_ref':delta['new_reference_ids']=[{'id':540}]
      elif mode=='primary':j['cards_with_direct_beron_main_url']=383
      p.write_bytes(raw+b' ' if mode=='whitespace'else canon(j))
      with self.assertRaises(ValueError):load_audit(b)
     finally:
      p.write_bytes(raw)
      if q is not None:q.write_bytes(backup)
   self.assertEqual(load_audit(b)['edition'],'0.21.1')
   # Exercise the restore helper directly, without modifying the audit bytes:
   # archive corruption, absence, and rehashed compressed archive + ledger.
   import gzip
   q=rr/HIST;backup=q.read_bytes();lp=rr/LEDGER;lb=lp.read_bytes();cards=load(rr/'editorial-cards.json')
   for mode in ('damaged','missing','recompressed_rehashed'):
    with self.subTest(archive=mode):
     try:
      if mode=='damaged':q.write_bytes(backup[:-1])
      elif mode=='missing':q.unlink()
      else:
       x=json.loads(gzip.decompress(backup));x['records'][0]['historical_record']['body']+=' changed';q.write_bytes(gzip.compress(canon(x),mtime=0));led=json.loads(lb);led['historical_restore_archive']['sha256']=sha(q.read_bytes());lp.write_bytes(canon(led))
      with self.assertRaises(ValueError):restore_v211_previous_cards(cards,rr)
      with self.assertRaises(ValueError):load_audit(b)
     finally:q.write_bytes(backup);lp.write_bytes(lb)
   self.assertEqual(load_audit(b)['edition'],'0.21.1')
 def test_corrected_report_static_html_and_original_dates(self):
  h=(ROOT/'BERON-COVERAGE.html').read_text(encoding='utf-8');self.assertIn('267/339',h);self.assertIn('two in-place corrections',h);self.assertIn('No added cards, numbered navigation IDs',h);self.assertIn('One more card now has a primary official',h)
if __name__=='__main__':unittest.main()
