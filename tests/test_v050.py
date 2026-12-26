"""Cross-interface coverage gaps, exact secondary-source pointers and IATE status evidence."""
import hashlib,json,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1]
def cli(mode,q):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts'/'bgref.py'),mode,q],encoding='utf-8'))
class TestV050(unittest.TestCase):
    def test_exact_supporting_ref_and_scope(self):
        q='https://ibl.bas.bg/ezikovispravki/vaprosi/prenasyane-na-dumi-na-nov-red-7/2143'
        section=cli('section',q);ids={r['id'] for r in section}
        self.assertEqual(ids,{'orth-break-consonant-cluster','orth-break-morpheme-boundary','orth-v070-break-prefix-vowel'})
        ranked=cli('ask',q)['results']
        self.assertEqual({r['id'] for r in ranked[:3]},ids)
        self.assertTrue(all(q in [r['url'],*r.get('supporting_urls',[])] for r in ranked[:3]))
        self.assertEqual(len(cli('section','usage')),19)
        self.assertEqual(len(cli('section','grammar')),127)
    def test_explicit_coverage_limitation(self):
        rows=cli('coverage','usage')
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[0]['card_count'],7)
        self.assertEqual(sum(r['card_count'] for r in rows),19)
        self.assertTrue(rows[0]['gaps'] and rows[0]['source_urls'] and rows[0]['card_ids'])
        self.assertIn('no original official',rows[0]['authority'])
        self.assertEqual(cli('coverage','zzqx_no_topic'),[])
    def test_iate_mcp_and_coverage_pagination(self):
        c=Client();self.addCleanup(c.close);c.initialize()
        result=cli('iate-terms','artificial intelligence')['results']
        r=c.call('bg_iate_terms',query='artificial intelligence')['result']['structuredContent']
        self.assertEqual(r['items'],result)
        self.assertEqual(r['items'][0]['id'],'IATE-3571274')
        self.assertIn('2019',r['items'][0]['provenance']['edition'])
        self.assertIn('COM_REUSE',r['items'][0]['provenance']['license'])
        p=c.call('bg_coverage',query='grammar',limit=2)['result']['structuredContent']
        self.assertEqual(p['count'],2)
        q=c.call('bg_coverage',query='grammar',limit=2,offset=p['next_offset'])['result']['structuredContent']
        self.assertGreater(q['offset'],p['offset'])
        full=cli('coverage','grammar');self.assertEqual(p['total'],len(full))
    def test_source_stats_license_labels(self):
        s=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts'/'bgref.py'),'stats'],encoding='utf-8'))
        src={v['id']:v for v in s['supplement_source_rights']}
        self.assertEqual(len(src),9)
        self.assertIn('COM_REUSE',src['iate']['license'])
        self.assertEqual(src['bvfl']['license'],'CC BY 3.0')
        self.assertEqual(s['official_beron_full_pages_offline'],0)
    def test_update_rejects_bad_zip_and_leaves_old_untouched(self):
        sys.path.insert(0,str(ROOT/'tools'))
        from upgrade_semantic_pack import upgrade
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);old=base/'old';old.mkdir()
            u=base/'bad.zip'
            with zipfile.ZipFile(u,'w') as z:
                z.writestr('semantic-update/pack.json','{}')
                z.writestr('semantic-update/passages.npy',b'not vectors')
                z.writestr('semantic-update/README.txt','invalid')
            dest=base/'new'
            with self.assertRaises(ValueError):upgrade(old,u,dest,'0'*64)
            self.assertFalse(dest.exists())
            with self.assertRaises(ValueError):upgrade(old,u,dest,hashlib.sha256(u.read_bytes()).hexdigest())
            self.assertFalse(dest.exists());self.assertEqual(list(old.iterdir()),[])
if __name__=='__main__':unittest.main()
