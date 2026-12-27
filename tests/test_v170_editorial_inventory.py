"""Frozen factual candidate inventory and actual corrected source routes; no automatic edits."""
from pathlib import Path
import hashlib,json,subprocess,sys,unittest
from historical_corpus import historical_v160,historical_v170
from test_mcp import Client
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'references'
sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
from intent import ask

def load(p):return json.loads(Path(p).read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def cli(*args):return json.loads(subprocess.check_output([sys.executable,'-B',str(ROOT/'scripts/bgref.py'),*args],encoding='utf-8'))
class EditorialV170(unittest.TestCase):
 def test_inventory_and_sources(self):
  old=historical_v160();current=historical_v170();review=load(R/'V170-EDITORIAL-REVIEW.json');registry=load(R/'AUTHORITY-SOURCES-v170.json');byid={c['id']:c for c in current}
  self.assertEqual(len(current),len(byid));self.assertEqual(len(current),614)
  self.assertEqual([x['id']for x in current[:600]],[x['id']for x in old]);self.assertEqual(registry['counts'],{'cards':614,'structured_main_and_supporting_occurrences':801,'distinct_structured_urls':548,'cards_marked_descriptive':37})
  a={k:v for k,v in load(R/'intent-aliases.json').items() if k not in {x['id'] for x in load(R/'editorial-cards.json')[614:]}};self.assertEqual(hashlib.sha256(canon(a)).hexdigest(),'89c2dea115cf76b35338b8203a48be55b44daf100537eb89706aa8a5163e4688')
  self.assertEqual(hashlib.sha256(canon({k:v for k,v in a.items() if k not in {x['id'] for x in current[600:]}})).hexdigest(),'fdd0fd07bd8f496065aaec4f6d1df7c061abb9379e570b61692240d2aa26baf4')
  self.assertEqual({x['id']for x in current[600:]},{x['id']for x in review['additions']});self.assertEqual({x['id']for x in review['corrections']},{'tag','gram-v110-article-direct-address'})
  for x in review['additions']:
   card=byid[x['id']]
   self.assertEqual(x['primary_url'],card['url']);self.assertEqual(x['supporting_urls'],card.get('supporting_urls',[]));self.assertTrue(x['why_new']);self.assertTrue(x['scope_caution']);self.assertTrue(set(x['nearest_stable_cards'])<={c['id']for c in old});self.assertNotEqual(source_family(card['url']),'unclassified')
  self.assertEqual(registry['families']['bipm_si_quantity_standard']['main_card_urls'],0)
  self.assertEqual(registry['families']['bipm_si_quantity_standard']['structured_citation_occurrences'],1)
 def test_exact_card_and_all_correction_source_routes(self):
  cards=historical_v170();old={x['id']:x for x in historical_v160()};byid={x['id']:x for x in cards};groups=load(R/'LANGUAGE-COVERAGE.json')['groups'];client=Client();self.addCleanup(client.close);client.initialize()
  for card in [byid['tag'],byid['gram-v110-article-direct-address'],*cards[600:]]:
   ident=card['id'];scope=next(k for k,v in groups.items() if ident in v['card_ids'])
   with self.subTest(id=ident):
    p=ask(ident,scope=scope,limit=25);m=client.call('bg_ask',query=ident,scope=scope,limit=1)['result']['structuredContent'];self.assertEqual(p['results'][:1],m['items']);self.assertEqual(p['assessment'],m['metadata']['assessment']);self.assertEqual(p['assessment']['selection'],'exact_reference');self.assertFalse(p['assessment']['automatic_edit_authorized']);self.assertFalse(p['assessment']['normative_correctness_assessed']);self.assertTrue(p['assessment']['requires_context_verification']);self.assertEqual(p['results'][0]['id'],ident)
    self.assertEqual(cli('section',ident)[0],card)
    for url in [card['url'],*card.get('supporting_urls',[])]:
     rows=cli('section',url);exact=[x for x in rows if x['id']==ident];self.assertEqual(exact,[card]);m=client.call('bg_section',query=url,limit=25)['result']['structuredContent'];self.assertIn(card,m['items'])
    if ident in old:
     self.assertNotEqual(old[ident]['body'],card['body']);self.assertEqual(p['results'][0]['body'],card['body'])
  self.assertIn('Мария попита.',byid['tag']['example']);self.assertIn('собствено име',byid['tag']['body']);self.assertIn('https://beron.mon.bg/rechnik/840',byid['tag']['supporting_urls'])
  self.assertIn('https://beron.mon.bg/rechnik/331',[byid['gram-v110-article-direct-address']['url'],*byid['gram-v110-article-direct-address'].get('supporting_urls',[])])
if __name__=='__main__':unittest.main()
