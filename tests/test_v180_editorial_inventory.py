"""Exact v0.18 factual additions, source provenance and read-only interface contracts."""
from pathlib import Path
import hashlib,json,subprocess,sys,unittest
from historical_corpus import historical_v170
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'references';sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
from intent import ask

def load(p):return json.loads(Path(p).read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))
class EditorialV180(unittest.TestCase):
 def test_exact_append_and_source_census(self):
  old=historical_v170();cards=load(R/'editorial-cards.json')[:626];review=load(R/'V180-EDITORIAL-REVIEW.json');registry=load(R/'AUTHORITY-SOURCES-v180.json');byid={c['id']:c for c in cards};ids={x['id'] for x in cards[614:]}
  self.assertEqual(len(cards),len(byid));self.assertEqual(len(cards),626);self.assertEqual(cards[:614],old)
  self.assertEqual(sha(canon(cards)),'4e9b7bfef2aa06ed0d6841d9a7095c5055e49c123eb3d07239eb4e682b16a807')
  self.assertEqual(registry['counts'],{'cards':626,'structured_main_and_supporting_occurrences':824,'distinct_structured_urls':569,'cards_marked_descriptive':38});self.assertEqual(sha((R/'AUTHORITY-SOURCES-v170.json').read_bytes()),'49fe2468b7a570b0cf376da48ee3e184d469a5e1f6e5b591dace615d2c0a13ea')
  a={k:v for k,v in load(R/'intent-aliases.json').items() if k not in {c['id'] for c in load(R/'editorial-cards.json')[626:]}};self.assertEqual(sha(canon(a)),'3cc897d56c4838506f055b9f502338afc808f885e36c5f41208b60c92df79e59');self.assertEqual(sha(canon({k:v for k,v in a.items() if k not in ids})),'89c2dea115cf76b35338b8203a48be55b44daf100537eb89706aa8a5163e4688')
  self.assertEqual(ids,{x['id'] for x in review['notes']});self.assertEqual(len(ids),12);urls=set()
  for x in review['notes']:
   card=byid[x['id']];self.assertEqual(x['primary_url'],card['url']);self.assertEqual(x['supporting_urls'],card.get('supporting_urls',[]));self.assertTrue(x['why_new']);self.assertTrue(x['scope_caution']);self.assertTrue(set(x['nearest_stable_cards'])<={c['id']for c in old});self.assertNotEqual(source_family(card['url']),'unclassified');urls.update([card['url'],*card.get('supporting_urls',[])])
  self.assertEqual(len(urls),23);self.assertEqual(registry['families']['beron_lexical_reference']['main_card_urls'],1)
 def test_exact_card_sources_and_scope_are_advisory(self):
  cards=load(R/'editorial-cards.json')[:626];groups=load(R/'LANGUAGE-COVERAGE-v190.json')['groups'];client=Client();self.addCleanup(client.close);client.initialize()
  for card in cards[614:]:
   ident=card['id'];scope=next(k for k,v in groups.items() if ident in v['card_ids'])
   with self.subTest(id=ident):
    p=ask(ident,scope=scope,limit=25);m=client.call('bg_ask',query=ident,scope=scope,limit=1)['result']['structuredContent'];self.assertEqual(p['results'][:1],m['items']);self.assertEqual(p['assessment'],m['metadata']['assessment']);self.assertEqual(p['assessment']['selection'],'exact_reference');self.assertFalse(p['assessment']['automatic_edit_authorized']);self.assertFalse(p['assessment']['normative_correctness_assessed']);self.assertTrue(p['assessment']['requires_context_verification']);self.assertEqual(p['results'][0]['id'],ident);self.assertEqual(p['assessment']['evidence'][0]['source_family'],source_family(card['url']))
    self.assertEqual(cli('section',ident)[0],card)
    for url in [card['url'],*card.get('supporting_urls',[])]:
     rows=cli('section',url);self.assertEqual([x for x in rows if x['id']==ident],[card]);m=client.call('bg_section',query=url,limit=25)['result']['structuredContent'];self.assertIn(card,m['items'])
  self.assertEqual(source_family(next(c['url'] for c in cards if c['id']=='gram-v180-conditional-person-agreement')),'beron_lexical_reference')
if __name__=='__main__':unittest.main()
