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
        r=load_audit();self.assertEqual(r['edition'],'0.13.0')
        self.assertEqual(r['metrics'],{'navigation_nodes':339,'cited_cards_ids':260,'cited_cards_or_topics_ids':263,'content_nodes':321,'cited_content_ids':259,'leaf_nodes':266,'cited_leaf_ids':243})
        self.assertEqual(r['baseline_0_6_0_metrics']['cited_cards_or_topics_ids'],181)
        self.assertEqual(r['navigation_snapshot_validation']['structural_duplicate_conflicts'],0)
        self.assertTrue(r['navigation_snapshot_validation']['structured_reference_ids_all_matched'])
        self.assertEqual(len(r['items']),12)
        self.assertEqual(sum(x['cited_id_change'] for x in r['items']),82)
        self.assertEqual(r['previous_edition'],'0.12.0')
        self.assertEqual(r['previous_metrics']['cited_cards_or_topics_ids'],257)
        self.assertEqual(sum(x['previous_delta'] for x in r['items']),6)
        self.assertEqual(r['official_data_offline']['full_rule_pages'],0)
        self.assertFalse(any(r['official_data_offline'].values()))
        self.assertEqual(r['official_publisher_reported_scale']['approximate_official_word_forms'],2400000)
        self.assertEqual(r['official_publisher_reported_scale']['reported_inflection_types'],746)
        cardfile=ROOT/'references/editorial-cards.json'; cards=json.loads(cardfile.read_text(encoding='utf-8'))
        prior=(json.dumps(cards[:367],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(prior).hexdigest(),'5906f52a4916e4de568dc09d2487cef66673fcb5a27a7e992b2a0a8c8706112c')
        self.assertEqual(hashlib.sha256((ROOT/'references/TOPICS.json').read_bytes()).hexdigest(),'377ad711beb6ae9c26098ca282b53ee00c595311db2f4debb312fd479cb0592e')
        self.assertEqual(len(cards),574);self.assertEqual(len({x['id'] for x in cards}),574)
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
        self.assertEqual({x['id'] for x in r['incremental_delta']['new_reference_ids']},{558,1264,1300,1485,1518,2983})
        self.assertEqual(r['incremental_delta']['promoted_pointer_ids'],[])
        self.assertNotIn('carry_forward_unchanged',r['incremental_delta'])
        self.assertTrue(r['incremental_delta']['previous_audit_was_carry_forward'])
        self.assertEqual(r['incremental_delta']['previous_source_check_edition'],'0.11.0')
        self.assertFalse(r['navigation_snapshot_validation']['no_fresh_source_check'])
        self.assertEqual(r['navigation_snapshot_validation']['method'],'cumulative_verified_deltas_after_v120_carry_forward')
        old_v100=(json.dumps(cards[:494],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(old_v100).hexdigest(),'82c4d4d6e6bdab3cdb1ccda085c9103c9b0b6b8850898b105b096466acdcbb93')
        self.assertEqual(r['full_navigation_baseline_edition'],'0.9.0')
        archive100=ROOT/'references/BERON-COVERAGE-v100.json'
        archive090=ROOT/'references/BERON-COVERAGE-v090.json'
        self.assertEqual(hashlib.sha256(archive100.read_bytes()).hexdigest(),'e3ae1762b5a7a5dce25d20829871f004cdab8a18fb8e706f5a28832cf6abd024')
        self.assertEqual(hashlib.sha256(archive090.read_bytes()).hexdigest(),'c66379d1b97a889dfa58e783b6fa6d65d036c6b79610a73c6c4be85b5e9abf16')
        archive110=ROOT/'references/BERON-COVERAGE-v110.json'
        self.assertEqual(hashlib.sha256(archive110.read_bytes()).hexdigest(),'b393f79833a8ff858f818412b55c89b36f4202da34c2bf3db50844dc9bba00fd')
        archive120=ROOT/'references/BERON-COVERAGE-v120.json'
        self.assertEqual(hashlib.sha256(archive120.read_bytes()).hexdigest(),'7e7384ddd51ad48b34e4459eae83f1a342b393e824086862741097b790abaa66')
        a120=json.loads(archive120.read_bytes());a110=json.loads(archive110.read_bytes());a100=json.loads(archive100.read_bytes());a090=json.loads(archive090.read_bytes())
        self.assertEqual(r['source_navigation_snapshot_checked_utc'],a090['checked_utc'])
        self.assertEqual(a120['checked_utc'],a110['checked_utc'])
        self.assertGreater(r['checked_utc'],a120['checked_utc'])
        self.assertEqual(r['incremental_delta']['previous_audit_checked_utc'],a120['checked_utc'])
        self.assertEqual(r['incremental_delta']['previous_card_count'],530)
        self.assertEqual(a120['input_sha256'],a110['input_sha256'])
        self.assertEqual(a120['input_sha256']['editorial-cards.json'],'a9ddcbe027c2ffa7c1a8a91e1867c8dbc32043fb49aa864e83bc410337750caa')
        old_v120=(json.dumps(cards[:530],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(old_v120).hexdigest(),a120['input_sha256']['editorial-cards.json'])
        self.assertEqual(r['input_sha256']['editorial-cards.json'],'a795e3aebbf2fa462ccbe115c4b020c0fc64fa176bd6f7a9ad1da6b187d125cc')
        self.assertEqual(a120['metrics'],a110['metrics'])
        self.assertTrue(a120['incremental_delta']['carry_forward_unchanged'])
        self.assertEqual(a120['incremental_delta']['new_reference_ids'],[])
        self.assertEqual(a120['incremental_delta']['promoted_pointer_ids'],[])
        self.assertEqual({x['id'] for x in a110['incremental_delta']['new_reference_ids']},{1025,1100,1239,1292,1296,1318,1330,1596,2936,2972,3063})
        self.assertEqual({x['id'] for x in a110['incremental_delta']['promoted_pointer_ids']},{96})
        oldids=reference_ids(cards[:494]); oldall=oldids|reference_ids(json.loads((ROOT/'references/TOPICS.json').read_bytes()))
        self.assertEqual((reference_ids(cards[:530])-oldids)&oldall,{96})
        root14=next(x for x in a110['items'] if x['root_id']==14); prior14=next(x for x in a100['items'] if x['root_id']==14)
        self.assertEqual(root14['cited_cards_ids'],prior14['cited_cards_ids']+1)
        for k in ('cited_cards_or_topics_ids','cited_content_ids','cited_leaf_ids'):
            self.assertEqual(root14[k],prior14[k])
        for row,prior in zip(a120['items'],a110['items']):
            for key in ('navigation_nodes','cited_cards_ids','cited_cards_or_topics_ids','content_nodes','cited_content_ids','leaf_nodes','cited_leaf_ids'):
                self.assertEqual(row[key],prior[key])
        gains={117:1,1213:4,1936:1}
        for row,prior in zip(r['items'],a120['items']):
            self.assertEqual(row['root_id'],prior['root_id'])
            for key in ('navigation_nodes','content_nodes','leaf_nodes'):
                self.assertEqual(row[key],prior[key])
            for key in ('cited_cards_ids','cited_cards_or_topics_ids','cited_content_ids','cited_leaf_ids'):
                self.assertEqual(row[key],prior[key]+gains.get(row['root_id'],0))
        self.assertEqual(reference_ids(cards)-reference_ids(cards[:530]),{558,1264,1300,1485,1518,2983})


    def _rehash_archive_chain(self,root,start):
        for old,new in (('v100','v110'),('v110','v120'),('v120','')):
            if old<start:
                continue
            ancestor=root/'references'/f'BERON-COVERAGE-{old}.json'
            descendant=root/'references'/(f'BERON-COVERAGE-{new}.json' if new else 'BERON-COVERAGE.json')
            record=json.loads(descendant.read_bytes())
            record['incremental_delta']['previous_audit_sha256']=hashlib.sha256(ancestor.read_bytes()).hexdigest()
            descendant.write_text(json.dumps(record),encoding='utf-8')

    def test_false_archived_carry_forward_delta_rejected(self):
        for corruption in ('missing-marker','false-marker','false-reference','false-promotion','new-source-date','new-check-claim'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE-v120.json';j=json.loads(p.read_bytes());delta=j['incremental_delta']
                if corruption=='missing-marker':delta.pop('carry_forward_unchanged')
                elif corruption=='false-marker':delta['carry_forward_unchanged']=False
                elif corruption=='false-reference':delta['new_reference_ids'].append({'id':9999,'root_id':3080,'source_url':'https://beron.mon.bg/rechnik/9999','content_node':True,'leaf_node':True})
                elif corruption=='false-promotion':delta['promoted_pointer_ids'].append({'id':96,'root_id':14,'source_url':'https://beron.mon.bg/rechnik/96'})
                elif corruption=='new-source-date':j['checked_utc']='2077-01-01T00:00:00+00:00'
                elif corruption=='new-check-claim':j['navigation_snapshot_validation']['no_fresh_source_check']=False
                p.write_text(json.dumps(j),encoding='utf-8')
                self._rehash_archive_chain(b,'v120')
                with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_false_current_nonzero_delta_or_lineage_rejected(self):
        for corruption in ('false-carry','false-reference','false-promotion','missing-lineage','missing-previous-carry','wrong-previous-check','same-checked-date'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE.json';j=json.loads(p.read_bytes());delta=j['incremental_delta']
                if corruption=='false-carry':delta['carry_forward_unchanged']=True
                elif corruption=='false-reference':delta['new_reference_ids'][0]['id']=9999
                elif corruption=='false-promotion':delta['promoted_pointer_ids'].append({'id':96,'root_id':14,'source_url':'https://beron.mon.bg/rechnik/96'})
                elif corruption=='missing-lineage':j.pop('incremental_delta')
                elif corruption=='missing-previous-carry':delta.pop('previous_audit_was_carry_forward')
                elif corruption=='wrong-previous-check':delta['previous_source_check_edition']='0.12.0'
                else:j['checked_utc']=delta['previous_audit_checked_utc']
                p.write_text(json.dumps(j),encoding='utf-8')
                with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_archived_v110_promotion_tamper_rejected_even_if_immediate_hash_updated(self):
        for corruption in ('missing','wrong-root','wrong-id'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);archive=b/'references/BERON-COVERAGE-v110.json';k=json.loads(archive.read_bytes());promoted=k['incremental_delta']['promoted_pointer_ids']
                if corruption=='missing':promoted.clear()
                elif corruption=='wrong-root':promoted[0]['root_id']=818
                else:promoted[0]['id']=95;promoted[0]['source_url']='https://beron.mon.bg/rechnik/95'
                archive.write_text(json.dumps(k),encoding='utf-8')
                self._rehash_archive_chain(b,'v110')
                with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_cumulative_archive_tamper_rejected_even_if_immediate_hashes_updated(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d);older=b/'references/BERON-COVERAGE-v100.json';k=json.loads(older.read_bytes())
            k['incremental_delta']['previous_audit_sha256']='0'*64
            older.write_text(json.dumps(k),encoding='utf-8')
            self._rehash_archive_chain(b,'v100')
            with self.assertRaisesRegex(ValueError,'incremental baseline checksum differs'):load_audit(b)

    def test_exact_structured_reference_parser(self):
        rows=[{'url':'https://beron.mon.bg/rechnik/51/','supporting_urls':['https://beron.mon.bg/rechnik/62','#junk','https://beron.mon.bg.example/rechnik/999']},{'url':'https://beron.mon.bg/leksema/abc','body':'https://beron.mon.bg/rechnik/777'}]
        self.assertEqual(reference_ids(rows),{51,62})

    def clone_inputs(self,d):
        b=Path(d);(b/'references').mkdir();shutil.copyfile(ROOT/'VERSION',b/'VERSION')
        for name in ('BERON-COVERAGE.json','BERON-COVERAGE-v090.json','BERON-COVERAGE-v100.json','BERON-COVERAGE-v110.json','BERON-COVERAGE-v120.json','editorial-cards.json','TOPICS.json'):
            shutil.copyfile(ROOT/'references'/name,b/'references'/name)
        return b

    def test_stale_corpus_and_corrupt_counts_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d); self.assertEqual(load_audit(b)['edition'],'0.13.0')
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
            self.assertIn(b'263/339',actual);self.assertIn(b'Citation breadth is not extraction',actual)
            self.assertIn(b'2,400,000',actual);self.assertIn(b'746',actual)
            self.assertIn(b'preserved unchanged in archived v0.12.0',actual)
            self.assertIn(b'6 newly cited exact terminal rule references verified individually in v0.13.0',actual)
            self.assertNotIn(b'<script',actual);self.assertNotIn(b'<img',actual)

if __name__=='__main__':unittest.main()
