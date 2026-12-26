"""Stable BVFL exact lookup contracts; original test inputs, local data only."""
import hashlib
import gzip
import tempfile
from unittest.mock import patch
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from valency import lookup, DATA, _load
from test_mcp import Client


class TestValency(unittest.TestCase):
    def test_exact_and_filters(self):
        for lemma,prep,count in [('помагам','на',24),('завися','от',10),('вярвам','в',4),('плащам','заради',2),('говоря','в полза на',5)]:
            r=lookup(lemma,preposition=prep,limit=100)
            self.assertEqual(r['matched_rows'],count)
            self.assertEqual(r['status'],'found')
            self.assertEqual(r['source']['license'],'CC BY 3.0')
            self.assertEqual(r['source_url'],r['source']['archive_url'])
            self.assertTrue(all(x['match']=='exact_source_lemma' and x['frame_tree']['tag']=='F' for x in r['rows']))
        self.assertEqual(lookup('  ПОМАГАМ  ')['rows'],lookup('помагам')['rows'])
        r=lookup('помагам',definition_contains='съдействие',limit=100)
        self.assertGreater(r['matched_rows'],0);self.assertTrue(all('съдействие' in x['definition'].casefold() for x in r['rows']))

    def test_absence_and_alias(self):
        for q,p,status in [('помогамъ',None,'not_found'),('боя',None,'not_found'),('помагам','срещу','no_matching_frames')]:
            r=lookup(q,preposition=p)
            self.assertEqual(r['status'],status)
            self.assertEqual(r['rows'],[])
            self.assertIn('does not imply ungrammaticality',r['interpretation'])
        r=lookup('разчитам',limit=100)
        self.assertEqual(r['matched_rows'],13)
        self.assertEqual(r['matching_source_lemmas'],['разчитам','разчитам (се)'])
        self.assertTrue(r['multiple_matching_rows'])
        self.assertEqual({x['match'] for x in r['rows']},{'exact_source_lemma','explicit_optional_reflexive_alias'})
        self.assertEqual([x['row_id'] for x in lookup('разчитам се')['rows']],[x['row_id'] for x in lookup('разчитам (се)')['rows']])

    def test_sense_key_and_preservation(self):
        a,b=lookup('cut%2:30:06::',limit=100),lookup('decrease%2:30:01::',limit=100)
        self.assertEqual(a['query']['mode'],'wordnet_key')
        self.assertEqual(a['matched_rows'],10)
        self.assertEqual([x['row_id'] for x in a['rows']],[x['row_id'] for x in b['rows']])
        self.assertTrue(all(x['match']=='exact_source_wordnet_key' and len(x['wordnet_sense_keys'])==2 for x in a['rows']))
        self.assertEqual(lookup('unlisted%2:00:00::')['query']['mode'],'wordnet_key')
        self.assertEqual(lookup('unlisted%2:00:00::')['status'],'not_found')
        self.assertEqual(lookup('CUT%2:30:06::')['status'],'not_found')
        self.assertEqual(lookup('cut%bad')['status'],'not_found')

    def test_complete_row_schema_and_pagination(self):
        _,rows,exact,alias,wordnet=_load()
        self.assertEqual(len(rows),9574);self.assertEqual(rows[-1]['row_id'],'bvfl-2020:09574')
        self.assertEqual(max(len(set(exact.get(q,[])+alias.get(q,[]))) for q in set(exact)|set(alias)),92)
        self.assertEqual(max(len(set(v)) for v in wordnet.values()),32)
        ids=[];offset=0
        while offset is not None:
            r=lookup('остана',offset=offset,limit=17)
            ids.extend(x['row_id'] for x in r['rows']);offset=r['next_offset']
        self.assertEqual((len(ids),len(set(ids))),(92,92))
        self.assertEqual(lookup('остана',offset=100)['rows'],[])
        mixed=[x for x in lookup('остана',limit=100)['rows'] if x['definition_layout']=='mixed_embedded_frame']
        self.assertEqual(len(mixed),7)
        self.assertTrue(all(x['definition_tree']['children'][0]['tag']=='F' and x['embedded_definition_frame_preposition_labels']==['без'] for x in mixed))
        self.assertEqual(sum(r['definition_layout']=='blank' for r in rows),3)

    def test_invalid_args(self):
        for args in ({'query':'x\ny'}, {'query':'x\x7f'}, {'query':'x\u200b'}, {'query':'x\u2028'}, {'query':' '},
                     {'query':'x'*257},{'query':'помагам','preposition':''},{'query':'помагам','definition_contains':'\0'},
                     {'query':'помагам','offset':-1},{'query':'помагам','limit':101},{'query':'помагам','offset':True}):
            with self.assertRaises(ValueError):lookup(**args)

    def test_cli_no_writes_and_option_order(self):
        before=(DATA.stat().st_mtime_ns,hashlib.sha256(DATA.read_bytes()).digest())
        base=[sys.executable,'-B',str(ROOT/'scripts/bgref.py'),'valency']
        first=subprocess.run(base+['помагам','--preposition','на','--limit','2'],capture_output=True,check=True)
        second=subprocess.run(base+['--preposition','на','--limit','2','помагам'],capture_output=True,check=True)
        self.assertEqual(json.loads(first.stdout),json.loads(second.stdout))
        self.assertEqual(before,(DATA.stat().st_mtime_ns,hashlib.sha256(DATA.read_bytes()).digest()))
        bad=subprocess.run(base+['помагам','--limit','-1'],capture_output=True)
        self.assertEqual(bad.returncode,2)

    def test_mutated_local_data_fails_closed(self):
        import valency
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'mutated.json.gz'
            raw=gzip.open(DATA,'rb').read().replace(b'CC BY 3.0',b'CC BY 4.0',1)
            with gzip.open(path,'wb') as f:f.write(raw)
            valency._load.cache_clear()
            try:
                with patch.object(valency,'DATA',path):
                    with self.assertRaisesRegex(ValueError,'reviewed stable snapshot'):valency.lookup('помагам')
            finally:valency._load.cache_clear()

    def test_mcp_schema_filters_pagination_and_old_contract(self):
        c=Client();self.addCleanup(c.close);c.initialize()
        tools={t['name']:t for t in c.request('tools/list')['result']['tools']}
        props=tools['bg_valency']['inputSchema']['properties']
        self.assertEqual(set(props),{'query','offset','limit','preposition','definition_contains'})
        self.assertEqual(set(tools['bg_word']['inputSchema']['properties']),{'query','offset','limit'})
        a=c.call('bg_valency',query='помагам',preposition='НА',definition_contains='съдействие',limit=2)['result']
        self.assertFalse(a['isError'])
        v=a['structuredContent'];self.assertEqual(v,json.loads(a['content'][0]['text']))
        self.assertEqual(v['count'],2)
        self.assertEqual(v['metadata']['source']['license'],'CC BY 3.0')
        self.assertFalse(v['metadata']['backend_truncated'])
        self.assertEqual(v['metadata']['matched_rows'],v['total'])
        b=c.call('bg_valency',query='помагам',preposition='НА',definition_contains='съдействие',offset=2,limit=2)['result']['structuredContent']
        self.assertFalse({x['row_id'] for x in v['items']} & {x['row_id'] for x in b['items']})
        for bad in ({'query':'\n'},{'query':'x','preposition':None},{'query':'x','definition_contains':'x\x7f'},{'query':'x','file':'bad'}):
            self.assertEqual(c.call('bg_valency',**bad)['error']['code'],-32602)
        self.assertEqual(c.call('bg_word',query='книга',preposition='на')['error']['code'],-32602)
        notfound=c.call('bg_valency',query='помогамъ')['result']['structuredContent']
        self.assertEqual(notfound['metadata']['status'],'not_found')
        self.assertEqual(notfound['items'],[])


if __name__=='__main__':unittest.main()
