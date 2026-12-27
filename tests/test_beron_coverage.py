"""Dated citation audit, release integrity and non-extraction boundary."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,tempfile,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(ROOT/'tools'))
from beron_coverage import load_audit,reference_ids
from build_beron_coverage import run
from test_mcp import Client
from historical_corpus import historical_v160,canonical_v160

class TestBeronCoverage(unittest.TestCase):
    def test_exact_local_audit_and_prior_corpus(self):
        with tempfile.TemporaryDirectory() as d:
            newest=load_audit(self.clone_inputs(d))
        self.assertEqual(newest['edition'],'0.16.0')
        archive150=ROOT/'references/BERON-COVERAGE-v150.json'
        self.assertEqual(hashlib.sha256(archive150.read_bytes()).hexdigest(),'7c2bf793d2e5ad61fbc446198345681eacb50bcbe67fa85682526e3d78833353')
        current=json.loads(archive150.read_bytes());self.assertEqual(current['edition'],'0.15.0')
        self.assertEqual(newest['metrics'],current['metrics'])
        self.assertEqual(newest['checked_utc'],current['checked_utc'])
        self.assertEqual(newest['separate_source_crosswalk'],current['separate_source_crosswalk'])
        self.assertEqual(newest['previous_edition'],'0.15.0')
        self.assertEqual(newest['previous_metrics'],current['metrics'])
        self.assertEqual(newest['incremental_delta']['previous_card_count'],582)
        self.assertEqual(newest['incremental_delta']['previous_source_check_edition'],'0.14.0')
        self.assertTrue(newest['incremental_delta']['previous_audit_was_carry_forward'])
        self.assertTrue(newest['incremental_delta']['non_beron_append_unchanged'])
        self.assertEqual(newest['incremental_delta']['appended_ibl_card_count'],18)
        self.assertEqual(newest['original_card_count'],600)
        self.assertEqual(newest['input_sha256']['editorial-cards.json'],'337245af6173e44b29510dcd8f7d28f1f20c67389846c2639a719b4cadbae27f')
        self.assertTrue(newest['navigation_snapshot_validation']['no_fresh_source_check'])
        self.assertFalse(newest['navigation_snapshot_validation']['independent_metadata_count_check'])
        self.assertTrue(newest['navigation_snapshot_validation']['inherited_independent_metadata_count_check'])
        self.assertEqual(sum(x['previous_delta'] for x in newest['items']),0)
        archive140=ROOT/'references/BERON-COVERAGE-v140.json'
        self.assertEqual(hashlib.sha256(archive140.read_bytes()).hexdigest(),'4f0be6c02ace83709055335a5c9a67dfc095b6c4d554fa19c48b32e5b890a5d7')
        r=json.loads(archive140.read_bytes());self.assertEqual(r['edition'],'0.14.0')
        self.assertEqual(current['metrics'],r['metrics'])
        self.assertEqual(current['checked_utc'],r['checked_utc'])
        self.assertEqual(current['separate_source_crosswalk'],r['separate_source_crosswalk'])
        self.assertEqual(current['previous_edition'],'0.14.0')
        self.assertEqual(current['previous_metrics'],r['metrics'])
        self.assertEqual(sum(x['previous_delta'] for x in current['items']),0)
        self.assertEqual(current['input_sha256']['editorial-cards.json'],'cd4e1a605e44fdd0f498e069804b797f1d36e8752bb3d0fd6c9d7b1998f598e8')
        self.assertTrue(current['incremental_delta']['non_beron_append_unchanged'])
        self.assertEqual(current['incremental_delta']['appended_ibl_card_count'],6)
        self.assertTrue(current['navigation_snapshot_validation']['no_fresh_source_check'])
        self.assertFalse(current['navigation_snapshot_validation']['independent_metadata_count_check'])
        self.assertTrue(current['navigation_snapshot_validation']['inherited_independent_metadata_count_check'])
        self.assertEqual(r['metrics'],{'navigation_nodes':339,'cited_cards_ids':263,'cited_cards_or_topics_ids':266,'content_nodes':321,'cited_content_ids':262,'leaf_nodes':266,'cited_leaf_ids':246})
        self.assertEqual(r['baseline_0_6_0_metrics']['cited_cards_or_topics_ids'],181)
        self.assertEqual(r['navigation_snapshot_validation']['structural_duplicate_conflicts'],0)
        self.assertTrue(r['navigation_snapshot_validation']['structured_reference_ids_all_matched'])
        self.assertEqual(len(r['items']),12)
        self.assertEqual(sum(x['cited_id_change'] for x in r['items']),85)
        self.assertEqual(r['previous_edition'],'0.13.0')
        self.assertEqual(r['previous_metrics']['cited_cards_or_topics_ids'],263)
        self.assertEqual(sum(x['previous_delta'] for x in r['items']),3)
        self.assertEqual(r['official_data_offline']['full_rule_pages'],0)
        self.assertFalse(any(r['official_data_offline'].values()))
        self.assertEqual(r['official_publisher_reported_scale']['approximate_official_word_forms'],2400000)
        self.assertEqual(r['official_publisher_reported_scale']['reported_inflection_types'],746)
        cards=historical_v160()
        prior=(json.dumps(cards[:367],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(prior).hexdigest(),'5906f52a4916e4de568dc09d2487cef66673fcb5a27a7e992b2a0a8c8706112c')
        self.assertEqual(hashlib.sha256((ROOT/'references/TOPICS.json').read_bytes()).hexdigest(),'377ad711beb6ae9c26098ca282b53ee00c595311db2f4debb312fd479cb0592e')
        self.assertEqual(len(cards),newest['original_card_count']);self.assertEqual(len({x['id'] for x in cards}),len(cards))
        self.assertEqual(reference_ids(cards),reference_ids(cards[:582]))
        cards=cards[:582]
        self.assertEqual(hashlib.sha256((json.dumps(cards,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),current['input_sha256']['editorial-cards.json'])
        self.assertEqual(len(cards),582);self.assertEqual(len({x['id'] for x in cards}),582)
        self.assertEqual(reference_ids(cards),reference_ids(cards[:576]))
        cards=cards[:576]
        self.assertEqual(hashlib.sha256((json.dumps(cards,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),r['input_sha256']['editorial-cards.json'])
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
        self.assertEqual({x['id'] for x in r['incremental_delta']['new_reference_ids']},{1122,1133,1729})
        self.assertEqual(r['incremental_delta']['promoted_pointer_ids'],[])
        self.assertNotIn('carry_forward_unchanged',r['incremental_delta'])
        self.assertNotIn('previous_audit_was_carry_forward',r['incremental_delta'])
        self.assertFalse(r['navigation_snapshot_validation']['no_fresh_source_check'])
        self.assertEqual(r['navigation_snapshot_validation']['method'],'cumulative_verified_deltas_with_independent_metadata_count_check')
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
        archive130=ROOT/'references/BERON-COVERAGE-v130.json'
        self.assertEqual(hashlib.sha256(archive130.read_bytes()).hexdigest(),'bf160435cc722c15a5dab448510e55a888af97be68919c767d672c8d264a90fe')
        a130=json.loads(archive130.read_bytes());a120=json.loads(archive120.read_bytes());a110=json.loads(archive110.read_bytes());a100=json.loads(archive100.read_bytes());a090=json.loads(archive090.read_bytes())
        self.assertEqual(r['source_navigation_snapshot_checked_utc'],a090['checked_utc'])
        self.assertEqual(a120['checked_utc'],a110['checked_utc'])
        self.assertGreater(r['checked_utc'],a120['checked_utc'])
        self.assertEqual(r['incremental_delta']['previous_audit_checked_utc'],a130['checked_utc'])
        self.assertEqual(r['incremental_delta']['previous_card_count'],574)
        self.assertEqual(a120['input_sha256'],a110['input_sha256'])
        self.assertEqual(a120['input_sha256']['editorial-cards.json'],'a9ddcbe027c2ffa7c1a8a91e1867c8dbc32043fb49aa864e83bc410337750caa')
        old_v120=(json.dumps(cards[:530],ensure_ascii=False,indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(old_v120).hexdigest(),a120['input_sha256']['editorial-cards.json'])
        self.assertEqual(a130['input_sha256']['editorial-cards.json'],'a795e3aebbf2fa462ccbe115c4b020c0fc64fa176bd6f7a9ad1da6b187d125cc')
        self.assertEqual(hashlib.sha256((json.dumps(cards[:574],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),a130['input_sha256']['editorial-cards.json'])
        self.assertEqual(r['input_sha256']['editorial-cards.json'],'7ce4a6148203ab9e73d272fa81477d1d816dfff018dcdde069cfd0a3e23c66fb')
        self.assertEqual({x['id'] for x in a130['incremental_delta']['new_reference_ids']},{558,1264,1300,1485,1518,2983})
        self.assertTrue(a130['incremental_delta']['previous_audit_was_carry_forward'])
        self.assertEqual(a130['incremental_delta']['previous_source_check_edition'],'0.11.0')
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
        gains={818:2,1213:1}
        for row,prior in zip(r['items'],a130['items']):
            self.assertEqual(row['root_id'],prior['root_id'])
            for key in ('navigation_nodes','content_nodes','leaf_nodes'):
                self.assertEqual(row[key],prior[key])
            for key in ('cited_cards_ids','cited_cards_or_topics_ids','cited_content_ids','cited_leaf_ids'):
                self.assertEqual(row[key],prior[key]+gains.get(row['root_id'],0))
        self.assertEqual(reference_ids(cards)-reference_ids(cards[:574]),{1122,1133,1729})


    def _rehash_archive_chain(self,root,start):
        for old,new in (('v100','v110'),('v110','v120'),('v120','v130'),('v130','v140'),('v140','v150'),('v150','')):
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

    def test_false_archived_v140_nonzero_delta_or_lineage_rejected(self):
        for corruption in ('false-carry','false-reference','false-promotion','missing-lineage','false-previous-carry','same-checked-date'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE-v140.json';j=json.loads(p.read_bytes());delta=j['incremental_delta']
                if corruption=='false-carry':delta['carry_forward_unchanged']=True
                elif corruption=='false-reference':delta['new_reference_ids'][0]['id']=9999
                elif corruption=='false-promotion':delta['promoted_pointer_ids'].append({'id':96,'root_id':14,'source_url':'https://beron.mon.bg/rechnik/96'})
                elif corruption=='missing-lineage':j.pop('incremental_delta')
                elif corruption=='false-previous-carry':delta['previous_audit_was_carry_forward']=True
                else:j['checked_utc']=delta['previous_audit_checked_utc']
                p.write_text(json.dumps(j),encoding='utf-8')
                self._rehash_archive_chain(b,'v140')
                with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_archived_v130_resumed_source_lineage_rejected(self):
        for corruption in ('missing-previous-carry','wrong-previous-check','same-checked-date'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE-v130.json';j=json.loads(p.read_bytes());delta=j['incremental_delta']
                if corruption=='missing-previous-carry':delta.pop('previous_audit_was_carry_forward')
                elif corruption=='wrong-previous-check':delta['previous_source_check_edition']='0.12.0'
                else:j['checked_utc']=delta['previous_audit_checked_utc']
                p.write_text(json.dumps(j),encoding='utf-8')
                self._rehash_archive_chain(b,'v130')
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

    def test_separate_crosswalk_unchanged_and_not_counted(self):
        r=load_audit();c=r['separate_source_crosswalk'];self.assertFalse(c['included_in_standard_audit'])
        self.assertEqual(c['reviewed_previously_uncited_terminal_ids'],23)
        self.assertEqual(c['now_structured_card_ids'],3);self.assertEqual(c['bridge_only_ids'],20)
        p=ROOT/c['file'];raw=p.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'31baa03cd00172fc9875c1b060a36f79b49849f02509029232d2fde039436f05')
        cjson=json.loads(raw);o=cjson['metadata_observation']
        self.assertEqual(o,c['metadata_observation'])
        self.assertEqual(o['response_sha256'],'e70f1d4d924d0dc2c9d9e46483b8a3224a2f52de83028a6e622fc4f0d4eb4265')
        self.assertEqual(o['utc_observation_interval'],['20:25:46','20:28:17'])
        self.assertNotEqual(o['response_sha256'],r['source_response_sha256'])
        cards=json.loads((ROOT/'references/editorial-cards.json').read_bytes());topics=json.loads((ROOT/'references/TOPICS.json').read_bytes())
        bridge={x['source_id'] for x in cjson['rows'] if x['status']!='new_note'}
        self.assertEqual(bridge,{93,479,549,982,996,1017,1126,1137,1549,1574,1619,1623,1635,2398,2404,2647,2823,2830,2846,2957});self.assertFalse(bridge&(reference_ids(cards)|reference_ids(topics)))
        self.assertEqual({x['source_id'] for x in cjson['rows'] if x['status']=='new_note'},{1122,1133,1729})
        self.assertEqual(r['cards_with_direct_beron_main_url'],384)
        archived=json.loads((ROOT/'references/BERON-COVERAGE-v200.json').read_bytes())
        self.assertEqual(archived['cards_with_direct_beron_main_url'],383)

    def test_crosswalk_tamper_rejected_even_if_immediate_hash_updated(self):
        for corruption in ('false-inclusion','false-count','no-check','denominator','bridge-now-structured','source-date','invalid-card'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE-v140.json';j=json.loads(p.read_bytes());cw=j['separate_source_crosswalk']
                x=b/cw['file'];record=json.loads(x.read_bytes())
                if corruption=='false-inclusion':cw['included_in_standard_audit']=True
                elif corruption=='false-count':cw['bridge_only_ids']=23
                elif corruption=='no-check':j['navigation_snapshot_validation']['independent_metadata_count_check']=False
                elif corruption=='denominator':record['metadata_observation']['leaf_nodes']=267
                elif corruption=='bridge-now-structured':record['rows'][0]['status']='new_note'
                elif corruption=='source-date':record['metadata_observation']['checked_date']='2077-01-01'
                else:record['rows'][0]['card_ids']=['unavailable']
                x.write_text(json.dumps(record),encoding='utf-8');cw['sha256']=hashlib.sha256(x.read_bytes()).hexdigest();cw['metadata_observation']=record['metadata_observation']
                p.write_text(json.dumps(j),encoding='utf-8')
                for name in ('BERON-COVERAGE-v150.json','BERON-COVERAGE.json'):
                    current=b/'references'/name
                    jcurrent=json.loads(current.read_bytes())
                    jcurrent['separate_source_crosswalk']=cw
                    current.write_text(json.dumps(jcurrent),encoding='utf-8')
                self._rehash_archive_chain(b,'v140')
                with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_exact_structured_reference_parser(self):
        rows=[{'url':'https://beron.mon.bg/rechnik/51/','supporting_urls':['https://beron.mon.bg/rechnik/62','#junk','https://beron.mon.bg.example/rechnik/999']},{'url':'https://beron.mon.bg/leksema/abc','body':'https://beron.mon.bg/rechnik/777'}]
        self.assertEqual(reference_ids(rows),{51,62})

    def clone_inputs(self,d):
        b=Path(d);(b/'references').mkdir();(b/'VERSION').write_text('0.16.0\n',encoding='ascii')
        for name in ('BERON-COVERAGE.json','BERON-COVERAGE-v090.json','BERON-COVERAGE-v100.json','BERON-COVERAGE-v110.json','BERON-COVERAGE-v120.json','BERON-COVERAGE-v130.json','BERON-COVERAGE-v140.json','BERON-COVERAGE-v150.json','BERON-SOURCE-CROSSWALK.json','editorial-cards.json','TOPICS.json'):
            shutil.copyfile(ROOT/'references'/name,b/'references'/name)
        shutil.copyfile(ROOT/'references/BERON-COVERAGE-v160.json',b/'references/BERON-COVERAGE.json')
        (b/'references/editorial-cards.json').write_bytes(canonical_v160())
        return b

    def _check_non_beron_append_mutations(self,archived=False):
        for corruption in ('missing-marker','false-marker','both-markers','wrong-count','new-date',
                           'new-check-claim','metadata-check-claim','new-reference','promotion',
                           'crosswalk-missing','crosswalk-changed','source-scope','support-beron',
                           'support-third-party','prior-prefix','wrong-previous-check','duplicate-card','fake-host','unsafe-url','wrong-consultation-path'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d)
                if archived:self._restore_v150(b)
                p=b/'references/BERON-COVERAGE.json'
                j=json.loads(p.read_bytes());delta=j['incremental_delta'];v=j['navigation_snapshot_validation']
                if corruption=='missing-marker':delta.pop('non_beron_append_unchanged')
                elif corruption=='false-marker':delta['non_beron_append_unchanged']=False
                elif corruption=='both-markers':delta['carry_forward_unchanged']=True
                elif corruption=='wrong-count':delta['appended_ibl_card_count']-=1
                elif corruption=='new-date':j['checked_utc']='2077-01-01T00:00:00+00:00'
                elif corruption=='new-check-claim':v['no_fresh_source_check']=False
                elif corruption=='metadata-check-claim':v['independent_metadata_count_check']=True
                elif corruption=='new-reference':delta['new_reference_ids'].append({'id':9999,'root_id':3080,'source_url':'https://beron.mon.bg/rechnik/9999','content_node':True,'leaf_node':True})
                elif corruption=='promotion':delta['promoted_pointer_ids'].append({'id':96,'root_id':14,'source_url':'https://beron.mon.bg/rechnik/96'})
                elif corruption=='crosswalk-missing':j.pop('separate_source_crosswalk')
                elif corruption=='crosswalk-changed':j['separate_source_crosswalk']['bridge_only_ids']=21
                elif corruption=='wrong-previous-check':delta['previous_source_check_edition']='0.13.0'
                else:
                    cp=b/'references/editorial-cards.json';cards=json.loads(cp.read_bytes())
                    if corruption=='source-scope':cards[-1]['url']='https://ibl.bas.bg/elsewhere/'
                    elif corruption=='support-beron':cards[-1]['supporting_urls']=['https://beron.mon.bg/rechnik/0']
                    elif corruption=='support-third-party':cards[-1]['supporting_urls']=['https://example.org/']
                    elif corruption=='duplicate-card':cards[-1]['id']=cards[-2]['id']
                    elif corruption=='fake-host':cards[-1]['url']='https://ibl.bas.bg.example.org/pishi_pravilno/test/'
                    elif corruption=='unsafe-url':cards[-1]['url']='https://ibl.bas.bg/pishi_pravilno/../test/'
                    elif corruption=='wrong-consultation-path':cards[-1]['url']='https://ibl.bas.bg/ezikovispravki/vaprosi/test/'
                    else:cards[0]['body']+=' changed'
                    cp.write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
                    j['input_sha256']['editorial-cards.json']=hashlib.sha256(cp.read_bytes()).hexdigest()
                p.write_text(json.dumps(j),encoding='utf-8')
                with self.assertRaises(ValueError):load_audit(b)

    def _restore_v150(self,b):
        (b/'VERSION').write_text('0.15.0\n',encoding='ascii')
        shutil.copyfile(b/'references/BERON-COVERAGE-v150.json',b/'references/BERON-COVERAGE.json')
        cp=b/'references/editorial-cards.json';cards=json.loads(cp.read_bytes())
        cp.write_text(json.dumps(cards[:582],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

    def test_current_non_beron_append_mutations_rejected(self):
        self._check_non_beron_append_mutations()

    def test_archived_v150_non_beron_append_mutations_rejected(self):
        self._check_non_beron_append_mutations(archived=True)

    def test_archived_v150_standalone_still_valid_and_distinct(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d);self._restore_v150(b)
            self.assertEqual(load_audit(b)['edition'],'0.15.0')
            run(b);actual=(b/'BERON-COVERAGE.html').read_bytes()
            self.assertIn(b'6 IBL-only consultation cards',actual)
            self.assertIn(b'The separate v0.14.0 crosswalk is inherited unchanged.',actual)

    def test_archived_v150_tamper_rejected_even_if_immediate_hash_updated(self):
        for corruption in ('wrong-source-check','fake-new-check','changed-note','removed-marker'):
            with self.subTest(corruption=corruption),tempfile.TemporaryDirectory() as d:
                b=self.clone_inputs(d);p=b/'references/BERON-COVERAGE-v150.json';j=json.loads(p.read_bytes())
                if corruption=='wrong-source-check':j['incremental_delta']['previous_source_check_edition']='0.13.0'
                elif corruption=='fake-new-check':j['navigation_snapshot_validation']['no_fresh_source_check']=False
                elif corruption=='changed-note':j['snapshot_note']+=' changed'
                else:j['incremental_delta'].pop('non_beron_append_unchanged')
                p.write_text(json.dumps(j),encoding='utf-8');self._rehash_archive_chain(b,'v150')
                with self.assertRaisesRegex(ValueError,'incremental'):load_audit(b)

    def test_archived_v140_standalone_still_valid_and_distinct(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d);(b/'VERSION').write_text('0.14.0\n',encoding='ascii')
            shutil.copyfile(b/'references/BERON-COVERAGE-v140.json',b/'references/BERON-COVERAGE.json')
            cp=b/'references/editorial-cards.json';cards=json.loads(cp.read_bytes())
            cp.write_text(json.dumps(cards[:576],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            self.assertEqual(load_audit(b)['edition'],'0.14.0')
            run(b);actual=(b/'BERON-COVERAGE.html').read_bytes()
            self.assertIn(b'independent in-memory metadata-only count consistency check',actual)
            self.assertIn(b'3 newly cited exact terminal rule references verified individually in v0.14.0',actual)

    def test_stale_corpus_and_corrupt_counts_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            b=self.clone_inputs(d); self.assertEqual(load_audit(b)['edition'],'0.16.0')
            p=b/'references/editorial-cards.json';p.write_bytes(p.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'stale'):load_audit(b)
            p.write_bytes(canonical_v160())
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
            self.assertEqual(hashlib.sha256(actual).hexdigest(),'e5bfe86a64130f3ea35fa3c871f3aedb0ecc36e9df67704b9ac49f77b854c3c6')
            self.assertIn(b'266/339',actual);self.assertIn(b'Citation breadth is not extraction',actual)
            self.assertIn(b'2,400,000',actual);self.assertIn(b'746',actual)
            self.assertIn((str(load_audit(b)['incremental_delta']['appended_ibl_card_count'])+' IBL-only consultation cards').encode(),actual)
            self.assertIn('no new БЕРОН source check, metadata count check'.encode(),actual)
            self.assertIn(b'The separate v0.14.0 crosswalk is inherited unchanged.',actual)
            self.assertNotIn(b'3 newly cited exact terminal rule references verified individually in v0.16.0',actual)
            self.assertIn(b'20 are bridge-only evidence mappings',actual);self.assertIn(b'SOURCE-CROSSWALK.html',actual)
            self.assertNotIn(b'<script',actual);self.assertNotIn(b'<img',actual)

if __name__=='__main__':unittest.main()
