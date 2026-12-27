"""Active default correction guard, independent of natural-language ranking accuracy."""
from pathlib import Path
import gzip,hashlib,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import fact_coverage,intent
from test_mcp import Client
IDS=('gram-count-broken','gram-v110-reflexive-short-speaker')
def obsolete_sentence():
 p=ROOT/'references/HISTORICAL-RESTORE-v211.json.gz';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=='6f56a1f2c801a5619689f47fa38102753513d89b139e481c96b33b61790610d1';d=json.loads(gzip.decompress(raw));assert 'Historical opt-in' in d['purpose'];c=next(x['historical_record']for x in d['records']if x['id']==IDS[1]);sent=next(x for x in c['body'].split('. ')if x.startswith('При кратката форма'));return sent.rstrip('.')
def no_prior_record(x):
 if isinstance(x,dict):return 'prior_record' not in x and 'historical_record' not in x and all(no_prior_record(v)for v in x.values())
 if isinstance(x,list):return all(no_prior_record(v)for v in x)
 return True
class SafetyPatch(unittest.TestCase):
 def test_no_obsolete_body_in_current_active_formats(self):
  bad=obsolete_sentence();names=('references/editorial-cards.json','data/cards.js','data/intent.js','data/field-intent.js','references/FACT-COVERAGE.json','FACT-COVERAGE.html','BERON-COVERAGE.html','references/CORRECTION-EPOCH-v211.json','START.html')
  for n in names:
   with self.subTest(path=n):self.assertNotIn(bad,(ROOT/n).read_text(encoding='utf-8'))
  matrix=fact_coverage.load_matrix();self.assertTrue(no_prior_record(matrix['errata']));self.assertEqual(len(matrix['errata']),2)
 def test_current_exact_and_conflict_routes(self):
  bad=obsolete_sentence();cards={c['id']:c for c in json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))};c=Client();self.addCleanup(c.close);c.initialize()
  conflict='https://ibl.bas.bg/pishi_pravilno/toy-se-obadi-na-zhena-mu/'
  for cid in IDS:
   for q in (cid,'erratum:'+cid,cards[cid]['url'],*cards[cid]['supporting_urls']):
    with self.subTest(query=q):
     r=fact_coverage.lookup(q);rows=[z for z in r['results']if z.get('card_id')==cid];self.assertEqual(len(rows),1);self.assertEqual(rows[0]['correction']['corrected_record'],cards[cid]);self.assertTrue(no_prior_record(rows));self.assertNotIn(bad,json.dumps(rows,ensure_ascii=False));self.assertFalse(r['automatic_edit_authorized']);self.assertFalse(r['normative_correctness_assessed']);self.assertTrue(r['requires_context_verification']);w=c.call('bg_fact_coverage',query=q,limit=25)['result']['structuredContent'];self.assertNotIn(bad,json.dumps(w,ensure_ascii=False));self.assertTrue(no_prior_record(w))
  ret=fact_coverage.lookup(conflict)['results'];self.assertEqual(len(ret),1);self.assertEqual(ret[0]['source_role'],'historical_conflict_not_support');self.assertFalse(ret[0]['historical_conflict_is_normative_support']);self.assertTrue(no_prior_record(ret));self.assertNotIn(bad,json.dumps(ret,ensure_ascii=False));self.assertNotIn(conflict,cards[IDS[1]]['supporting_urls'])
if __name__=='__main__':unittest.main()
