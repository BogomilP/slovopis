import gzip,hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'tools'))
from terminology import terminology, data
from build_eurovoc import parse
class EuroVocTests(unittest.TestCase):
    def test_exact_bilingual(self):
        a=terminology('artificial intelligence')['results'][0]
        b=terminology('  ИЗКУСТВЕН ИНТЕЛЕКТ  ')['results'][0]
        self.assertEqual(a['uri'],'http://eurovoc.europa.eu/3030');self.assertEqual(a['uri'],b['uri']);self.assertEqual(a['score'],100);self.assertEqual(a['labels']['bg']['preferred'],['изкуствен интелект'])
        self.assertFalse(a['provenance']['official_beron']);self.assertIn('COM_REUSE',a['provenance']['license'])
    def test_alternative_label_not_preferred(self):
        a=terminology('електронно управление')['results'][0]
        self.assertEqual(a['uri'],'http://eurovoc.europa.eu/6894');self.assertEqual(a['score'],96);self.assertEqual(a['matched_labels'][0]['label_type'],'alternative');self.assertEqual(a['labels']['bg']['preferred'],['електронно правителство'])
    def test_uri_and_raw_links(self):
        a=terminology('http://eurovoc.europa.eu/5263',1)['results'][0]
        self.assertEqual(a['score'],110);self.assertIn('http://eurovoc.europa.eu/2737',a['broader']);self.assertIn('http://eurovoc.europa.eu/100254',a['schemes'])
    def test_multiword_preferred(self):
        a=terminology('public procurement',1)['results'][0];self.assertEqual(a['labels']['bg']['preferred'],['обществени поръчки']);self.assertEqual(a['uri'],'http://eurovoc.europa.eu/c_4c7717f3')
    def test_no_match_and_bounds(self):
        self.assertEqual(terminology('zzzzz nonsense')['results'],[]);self.assertEqual(terminology('')['results'],[])
        for q,n in [(None,2),('x'*301,2),('test',0),('test',101),('test',True)]:
            with self.assertRaises(ValueError):terminology(q,n)
    def test_full_source_counts(self):
        records,*_=data();self.assertEqual(len(records),7536);self.assertEqual(len({r['uri'] for r in records}),7536)
        self.assertEqual(sum(bool(r['labels']['bg']['preferred']) for r in records),7499)
        self.assertEqual(sum(len(r['labels']['en']['alternative']) for r in records),9916)
        self.assertTrue(all(set(r['labels'])=={'bg','en'} and set(r)=={'uri','labels','broader','schemes'} for r in records))
    def test_data_and_browser_match(self):
        folder=ROOT/'data/supplements/eurovoc';dest=folder/'concepts-bg-en.jsonl.gz';report=json.loads((folder/'build-report.json').read_text());raw=gzip.decompress(dest.read_bytes())
        self.assertEqual(hashlib.sha256(dest.read_bytes()).hexdigest(),report['subset_sha256']);self.assertEqual(hashlib.sha256(raw).hexdigest(),report['uncompressed_sha256'])
        wrapper=(folder/'browser.js').read_text();payload=json.loads(wrapper[wrapper.index('{'):wrapper.rindex('}')+1]);self.assertEqual(payload[dest.name].encode(),raw)
    def test_reject_dtd(self):
        for raw in [b'<!DOCTYPE foo [<!ENTITY x SYSTEM "file:///etc/passwd">]><foo>&x;</foo>',b'<!ENTITY xx "test">',b'\x00<foo>']:
            with self.assertRaises(ValueError):parse(raw)
if __name__=='__main__':unittest.main()
