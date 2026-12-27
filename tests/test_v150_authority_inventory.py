"""Authority venue metadata and six distinct original case expansions; no normative automation."""
import collections,hashlib,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
from beron_coverage import reference_ids,load_audit
from intent import ask
from historical_corpus import historical_v160
class TestV150(unittest.TestCase):
 def test_exact_prior_prefix_and_only_six_new_cases(self):
  cards=historical_v160();self.assertGreaterEqual(len(cards),582);cards=cards[:582]
  self.assertEqual(hashlib.sha256((json.dumps(cards[:576],ensure_ascii=False,indent=2)+'\n').encode()).hexdigest(),'7ce4a6148203ab9e73d272fa81477d1d816dfff018dcdde069cfd0a3e23c66fb')
  ids={'syntax-v150-numbered-referents','gram-v150-moga-mozhe','syntax-v150-modal-necessary','gram-v150-negative-future','usage-v150-zaimstvam','punct-v150-letter-signature'}
  self.assertEqual({c['id']for c in cards[576:]},ids);self.assertEqual(len({c['id']for c in cards}),582)
  for c in cards[576:]:
   self.assertTrue(c['body'] and c['example'] and c['tags']);self.assertEqual(source_family(c['url']),'ibe_explainer');self.assertIn('Independently authored',c['authority']);self.assertFalse(c.get('supporting_urls'))
   r=ask(c['id'],limit=1);self.assertEqual(r['results'][0]['id'],c['id']);self.assertEqual(r['assessment']['evidence'][0]['source_family'],'ibe_explainer');self.assertEqual(r['assessment']['evidence'][0]['source_kind'],'ibe_language_pointer');self.assertFalse(r['assessment']['automatic_edit_authorized']);self.assertFalse(r['assessment']['normative_correctness_assessed'])
  self.assertEqual(reference_ids(cards),reference_ids(cards[:576]));self.assertTrue(load_audit()['incremental_delta']['in_place_correction_epoch']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v200.json').read_bytes())['incremental_delta']['ledger_gap_append_unchanged']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v180.json').read_bytes())['incremental_delta']['rule_navigation_append_unchanged']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v170.json').read_bytes())['incremental_delta']['corrected_corpus_epoch']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v150.json').read_bytes())['incremental_delta']['non_beron_append_unchanged'])
 def test_authority_census_from_exact_canonical_cards(self):
  cards=historical_v160()[:582];raw=(json.dumps(cards,ensure_ascii=False,indent=2)+'\n').encode();audit=json.loads((ROOT/'references/AUTHORITY-SOURCES-v150.json').read_bytes());urls=[u for c in cards for u in [c['url']]+c.get('supporting_urls',[])];self.assertEqual(audit['corpus_sha256'],hashlib.sha256(raw).hexdigest());self.assertEqual(audit['edition'],'0.15.0');self.assertEqual(audit['counts'],{'cards':582,'structured_main_and_supporting_occurrences':752,'distinct_structured_urls':510,'cards_marked_descriptive':37})
  main=collections.Counter(source_family(c['url'])for c in cards);occ=collections.Counter(map(source_family,urls));unique=collections.Counter(map(source_family,set(urls)))
  self.assertEqual(set(audit['families']),set(occ));self.assertNotIn('unclassified',occ)
  for family,row in audit['families'].items():self.assertEqual((row['main_card_urls'],row['structured_citation_occurrences'],row['distinct_structured_urls']),(main[family],occ[family],unique[family]));self.assertTrue(row['evidential_role'])
  self.assertEqual(main['ibe_explainer'],76);self.assertEqual(main['ibe_consultation'],106);self.assertEqual(main['beron_preface']+main['beron_codified_reference'],383)
