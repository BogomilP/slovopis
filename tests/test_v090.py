"""Selected new usage and name distinctions; preserve official-source boundaries."""
from pathlib import Path
import hashlib,json,subprocess,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from intent import ask
from beron_coverage import load_audit
from test_mcp import Client

def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))

class TestV090(unittest.TestCase):
    def test_exact_name_source_and_scope(self):
        expected={'name-v090-latin-geo-common-word','name-v090-latin-institution-translation','name-v090-bulgarski-variant','name-v090-ia-position'}
        for query in ('780','https://beron.mon.bg/rechnik/780'):
            self.assertEqual({r['id'] for r in cli('section',query)},expected)
        n=cli('section','name-v090-bulgarski-variant')[0];self.assertIn('Balgarski',n['example']);self.assertIn('Bulgarski',n['example'])
        self.assertIn('iya',cli('section','name-v090-ia-position')[0]['en'])
        audit=load_audit();groups={r['root_id']:r for r in audit['items']}
        self.assertEqual((groups[586]['cited_cards_or_topics_ids'],groups[586]['navigation_nodes']),(7,9))
        self.assertEqual((groups[780]['cited_cards_or_topics_ids'],groups[780]['navigation_nodes']),(1,1))
    def test_usage_labels_and_contextual_recommendations(self):
        for id in ('usage-v090-campaign-company','usage-v090-expertise-ambiguity','usage-v090-opponent-contest'):
            hit=ask(id)['results'][0];self.assertEqual(hit['id'],id);self.assertIn('descriptive',hit['authority'].lower());self.assertIn('not a normative',hit['caveat'])
        hit=ask('usage-v090-month-abbreviation')['results'][0];self.assertEqual(hit['id'],'usage-v090-month-abbreviation');self.assertIn('not a separate mandatory',hit['authority'].lower())
        hit=ask('usage-v090-udava-otdava')['results'][0];self.assertEqual(hit['id'],'usage-v090-udava-otdava');self.assertIn('both alternatives',hit['authority']);self.assertIn('удава / отдава',hit['example'])
        rows=cli('coverage','usage');self.assertEqual(len(rows),4);self.assertEqual(sum(x['card_count'] for x in rows),26)
    def test_mcp_exact_audit_version_and_source_details(self):
        c=Client();self.addCleanup(c.close);c.initialize()
        p=c.call('bg_beron_coverage',limit=12)['result']['structuredContent'];self.assertEqual(p['metadata']['edition'],'0.13.0');self.assertEqual(p['metadata']['metrics']['cited_cards_or_topics_ids'],263)
        p=c.call('bg_section',query='780',limit=12)['result']['structuredContent'];self.assertEqual(p['total'],4);self.assertTrue(all(x['url']=='https://beron.mon.bg/rechnik/780' for x in p['items']))
        self.assertEqual(len(c.request('tools/list')['result']['tools']),22)

if __name__=='__main__':unittest.main()
