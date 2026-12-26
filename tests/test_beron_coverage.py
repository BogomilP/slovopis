"""Dated citation audit, release integrity and non-extraction boundary."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'tools'))
from beron_coverage import load_audit,reference_ids
from build_beron_coverage import run
from test_mcp import Client

class TestBeronCoverage(unittest.TestCase):
    def test_exact_local_audit_and_prior_corpus(self):
        r=load_audit();self.assertEqual(r['edition'],'0.10.0')
        self.assertEqual(r['metrics'],{'navigation_nodes':339,'cited_cards_ids':242,'cited_cards_or_topics_ids':246,'content_nodes':321,'cited_content_ids':242,'leaf_nodes':266,'cited_leaf_ids':226})
        self.assertEqual(r['baseline_0_6_0_metrics']['cited_cards_or_topics_ids'],181)
        self.assertEqual(r['navigation_snapshot_validation']['structural_duplicate_conflicts'],0)
        self.assertTrue(r['navigation_snapshot_validation']['structured_reference_ids_all_matched'])
        self.assertEqual(len(r['items']),12)
        self.assertEqual(sum(x['cited_id_change'] for x in r['items']),65)
        self.assertEqual(r['previous_edition'],'0.9.0')
        self.assertEqual(r['previous_metrics']['cited_cards_or_topics_ids'],238)
        self.assertEqual(sum(x['previous_delta'] for x in r['items']),8)
        self.assertEqual(r['official_data_offline']['full_rule_pages'],0)
        self.assertFalse(any(r['official_data_offline'].values()))
        self.assertEqual(r['official_publisher_reported_scale']['approximate_official_word_forms'],2400000)
        self.assertEqual(r['official_publisher_reported_scale']['reported_inflection_types'],746)
        cardfile=ROOT/'references/editorial-cards.json'; cards=json.loads(cardfile.read_text(encoding='utf-8'))
        prior=(json.dumps(cards[:367],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(prior).hexdigest(),'5906f52a4916e4de568dc09d2487cef66673fcb5a27a7e992b2a0a8c8706112c')
        self.assertEqual(hashlib.sha256((ROOT/'references/TOPICS.json').read_bytes()).hexdigest(),'377ad711beb6ae9c26098ca282b53ee00c595311db2f4debb312fd479cb0592e')
        self.assertEqual(len(cards),494);self.assertEqual(len({x['id'] for x in cards}),494)
        self.assertEqual(sum(x['id'].startswith('orth-v070-') for x in cards[367:]),13)
        self.assertEqual(sum(x['id'].startswith('cap-v070-') for x in cards[367:]),14)
        old_v070=(json.dumps(cards[:394],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(old_v070).hexdigest(),'c2cc90a260a3e7f5a25b774d42d1b24f2a3161d14309003e0d8587887d46116e')
        self.assertEqual(sum(x['id'].startswith('comp-v080-') for x in cards[394:]),14)
        self.assertEqual(sum(x['id'].startswith('punct-v080-') for x in cards[394:]),14)
        old_v080=(json.dumps(cards[:422],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(old_v080).hexdigest(),'76dd57f1b652bdeacf5c7ea961e5833b8fb7526125d6bf62845118c4fa0d6ef0')
        self.assertEqual(sum(x['id'].startswith('name-v090-') for x in cards[422:]),11)
        self.assertEqual(sum(x['id'].startswith('cap-v090-') for x in cards[422:]),7)
        self.assertEqual(sum(x['id'].startswith('usage-v090-') for x in cards[422:]),16)
        old_v090=(json.dumps(cards[:456],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(old_v090).hexdigest(),'b345662719552a154c83ed2f1532a294c44ffdc5d4886173b151de092de07f79')
        self.assertEqual({x['id'] for x in r['incremental_delta']['new_reference_ids']},{1079,1163,1183,1274,1524,1592,1648,2999})
        self.assertEqual(r['navigation_snapshot_validation']['method'],'incremental_verified_delta_from_v090')

    def test_inconsistent_incremental_delta_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE.json';j=json.loads(p.read_text(encoding='utf-8'));j['incremental_delta']['new_reference_ids'][0]['id']=9999;p.write_text(json.dumps(j),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_exact_structured_reference_parser(self):
        rows=[{'url':'https://beron.mon.bg/rechnik/51/','supporting_urls':['https://beron.mon.bg/rechnik/62','#junk','https://beron.mon.bg.example/rechnik/999']},{'url':'https://beron.mon.bg/leksema/abc','body':'https://beron.mon.bg/rechnik/777'}]
        self.assertEqual(reference_ids(rows),{51,62})

    def clone_inputs(self,d):
        b=Path(d);(b/'references').mkdir();shutil.copyfile(ROOT/'VERSION',b/'VERSION')
        for name in ('BERON-COVERAGE.json','BERON-COVERAGE-v090.json','editorial-cards.json','TOPICS.json'):
            shutil.copyfile(ROOT/'references'/name,b/'references'/name)
        return b

    def test_stale_corpus_and_corrupt_counts_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d); self.assertEqual(load_audit(b)['edition'],'0.10.0')
            p=b/'references/editorial-cards.json';p.write_bytes(p.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'stale'):load_audit(b)
            shutil.copyfile(ROOT/'references/editorial-cards.json',p)
            p=b/'references/BERON-COVERAGE.json';j=json.loads(p.read_text(encoding='utf-8'));j['items'][0]['cited_cards_or_topics_ids']=33300;p.write_text(json.dumps(j),encoding='utf-8')
            with self.assertRaises(ValueError):load_audit(b)

    def test_invalid_prior_delta_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE.json';j=json.loads(p.read_text(encoding='utf-8'))
            j['items'][0]['previous_delta']+=1;p.write_text(json.dumps(j),encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'previous-release citation delta'):load_audit(b)

    def test_cli_mcp_pagination_and_no_query(self):
        cli=json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'beron-coverage'],encoding='utf-8'))
        self.assertEqual(cli,load_audit());c=Client();self.addCleanup(c.close);c.initialize()
        found=[];offset=0
        while offset is not None:
            result=c.call('bg_beron_coverage',limit=5,offset=offset)['result']['structuredContent']
            self.assertEqual(result['total'],12);self.assertEqual(result['metadata']['metrics'],cli['metrics'])
            self.assertFalse(result['metadata']['official_data_offline']['official_lexicon_export'])
            found.extend(result['items']);offset=result['next_offset']
        self.assertEqual(found,cli['items'])
        bad=c.call('bg_beron_coverage',query='force live download')
        self.assertEqual(bad['error']['code'],-32602)

    def test_static_html_reproducible_and_boundary_visible(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d);run(b);actual=(b/'BERON-COVERAGE.html').read_bytes()
            self.assertEqual(actual,(ROOT/'BERON-COVERAGE.html').read_bytes())
            self.assertIn(b'246/339',actual);self.assertIn(b'Citation breadth is not extraction',actual)
            self.assertIn(b'2,400,000',actual);self.assertIn(b'746',actual)
            self.assertNotIn(b'<script',actual);self.assertNotIn(b'<img',actual)

if __name__=='__main__':unittest.main()
