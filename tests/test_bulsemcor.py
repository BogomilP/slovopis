"""Offline corpus derivative integrity and aggregate lookup regression."""
import collections,gzip,hashlib,json,re,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tools')]
from sense_context import DATA,sense_context
from build_bulsemcor import build,aggregate

REPORT=DATA.parent/'build-report.json'
RAW=ROOT/'source-downloads'/'bulsemcor'/'BulSemCor-20230103.zip'

class TestBulSemCor(unittest.TestCase):
    def test_digest_rows_counts_and_schema(self):
        meta=json.loads(REPORT.read_text(encoding='utf-8'))
        self.assertEqual(hashlib.sha256(DATA.read_bytes()).hexdigest(),meta['derived_sha256'])
        self.assertEqual(DATA.stat().st_size,335956)
        with gzip.open(DATA,'rt',encoding='utf-8') as f:
            self.assertEqual(f.readline().rstrip('\n'),'kind\tlemma\tsurface\tsense_id\twordnet_id\tcount')
            rows=[r.rstrip('\n').split('\t') for r in f]
        self.assertEqual(len(rows),25540)
        self.assertEqual(len({tuple(r[:-1]) for r in rows}),25540)
        self.assertEqual(collections.Counter(r[0] for r in rows),{'single':23147,'mwe':2393})
        self.assertEqual(sum(int(r[-1]) for r in rows),75098)
        self.assertEqual(sum(int(r[-1]) for r in rows if r[0]=='single'),71396)
        self.assertEqual(sum(int(r[-1]) for r in rows if r[0]=='mwe'),3702)
        self.assertEqual(len({r[1] for r in rows}),11308)
        self.assertEqual(len({r[2] for r in rows}),19427)
        self.assertEqual(len({r[3] for r in rows}),12276)
        self.assertEqual(len({r[4] for r in rows}),12249)
        self.assertEqual(rows,sorted(rows,key=lambda r:tuple(r[:-1])))
        for kind,lemma,surface,sense,wn,count in rows:
            self.assertTrue(re.fullmatch(r'[а-яѝ]+(?:[- ][а-яѝ]+)*',lemma))
            self.assertTrue(re.fullmatch(r'[а-яѝ]+(?:[- ][а-яѝ]+)*',surface))
            self.assertTrue(sense.isdigit())
            self.assertTrue(re.fullmatch(r'(?:BUL-[0-9]+|eng-30-[0-9]+-[anvb]|bg-[0-9]+L)',wn))
            self.assertGreater(int(count),0)
            if kind=='mwe':self.assertTrue(2<=len(lemma.split())==len(surface.split())<=6)
            else:self.assertEqual(len(lemma.split())+len(surface.split()),2)
        self.assertEqual(meta['source_counts']['word_elements'],102141)
        self.assertEqual(meta['source_counts']['parent_groups'],5793)
        self.assertEqual(meta['derived_data_license'],'CC BY-SA 4.0')
    def test_attestation_counts_and_raw_identifiers(self):
        r=sense_context('книга')['results'];self.assertEqual(len(r),10)
        rank=r[0];self.assertEqual((rank['lemma'],rank['surface'],rank['sense_id'],rank['wordnet_id'],rank['count']),('книга','книгата','10060130913','eng-30-06410904-n',17))
        self.assertEqual(sense_context('КНИ́ГА')['results'],r)
        surface=sense_context('книгите')['results']
        self.assertEqual(sum(x['count'] for x in surface),3)
        self.assertTrue(all(x['matches']==['surface'] for x in surface))
        self.assertEqual(sum(x['count'] for x in sense_context('eng-30-06410904-n')['results']),32)
        self.assertEqual(sum(x['count'] for x in sense_context('10060130913')['results']),32)
    def test_multiword_groups_and_component_leads(self):
        r=sense_context('може би')['results']
        self.assertTrue(all(x['kind']=='mwe' for x in r))
        self.assertEqual(sum(x['count'] for x in r),25)
        self.assertTrue(any(x['surface']=='може би' and x['lemma']=='мога би' for x in r))
        r=sense_context('в крайна сметка')['results'];self.assertEqual(sum(x['count'] for x in r),5)
        self.assertTrue(any(x['kind']=='mwe' and any(v.startswith('mwe ') for v in x['matches']) for x in sense_context('сметка')['results']))
    def test_no_match_and_caveats(self):
        for q in ['','zzzz_nonexistent','../../private','unknown phrase']:
            self.assertEqual(sense_context(q)['results'],[])
        r=sense_context('вода')
        self.assertIn('not the general language',r['caution'])
        self.assertTrue(all(x['provenance']['license']=='CC BY-SA 4.0' and not x['provenance']['official_beron'] for x in r['results']))
    @unittest.skipUnless(RAW.is_file(),'Reviewed raw archive not distributed; deterministic rebuild test only if locally available')
    def test_deterministic_rebuild_from_reviewed_archive(self):
        with tempfile.TemporaryDirectory() as d:
            meta=build(RAW,Path(d))
            self.assertEqual(meta,json.loads(REPORT.read_text()))
            self.assertEqual((Path(d)/DATA.name).read_bytes(),DATA.read_bytes())
    def test_wrong_archive_fails_closed(self):
        # Use the known local derivative as a wrong input; should fail on size/hash
        # before any archive parsing or network access.
        with self.assertRaisesRegex(ValueError,'SHA-256'):aggregate(DATA)

if __name__=='__main__':unittest.main()
