"""Stable v0.6 coverage, source authority, backward-compatible and build contracts."""
from pathlib import Path
import gzip,hashlib,json,os,subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from intent import ask
from test_mcp import Client

def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))

class TestV060(unittest.TestCase):
    def test_prior_cards_and_new_scope(self):
        c=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf8'));self.assertEqual(len(c),394)
        raw=json.dumps(c[:346],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'ac8a78d17f0e74743a28ee80a03a1486d4cf70de377e18f86952d4f44bf1dca1')
        added=c[346:367];self.assertTrue(all(x['id'].startswith('syntax-v060-') for x in added));self.assertEqual(len({x['id'] for x in c}),394)
        self.assertEqual(sum('descriptive' in x['authority'].lower() for x in added),8)
        grammar=cli('section','grammar');self.assertEqual(len(grammar),108);self.assertEqual(len(cli('section','3080')),73)
        self.assertTrue({x['id'] for x in added}<={x['id'] for x in grammar})

    def test_ranked_authority_and_exact_source_fragments(self):
        desc='syntax-v060-relative-reference';b=ask(desc)['results'][0];self.assertEqual(b['id'],desc);self.assertIn('descriptive',b['authority'].lower());self.assertIn('not a normative',b['caveat'])
        # Keep a source's precise PDF page fragment, not just its base URL.
        self.assertTrue(b['url'].endswith('#page=21'));self.assertTrue(any(x['id']==desc for x in cli('section',b['url'])))
        c=ask('syntax-v060-share-recipient')['results'][0];self.assertIn('consultation',c['authority']);self.assertNotIn('descriptive',c['authority'].lower())
        m=Client();self.addCleanup(m.close);m.initialize();r=m.call('bg_ask',query=desc,limit=1)['result']['structuredContent'];self.assertIn('descriptive',r['items'][0]['authority'].lower())
        self.assertEqual(len(m.request('tools/list')['result']['tools']),22)

    def test_bvfl_exact_wrapper_and_source_scope(self):
        p=ROOT/'data/supplements/bvfl';raw=gzip.open(p/'frames.json.gz','rb').read();j=json.loads(raw);w=(p/'browser.js').read_text(encoding='utf8');self.assertEqual(json.loads(w[len('SUPLOAD("bvfl",'):-3]),j)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'6af7581b3b2393aca762d5c1ba2680058afcfef6a3eabdb7377be4af1e7b08d5')
        self.assertEqual(j['stats']['frame_description_rows'],9574);self.assertEqual(j['source']['license'],'CC BY 3.0')
        st=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'stats'],encoding='utf8'))
        self.assertEqual(st['supplements']['bvfl']['distinct_source_lemma_strings'],1895);self.assertEqual(st['official_beron_full_pages_offline'],0)

    @unittest.skipUnless(os.environ.get('SLOVOPIS_TEST_BVFL_ARCHIVE'),'optional exact publisher BVFL source ZIP not supplied')
    def test_actual_source_archive_rebuild(self):
        p=ROOT/'data/supplements/bvfl';z=Path(os.environ['SLOVOPIS_TEST_BVFL_ARCHIVE']).resolve()
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable,'-B',str(ROOT/'tools/build_bvfl.py'),'--archive',str(z),'--out',d],cwd=ROOT,capture_output=True,check=True)
            for f in ('frames.json.gz','browser.js','build-report.json'):self.assertEqual(hashlib.sha256((Path(d)/f).read_bytes()).digest(),hashlib.sha256((p/f).read_bytes()).digest(),f)

if __name__=='__main__':unittest.main()
