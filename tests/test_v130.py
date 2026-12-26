"""Frozen v0.12 prefix, independent editorial additions and source-bound interface."""
from collections import Counter
import hashlib,json,subprocess,sys,unittest
from pathlib import Path
from urllib.parse import urlparse
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1]
def cli(*args):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))

class TestV130(unittest.TestCase):
    def test_exact_v120_prefix_and_new_groups(self):
        cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf8'))
        prior=(json.dumps(cards[:530],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(prior).hexdigest(),'a9ddcbe027c2ffa7c1a8a91e1867c8dbc32043fb49aa864e83bc410337750caa')
        self.assertEqual(len(cards),576);self.assertEqual(len({x['id'] for x in cards}),576)
        new=cards[530:574];self.assertTrue(all('-v130-' in x['id'] for x in new))
        self.assertEqual(Counter(x['id'].split('-v130-',1)[0] for x in new),{'gram':12,'punct':10,'comp':8,'cap':7,'usage':7})
        for card in new:
            with self.subTest(id=card['id']):
                self.assertTrue(all(isinstance(card[field],str) and card[field].strip() for field in ('id','title','en','group','body','example','tags','url','authority')))
                self.assertIn('original',card['authority'].lower())
                urls=[card['url'],*card.get('supporting_urls',[])]
                self.assertEqual(len(urls),len(set(urls)))
                for url in urls:
                    parsed=urlparse(url)
                    self.assertEqual(parsed.scheme,'https')
                    self.assertIn(parsed.hostname,('beron.mon.bg','ibl.bas.bg'))
                    self.assertTrue(parsed.path.strip('/'))

    def test_exact_source_and_scope_cli_mcp(self):
        c=Client();self.addCleanup(c.close);c.initialize()
        for section,id,scope in [('558','gram-v130-conjugation-diagnostic','grammar'),
             ('2983','punct-v130-hyphen-analytical-segments','punctuation'),
             ('1264','comp-v130-alphanumeric-qualifier','compounds'),
             ('1518','cap-v130-two-author-adjective','capitalization')]:
            with self.subTest(id=id):
                rows=cli('section',section);self.assertIn(id,{x['id'] for x in rows})
                page=c.call('bg_section',query=section,limit=25)['result']['structuredContent']
                self.assertEqual(page['items'],rows)
                scoped=cli('ask','--scope',scope,id)
                self.assertEqual(scoped['results'][0]['id'],id)
                m=c.call('bg_ask',query=id,scope=scope)['result']['structuredContent']
                self.assertEqual(m['items'],scoped['results'])
                self.assertEqual(m['metadata']['assessment'],scoped['assessment'])
                self.assertEqual(scoped['assessment']['selection'],'exact_reference')
                self.assertTrue(scoped['assessment']['requires_context_verification'])
                self.assertFalse(scoped['assessment']['automatic_edit_authorized'])
                self.assertFalse(scoped['assessment']['normative_correctness_assessed'])
                self.assertFalse(cli('ask','--scope','formatting',id)['results'])

    def test_licensed_supplement_manifest_identity(self):
        data=ROOT/'data/supplements'
        raw=(data/'manifest.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'50c41edafee9858b224854983e8e1e72f2385fa35519838aae7b9703f93187d4')
        sources=json.loads(raw)['sources'];self.assertEqual(len(sources),9)
        for source in sources:
            for name,m in source['files'].items():
                contents=(data/source['id']/name).read_bytes()
                self.assertEqual(len(contents),m['bytes'])
                self.assertEqual(hashlib.sha256(contents).hexdigest(),m['sha256'])
if __name__=='__main__':unittest.main()
