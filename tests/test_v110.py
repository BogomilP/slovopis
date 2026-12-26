"""Frozen v0.10 corpus, independent v0.11 additions and exact-source contracts."""
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
import hashlib,json,subprocess,sys,unittest
from test_mcp import Client

ROOT=Path(__file__).resolve().parents[1]

def cli(*args):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))

class TestV110(unittest.TestCase):
    def test_exact_v100_prefix_and_v110_card_groups(self):
        raw=(ROOT/'references/editorial-cards.json').read_bytes()
        self.assertEqual(hashlib.sha256((json.dumps(json.loads(raw)[:530],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),'a9ddcbe027c2ffa7c1a8a91e1867c8dbc32043fb49aa864e83bc410337750caa')
        archive=(ROOT/'references/VALIDATION-v110.json').read_bytes()
        self.assertEqual(hashlib.sha256(archive).hexdigest(),'b009cfe37ba5e84493763ff4e94a484087cf121d20a104e9ad88341d12df58ef')
        cards=json.loads(raw)
        self.assertEqual(len(cards),600)
        self.assertEqual(len({card['id'] for card in cards}),600)
        prior=(json.dumps(cards[:494],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(prior).hexdigest(),'82c4d4d6e6bdab3cdb1ccda085c9103c9b0b6b8850898b105b096466acdcbb93')
        additions=cards[494:530]
        self.assertEqual(len(additions),36)
        self.assertTrue(all('-v110-' in card['id'] for card in additions))
        self.assertEqual(Counter(card['id'].split('-v110-',1)[0] for card in additions),
                         {'orth':3,'gram':9,'punct':11,'cap':6,'comp':7})

    def test_new_card_authority_and_exact_source_links(self):
        cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))[494:530]
        for card in cards:
            with self.subTest(id=card['id']):
                self.assertTrue(all(isinstance(card[field],str) and card[field].strip() for field in ('id','title','en','group','body','example','tags','url','authority')))
                authority=card['authority'].lower()
                self.assertIn('original',authority)
                self.assertIn('not',authority)
                self.assertTrue('source text' in authority or 'official text' in authority)
                urls=[card['url'],*card.get('supporting_urls',[])]
                self.assertEqual(len(urls),len(set(urls)))
                for url in urls:
                    parsed=urlparse(url)
                    self.assertEqual(parsed.scheme,'https')
                    self.assertIn(parsed.hostname,('beron.mon.bg','ibl.bas.bg'))
                    self.assertTrue(parsed.path.strip('/'))

    def test_cli_mcp_promoted_pointer_and_exact_section_scope(self):
        c=Client();self.addCleanup(c.close);c.initialize()
        for query,expected in (
            ('96','orth-v110-nonpunct-technical-symbol'),
            ('https://beron.mon.bg/rechnik/1239','comp-v110-fused-holiday-town'),
            ('https://beron.mon.bg/rechnik/1318','comp-v110-suffix-chain'),
            ('https://ibl.bas.bg/ezikovispravki/vaprosi/drugi-sluchai-sobstveno-ili-naritsatelno-ime-4/1604','cap-v110-taxon-rank'),
        ):
            with self.subTest(query=query):
                rows=cli('section',query)
                self.assertIn(expected,{row['id'] for row in rows})
                result=c.call('bg_section',query=query,limit=25)['result']
                self.assertFalse(result.get('isError'))
                self.assertEqual(result['structuredContent']['items'],rows)
                lookup=c.call('bg_ask',query=expected,limit=1)['result']['structuredContent']
                self.assertEqual(lookup['items'][0]['id'],expected)
                assessment=lookup['metadata']['assessment']
                self.assertEqual(assessment['selection'],'exact_reference')
                self.assertTrue(assessment['requires_context_verification'])
                self.assertFalse(assessment['automatic_edit_authorized'])
                self.assertFalse(assessment['normative_correctness_assessed'])

if __name__=='__main__':unittest.main()
