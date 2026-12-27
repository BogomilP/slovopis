"""Append-only factual additions; exact source-locator and cue integrity, not grammar certification."""
from pathlib import Path
import collections,hashlib,json,sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
from beron_coverage import reference_ids,load_audit
from intent import ask
from test_mcp import Client
from historical_corpus import canonical_v160
R=ROOT/'references'
IDS={
'gram-v160-senior-article','gram-v160-implicit-number-gender','gram-v160-legal-entity-count',
'gram-v160-present-noun-adjective','gram-v160-euro-invariant','gram-v160-reception-definiteness',
'gram-v160-horn-plural','gram-v160-country-list-bare-name','gram-v160-embedded-tense','gram-v160-participle-se',
'gram-v160-negative-perfect','punct-v160-takmo','punct-v160-initial-da-subject','gram-v160-definitional-oznachava',
'usage-v160-overlap-cover','gram-v160-verb-variants','gram-v160-neuter-referent','punct-v160-embedded-quote-agreement'}
def sha(data):return hashlib.sha256(data).hexdigest()
def canon(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
class V160(unittest.TestCase):
 def setUp(self):
  self.raw=canonical_v160();self.cards=json.loads(self.raw);self.new=self.cards[582:]
 def test_preserve_exact_cards_and_alias_prefix(self):
  self.assertEqual(len(self.cards),600);self.assertEqual(len({c['id'] for c in self.cards}),600)
  self.assertEqual(sha(canon(self.cards[:582])),'cd4e1a605e44fdd0f498e069804b797f1d36e8752bb3d0fd6c9d7b1998f598e8')
  self.assertEqual(sha(self.raw),'337245af6173e44b29510dcd8f7d28f1f20c67389846c2639a719b4cadbae27f')
  self.assertEqual(IDS,{c['id'] for c in self.new})
  a=json.loads((R/'intent-aliases.json').read_bytes());self.assertEqual(IDS,IDS & a.keys())
  self.assertEqual(sha(canon({k:v for k,v in a.items() if k not in IDS and k not in {c['id']for c in json.loads((R/'editorial-cards.json').read_bytes())[600:]}})),'d20cd8c1acc46a77d4664e2728b1874b24a88340264a8ea6bd88277f685c985d')
 def test_source_inventory_and_source_dates(self):
  audit=json.loads((R/'AUTHORITY-SOURCES-v160.json').read_bytes())
  self.assertEqual(audit['edition'],'0.16.0');self.assertEqual(audit['corpus_sha256'],sha(self.raw))
  self.assertEqual(audit['counts'],{'cards':600,'structured_main_and_supporting_occurrences':771,'distinct_structured_urls':529,'cards_marked_descriptive':37})
  rv=json.loads((R/'V160-EDITORIAL-REVIEW.json').read_bytes());index={n['id']:n for n in rv['notes']};self.assertEqual(set(index),IDS)
  old={x['id'] for x in self.cards[:582]}; family_counts=collections.Counter()
  for c in self.new:
   r=index[c['id']]; self.assertEqual(r['url'],c['url']);self.assertRegex(r['source_publication_date'],r'^20\d\d-\d\d-\d\d$')
   self.assertTrue(set(r['overlap_candidates'])<=old);self.assertTrue(r['why_distinct']);self.assertTrue(r['original_example'])
   self.assertIn('Independently authored',c['authority']);self.assertTrue(c['body'] and c['example'] and c['tags'])
   family_counts[source_family(c['url'])]+=1
   self.assertEqual([x['url']for x in r['additional_sources']],c.get('supporting_urls',[]))
  self.assertEqual(family_counts,{'ibe_consultation':12,'ibe_explainer':6})
  self.assertEqual(reference_ids(self.cards),reference_ids(self.cards[:582]));self.assertTrue(load_audit()['incremental_delta']['in_place_correction_epoch']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v200.json').read_bytes())['incremental_delta']['ledger_gap_append_unchanged']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v180.json').read_bytes())['incremental_delta']['rule_navigation_append_unchanged']);self.assertTrue(json.loads((ROOT/'references/BERON-COVERAGE-v170.json').read_bytes())['incremental_delta']['corrected_corpus_epoch']);self.assertTrue(json.loads((R/'BERON-COVERAGE-v160.json').read_bytes())['incremental_delta']['non_beron_append_unchanged'])
 def test_exact_candidates_scopes_and_mcp_source_non_verdict(self):
  c=Client();self.addCleanup(c.close);c.initialize()
  for card in self.new:
   ident=card['id'];scope='usage' if ident.startswith('usage-')else ('formatting' if ident=='punct-v160-embedded-quote-agreement' else 'punctuation' if ident.startswith('punct-')else 'grammar')
   with self.subTest(id=ident):
    r=ask(ident,limit=25,scope=scope);a=r['assessment'];self.assertEqual(r['results'][0]['id'],ident)
    self.assertEqual(a['selection'],'exact_reference');self.assertEqual(a['evidence'][0]['source_family'],source_family(card['url']))
    self.assertFalse(a['automatic_edit_authorized']);self.assertFalse(a['normative_correctness_assessed']);self.assertTrue(a['requires_context_verification'])
    m=c.call('bg_ask',query=ident,scope=scope,limit=1)['result']['structuredContent']
    self.assertEqual(m['items'],r['results'][:1]);self.assertEqual(m['metadata']['assessment'],a)
