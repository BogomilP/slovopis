"""Offline historic IATE literal subset, preservation and lookup checks."""
import collections,gzip,hashlib,json,re,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tools')]
from iate_terms import DATA,iate_terms
from build_iate import build,Reader,valid_label,DOMAIN,ENTRY

REPORT=DATA.parent/'build-report.json'
RAW=ROOT/'source-downloads'/'iate'/'full-tbx.zip'

class TestIATE(unittest.TestCase):
 def test_source_data_counts_schema_and_flags(self):
    report=json.loads(REPORT.read_text(encoding='utf-8'));self.assertEqual(report['source_archive_date'],'2019-02-26')
    self.assertEqual(DATA.stat().st_size,1665135)
    self.assertEqual(hashlib.sha256(DATA.read_bytes()).hexdigest(),'a2ab403e33fd81bae43752d6e07bb4fc0f3d6e0e45b537cf0206c31dbacb5fbe')
    self.assertEqual(report['derived_sha256'],hashlib.sha256(DATA.read_bytes()).hexdigest())
    with gzip.open(DATA,'rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
    self.assertEqual(len(rows),37036);self.assertEqual(len({r['id'] for r in rows}),37036)
    self.assertEqual(sum(bool(r['terms']['en']) for r in rows),36249)
    self.assertEqual(sum(len(r['terms']['bg']) for r in rows),45561)
    self.assertEqual(sum(len(r['terms']['en']) for r in rows),58271)
    self.assertEqual(sum(len(r['domains']) for r in rows),37036)
    flags=collections.Counter()
    for r in rows:
        self.assertEqual(set(r),{'id','domains','terms'});self.assertTrue(ENTRY.fullmatch(r['id']))
        self.assertTrue(all(DOMAIN.fullmatch(x) for x in r['domains']))
        self.assertEqual(set(r['terms']),{'bg','en'});self.assertTrue(r['terms']['bg'])
        for lang,t in r['terms'].items():
            for term in t:
                self.assertTrue(set(term)<={'label','status','type','reliability','part_of_speech'})
                self.assertTrue(valid_label(term['label']))
                if 'reliability' in term:self.assertIn(term['reliability'],{'1','2','3','4'})
                if 'status' in term:flags[term['status']]+=1
    self.assertTrue(all(k.endswith('-admn-sts') for k in flags))
    self.assertIn('preferredTerm-admn-sts',flags);self.assertIn('deprecatedTerm-admn-sts',flags)
    self.assertEqual(report['counts']['all_concepts'],934921)
 def test_exact_bilingual_and_original_case(self):
    r=iate_terms('ARTIFICIAL INTELLIGENCE')['results']
    self.assertEqual(len(r),1);self.assertEqual(r[0]['id'],'IATE-3571274')
    self.assertIn({'label':'изкуствен интелект','reliability':'3','type':'fullForm'},r[0]['terms']['bg'])
    self.assertEqual(r[0]['match'],'exact label')
    self.assertEqual(iate_terms('изкуствен интелект')['results'][0]['id'],r[0]['id'])
    self.assertEqual(iate_terms('IATE-3571274')['results'][0]['match'],'concept ID')
    r=iate_terms('data protection')['results'][0]
    self.assertEqual(r['terms']['bg'][0]['label'],'Защита на личните данни')
    self.assertEqual(r['terms']['en'][0]['label'],'Data Protection')
    self.assertEqual(r['terms']['bg'][0]['reliability'],'4')
    self.assertEqual(r['domains'],['0421, 1006'])
 def test_ambiguity_and_partial_token_sequence(self):
    rows=iate_terms('съдебно решение')['results']
    self.assertEqual({x['id'] for x in rows},{'IATE-767432','IATE-3577449'})
    rows=iate_terms('renewable sources')['results']
    self.assertTrue(rows)
    self.assertTrue(any(x['id']=='IATE-1691552' for x in rows))
    self.assertTrue(all(x['match']=='literal token sequence' for x in rows))
 def test_source_caveat_and_no_results(self):
    for q in ['', 'zzqx_no_such_term','../../private','unknown phrase without meaning']:
        self.assertEqual(iate_terms(q)['results'],[])
    r=iate_terms('renewable energy')
    self.assertIn('Historical',r['caution']);self.assertIn('2019',r['caution'])
    self.assertTrue(all('COM_REUSE' in x['provenance']['license'] and not x['provenance']['official_beron'] for x in r['results']))
 def test_fail_closed_and_xml_entity_policy(self):
    with self.assertRaisesRegex(ValueError,'SHA-256'):build(DATA,DATA.parent)
    for args in [('martif','TBXcoreStructV02.dtd',None,1),('martif','https://invalid.test/dtd',None,0)]:
        with self.assertRaisesRegex(ValueError,'DTD'):Reader(lambda _:None).doctype(*args)
    with self.assertRaisesRegex(ValueError,'Entity'):Reader(lambda _:None).forbidden()
    for t in ['a@b.eu','https://example.test','two\nlines','x'*321,'\x00']:
        self.assertFalse(valid_label(t))
 @unittest.skipUnless(RAW.is_file(),'Raw pinned archive is kept outside distribution')
 def test_rebuild_byte_reproducibility(self):
    with tempfile.TemporaryDirectory() as d:
        r=build(RAW,Path(d));self.assertEqual(r,json.loads(REPORT.read_text(encoding='utf-8')))
        self.assertEqual((Path(d)/DATA.name).read_bytes(),DATA.read_bytes())

if __name__=='__main__':unittest.main()
