"""Black-box MCP stdio tests; run from any directory, Python stdlib only."""
import json
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT=Path(__file__).resolve().parents[1]
SERVER=ROOT/'scripts'/'mcp_server.py'

class Client:
    def __init__(self,*args):
        self.proc=subprocess.Popen([sys.executable,'-B',str(SERVER),*args],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        self.messages=queue.Queue()
        self.n=0
        threading.Thread(target=self._read,daemon=True).start()
    def _read(self):
        for line in self.proc.stdout:
            self.messages.put(line)
        self.messages.put(None)
    def send(self,message):
        self.raw(json.dumps(message,ensure_ascii=False).encode('utf-8')+b'\n')
    def raw(self,b):
        self.proc.stdin.write(b);self.proc.stdin.flush()
    def get(self):
        data=self.messages.get(timeout=40)
        if data is None: raise RuntimeError('Server exited')
        return json.loads(data.decode('utf-8'))
    def request(self,method,params=None):
        self.n+=1
        self.send({'jsonrpc':'2.0','id':self.n,'method':method,'params':params if params is not None else {}})
        got=self.get()
        assert got['id']==self.n,(self.n,got)
        return got
    def initialize(self,version='2025-06-18'):
        got=self.request('initialize',{'protocolVersion':version,'capabilities':{},'clientInfo':{'name':'offline-black-box','version':'1'}})
        self.send({'jsonrpc':'2.0','method':'notifications/initialized'})
        return got['result']
    def call(self,name,**kwargs):
        return self.request('tools/call',{'name':name,'arguments':kwargs})
    def close(self):
        self.proc.stdin.close()
        try:self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait(timeout=5)
        self.proc.stdout.close();self.proc.stderr.close()

class TestMCP(unittest.TestCase):
    def client(self,*args,initialize=True):
        c=Client(*args);self.addCleanup(c.close)
        if initialize:c.initialize()
        return c
    def payload(self,response,modern=True):
        self.assertIn('result',response,response)
        result=response['result']
        self.assertFalse(result.get('isError'),result)
        deserialized=json.loads(result['content'][0]['text'])
        if modern:self.assertEqual(result['structuredContent'],deserialized)
        else:self.assertNotIn('structuredContent',result)
        self.assertEqual(deserialized['count'],len(deserialized['items']))
        return deserialized
    def test_lifecycle_and_tools(self):
        c=self.client(initialize=False)
        self.assertEqual(c.request('tools/list')['error']['code'],-32002)
        r=c.initialize()
        self.assertEqual(r['protocolVersion'],'2025-06-18')
        self.assertEqual(r['serverInfo']['version'],(ROOT/'VERSION').read_text().strip())
        self.assertEqual(c.request('ping')['result'],{})
        tools=c.request('tools/list')['result']['tools']
        names={t['name'] for t in tools}
        self.assertEqual(names,{'bg_ask','bg_meaning','bg_rules','bg_section','bg_word','bg_forms','bg_topics','bg_stats','bg_spelling','bg_affix_forms','bg_synonyms','bg_define_bg','bg_hyphenate','bg_frequency','bg_morphology','bg_transliterate','bg_sense_context','bg_terminology','bg_iate_terms','bg_coverage','bg_valency','bg_beron_coverage','bg_fact_coverage','bg_verb_pattern'})
        self.assertTrue(all(t['annotations']['readOnlyHint'] and not t['annotations']['openWorldHint'] for t in tools))
        self.assertNotIn('bg_docs',names)
        self.assertEqual(c.request('initialize',{'protocolVersion':'2025-06-18'})['error']['code'],-32600)
    def test_older_protocol(self):
        c=self.client(initialize=False)
        self.assertEqual(c.initialize('2025-03-26')['protocolVersion'],'2025-03-26')
        self.payload(c.call('bg_stats'),modern=False)
    def test_fallback_protocol(self):
        c=self.client(initialize=False)
        self.assertEqual(c.initialize('2099-01-01')['protocolVersion'],'2025-06-18')
        self.payload(c.call('bg_stats'))
    def test_source_pointers(self):
        c=self.client()
        p=self.payload(c.call('bg_section',query='3520',limit=10))
        self.assertGreaterEqual(p['total'],4)
        self.assertTrue(any('/rechnik/3520' in item.get('url','') for item in p['items']))
        p=self.payload(c.call('bg_topics',query='audio'))
        self.assertTrue(any('online' in json.dumps(x) or 'not included' in json.dumps(x) for x in p['items']))
    def test_bulgarian_unicode(self):
        c=self.client()
        p=self.payload(c.call('bg_word',query='КНИ́ГА'))
        self.assertEqual(p['metadata']['normalized'],'книга')
        self.assertTrue(any(x.get('headword')=='книга' for x in p['items']))
        p=self.payload(c.call('bg_word',query='книгите'))
        self.assertTrue(any(x.get('headword')=='книга' and x['kind']=='reverse_form' for x in p['items']))
    def test_pagination(self):
        c=self.client()
        p=self.payload(c.call('bg_forms',query='книга',limit=2))
        self.assertEqual(p['count'],2);self.assertEqual(p['next_offset'],2)
        q=self.payload(c.call('bg_forms',query='книга',limit=2,offset=2))
        self.assertEqual(q['offset'],2);self.assertNotEqual(p['items'],q['items']);self.assertEqual(p['total'],q['total'])
        last=self.payload(c.call('bg_forms',query='книга',limit=2,offset=q['total']))
        self.assertEqual(last['items'],[]);self.assertIsNone(last['next_offset'])
    def test_concept_lookup(self):
        c=self.client()
        p=self.payload(c.call('bg_ask',query='punctuation when someone speaks',limit=5))
        self.assertTrue(p['items'])
        self.assertTrue(any('3520' in str(x.get('url','')) for x in p['items']),p)
        p=self.payload(c.call('bg_ask',query='когато някой говори и авторът уточнява',limit=3))
        self.assertTrue(p['items'])
    def test_meaning(self):
        c=self.client()
        p=self.payload(c.call('bg_meaning',query='book',limit=3))
        self.assertTrue(p['items'])
    def test_open_supplement(self):
        c=self.client()
        for tool,q,license in [('bg_spelling','книгите','GPL-2.0-only'),('bg_affix_forms','книга','GPL-2.0-only'),('bg_synonyms','красив','GPL-2.0-only'),('bg_define_bg','остров','CC BY 3.0'),('bg_hyphenate','литература','GPL-2.0-only'),('bg_frequency','книга','CC BY-SA 3.0')]:
            with self.subTest(tool=tool):
                p=self.payload(c.call(tool,query=q))
                self.assertTrue(p['items'])
                self.assertEqual(p['items'][0]['provenance']['license'],license)
                self.assertFalse(p['items'][0]['provenance']['official_beron'])
        self.assertEqual(self.payload(c.call('bg_spelling',query='../../script'))['items'],[])
    def test_argument_validation(self):
        c=self.client()
        for name,args in [('bg_word',{'query':None}),('bg_word',{}),('bg_word',{'query':42}),('bg_word',{'query':' '}),('bg_word',{'query':'x'*513}),('bg_word',{'query':'\x00'}),('bg_word',{'query':'книга','offset':True}),('bg_word',{'query':'книга','offset':-1}),('bg_word',{'query':'книга','offset':1000001}),('bg_word',{'query':'книга','limit':26}),('bg_word',{'query':'книга','limit':False}),('bg_stats',{'query':'--help'}),('bg_docs',{'query':'anything'}),('bg_word',{'query':'книга','path':'/etc/passwd'}),('shell',{}),('bg_word',[])]:
            with self.subTest(name=name,args=str(args)[:90]):
                self.assertEqual(c.request('tools/call',{'name':name,'arguments':args})['error']['code'],-32602)
    def test_notifications_parse_invalid_and_recovery(self):
        c=self.client()
        c.send({'jsonrpc':'2.0','method':'notifications/cancelled','params':{'requestId':999}})
        self.assertEqual(c.request('ping')['result'],{})
        for raw,code in [(b'{broken\n',-32700),(b'\xff\n',-32700),(b'{"x": NaN}\n',-32700),(b'[]\n',-32600),(b'{"jsonrpc":"2.0","id":"\\ud800","method":"ping"}\n',-32600),(b' '*150000+b'\n',-32600)]:
            c.raw(raw);self.assertEqual(c.get()['error']['code'],code)
        self.assertEqual(c.request('filesystem/read')['error']['code'],-32601)
        self.assertEqual(c.request('ping')['result'],{})
    def test_escaping_and_no_shell(self):
        c=self.client()
        with tempfile.TemporaryDirectory() as d:
            marker=Path(d)/'not_executed'
            for q in ['--help',f'x; touch "{marker}"', 'x$(echo test)\n\"\\\t', '../../etc/passwd']:
                p=self.payload(c.call('bg_word',query=q))
                self.assertEqual(p['items'],[])
            self.assertFalse(marker.exists())
    def test_private_explicit_opt_in(self):
        c=self.client('--include-private')
        self.assertIn('bg_docs',{x['name'] for x in c.request('tools/list')['result']['tools']})
        p=self.payload(c.call('bg_docs',query='__unfindable_92__'))
        self.assertEqual(p['total'],0)

if __name__=='__main__':unittest.main()
