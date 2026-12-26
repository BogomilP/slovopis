"""Reproducible offline data, provenance, scope, and public interface regression."""
from collections import Counter
import gzip
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from advanced_morphology import morphology, ROOT as DATA
from transliteration import transliterate
from test_mcp import Client

def cli(*args):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args]))

class TestV030(unittest.TestCase):
    def test_exact_data_counts_and_directions(self):
        for file,count,columns in [('multext-bg/wfl-bg.txt.gz',55199,3),('apertium-bg/finite-forms.tsv.gz',93226,5)]:
            with gzip.open(DATA/file,'rt',encoding='utf-8') as f:
                rows=[r.rstrip('\r\n').split('\t') for r in f]
            self.assertEqual(len(rows),count)
            self.assertTrue(all(len(r)==columns for r in rows))
            if columns==5:
                self.assertEqual(len({tuple(r) for r in rows}),93226)
                self.assertEqual(Counter(r[3] for r in rows),{'analysis,generation':90887,'analysis':1683,'generation':656})
    def test_raw_msd_and_normalization(self):
        r=morphology('КНИ́ГИТЕ')['results']
        self.assertEqual(r,morphology('книгите')['results'])
        m=next(x for x in r if x.get('raw_msd')=='Ncfp-y')
        self.assertEqual((m['surface'],m['lemma'],m['matches']),('книгите','книга',['surface']))
        self.assertEqual(dict(m['decoded_features']),{'part_of_speech':'noun','type':'common','gender':'feminine','number':'plural','definiteness':'definite'})
        for word,raw,definite in [('столът','Ncms-f','full article'),('стола','Ncms-s','short article')]:
            m=next(x for x in morphology(word)['results'] if x.get('raw_msd')==raw)
            self.assertEqual(m['decoded_features']['definiteness'],definite)
    def test_provenance_and_raw_apertium(self):
        r=morphology('книгите')['results']
        self.assertEqual({x['provenance']['license'] for x in r},{'CC BY-SA 4.0','GPL-3.0'})
        a=next(x for x in r if 'raw_tags' in x)
        self.assertEqual(a['raw_tags'],['n','f','pl','nom','def'])
        self.assertEqual(a['matches'],['surface analysis'])
        self.assertTrue(all(not x['provenance']['official_beron'] and x['provenance']['url'].startswith('https://') for x in r))
        self.assertTrue(morphology('книга')['results'])
        self.assertFalse(morphology('zzqx__unattested__!?')['results'])
    def test_direction_restrictions(self):
        a=[x for x in morphology('аболиционизмът')['results'] if x.get('directions')==['analysis']]
        self.assertTrue(a)
        self.assertTrue(all(x['matches']==['surface analysis'] for x in a))
        b=morphology('аболиционизъм')['results']
        self.assertFalse(any(x.get('directions')==['analysis'] for x in b))
        a=morphology('абдикация')['results']
        self.assertTrue(any(x.get('directions')==['generation'] and x['matches']==['lemma generation'] for x in a))
        self.assertFalse(any(x.get('directions')==['generation'] for x in morphology('абдикацията')['results']))
    def test_transliteration(self):
        for q,expected in [('БЪЛГАРИЯ, София, Жеравна; Щъркел!','BULGARIA, Sofia, Zheravna; Shtarkel!'),('Джон, Дзън, Йордан, Кольо, Мария.','Dzhon, Dzan, Yordan, Kolyo, Maria.'),('ДЖ, ДЗ, ЬО, ЙО','DZH, DZ, YO, YO'),('ЩУКА','SHTUKA'),('Со́фия № 7 / 東京','Sofia № 7 / 東京'),('Тя ѝ говори.','Tya i govori.')]:
            with self.subTest(q=q):
                r=transliterate(q)
                self.assertEqual(r['results'][0]['transliteration'],expected)
                self.assertFalse(r['results'][0]['provenance']['official_beron'])
                self.assertIn('legal',r['caution'])
        r=transliterate('ёжик, щука')['results'][0]
        self.assertIn('ё',r['unsupported_cyrillic']);self.assertIn('ё',r['transliteration'])
    def test_section_subject_scopes(self):
        cards=json.loads((ROOT/'references/editorial-cards.json').read_text(encoding='utf-8'))
        ids={x['id'] for x in cards}
        self.assertEqual(len(ids),422)
        allseen=set()
        for scope in ('orthography','grammar','punctuation','capitalization','compounds','names','formatting'):
            with self.subTest(scope=scope):
                rows=cli('section',scope)
                self.assertTrue(rows)
                seen={r['id'] for r in rows};self.assertEqual(len(seen),len(rows));self.assertTrue(seen<=ids)
                allseen.update(seen)
        self.assertEqual(len(cli('section','3080')),73)
    def test_cli_mcp_pagination(self):
        c=Client()
        self.addCleanup(c.close);c.initialize()
        result=cli('morphology','книга')['results']
        offset=0;items=[]
        while offset is not None:
            resp=c.call('bg_morphology',query='книга',limit=2,offset=offset)['result']
            self.assertFalse(resp.get('isError'));page=resp['structuredContent']
            self.assertEqual(page['total'],len(result))
            items.extend(page['items']);offset=page['next_offset']
        self.assertEqual(items,result)
        r=c.call('bg_morphology',query='zzzwwq')['result']['structuredContent']
        self.assertEqual(r['items'],[]);self.assertIsNone(r['next_offset'])
        t=c.call('bg_transliterate',query='България: София.')['result']['structuredContent']
        self.assertEqual(t['items'],cli('transliterate','България: София.')['results'])
        self.assertIsNone(t['next_offset'])
if __name__=='__main__':unittest.main()
