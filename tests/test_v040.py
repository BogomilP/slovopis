"""Cross-interface source separation and scope regression for the 0.4.0 additions."""
import hashlib, json, subprocess, sys, unittest
from pathlib import Path
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1]
def cli(mode, q):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts'/'bgref.py'),mode,q],encoding='utf-8'))
class TestV040(unittest.TestCase):
    def test_scopes_and_exact_card(self):
        for scope,count in [('orthography',76),('grammar',127),('punctuation',112),('1936',112),('capitalization',60),('compounds',62),('names',24),('usage',19),('3080',73),('3520',9)]:
            with self.subTest(scope=scope): self.assertEqual(len(cli('section',scope)),count)
        r=cli('section','names-foreign-th')
        self.assertEqual(r[0]['id'],'names-foreign-th');self.assertEqual(r[0]['url'],'https://beron.mon.bg/rechnik/649')
    def test_source_manifest_and_sync(self):
        data=ROOT/'data'
        manifest=json.loads((data/'manifest.json').read_text(encoding='utf-8'))
        b=(data/'stats.js').read_text(encoding='utf-8').strip()
        self.assertEqual(json.loads(b[len('BGLOAD("stats",'):-2]),manifest)
        self.assertEqual(manifest['version'],'0.12.0')
        self.assertEqual(manifest['stats']['original_cards'],530)
        self.assertEqual(manifest['stats']['general_new_cards'],232)
        supp=json.loads((data/'supplements'/'manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(len(supp['sources']),9)
        for source in supp['sources']:
            for name,m in source['files'].items():
                raw=(data/'supplements'/source['id']/name).read_bytes()
                self.assertEqual(len(raw),m['bytes'])
                self.assertEqual(hashlib.sha256(raw).hexdigest(),m['sha256'])
    def test_cli_mcp_same_source_labels_and_pagination(self):
        c=Client();self.addCleanup(c.close);c.initialize()
        for mode,tool,q in [('sense-context','bg_sense_context','ръка'),('terminology','bg_terminology','artificial intelligence')]:
            full=cli(mode,q)['results'];self.assertTrue(full)
            offset=0;items=[]
            while offset is not None:
                resp=c.call(tool,query=q,limit=2,offset=offset)['result']
                self.assertFalse(resp.get('isError'))
                page=resp['structuredContent'];self.assertEqual(page['total'],len(full))
                items.extend(page['items']);offset=page['next_offset']
            self.assertEqual(items,full)
        a=cli('sense-context','ръка')['results'][0]
        self.assertFalse(a['provenance']['official_beron']);self.assertEqual(a['provenance']['license'],'CC BY-SA 4.0')
        b=cli('terminology','artificial intelligence')['results'][0]
        self.assertIn('изкуствен интелект',b['labels']['bg']['preferred']);self.assertIn('COM_REUSE',b['provenance']['license'])
        for tool in ('bg_sense_context','bg_terminology'):
            r=c.call(tool,query='zzqx__unattested__!?')['result']['structuredContent']
            self.assertEqual(r['items'],[])
if __name__=='__main__':unittest.main()
