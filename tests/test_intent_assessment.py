"""Contract tests for advisory intent provenance and a cautious answer policy."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import intent,semantic_intent

class AssessmentTest(unittest.TestCase):
    def assert_advisory_only(self,result):
        a=result['assessment']
        self.assertEqual(a['schema_version'],1)
        self.assertFalse(a['automatic_edit_authorized'])
        self.assertFalse(a['normative_correctness_assessed'])
        self.assertTrue(a['requires_context_verification'])
        self.assertLessEqual(len(a['evidence']),3)
        self.assertEqual([x['id'] for x in a['evidence']],[x['id'] for x in result['results'][:3]])
        return a

    def test_exact_card_lookup_is_not_a_verdict(self):
        r=intent.ask('gram-article-soft',1);a=self.assert_advisory_only(r)
        self.assertEqual(a['selection'],'exact_reference')
        self.assertEqual(a['recommended_action'],'inspect_exact_reference')
        self.assertEqual(a['evidence'][0]['match_basis'],'exact_card_id')
        self.assertEqual(a['evidence'][0]['source_kind'],'official_beron_pointer')
        self.assertTrue(a['evidence'][0]['independent_note'])
        self.assertFalse(a['evidence'][0]['official_text_bundled'])

    def test_exact_numeric_reference_resolves_but_still_requires_context(self):
        r=intent.ask('3080',5);a=self.assert_advisory_only(r)
        self.assertEqual(a['selection'],'exact_reference')
        self.assertTrue(any(x['match_basis']=='exact_section_or_url' for x in a['evidence']))

    def test_approximate_query_never_claims_resolution(self):
        r=intent.ask('how do I put punctuation when people speak in a novel');a=self.assert_advisory_only(r)
        self.assertTrue(r['results'])
        self.assertEqual(a['selection'],'inferred_candidates')
        self.assertIn(a['recommended_action'],('inspect_candidates_confirm_context','clarify_or_verify'))
        self.assertTrue(all(x['match_basis'] in ('lexical_cues','lexical_and_model','semantic_only') for x in a['evidence']))

    def test_abstention_does_not_invent_external_data(self):
        r=intent.ask('zqxvzzqvv zqxvzzqvv');a=self.assert_advisory_only(r)
        self.assertEqual(r['status'],'no_supported_match');self.assertEqual(a['selection'],'no_candidates')
        self.assertEqual(a['recommended_action'],'abstain_request_context')
        self.assertEqual(a['evidence'],[])

    def test_model_only_and_possible_matches_explicitly_request_clarification(self):
        row={'id':'unit-evidence','kind':'card','url':'https://ibl.bas.bg/pishi_pravilno/example/','authority':'Original case-specific notes','confidence':'possible match','lexical_rank':None,'semantic_rank':1}
        a=intent.assess_query('an unrelated ambiguous request',[row])
        self.assertEqual(a['selection'],'inferred_candidates')
        self.assertEqual(a['recommended_action'],'clarify_or_verify')
        self.assertEqual(a['evidence'][0]['match_basis'],'semantic_only')
        self.assertEqual(a['evidence'][0]['source_kind'],'ibe_language_pointer')
        self.assertFalse(a['normative_correctness_assessed'])

    def test_descriptive_and_topic_classification(self):
        rows=[{'id':'synthetic-research','kind':'card','url':'https://example.org/study','authority':'Original descriptive linguistic guidance','confidence':'strong match'},{'id':'map-x','kind':'topic','url':'https://beron.mon.bg/rechnik/3080','confidence':'possible match'}]
        a=intent.assess_query('not an id',rows)
        self.assertTrue(a['evidence'][0]['descriptive_scope'])
        self.assertTrue(a['evidence'][1]['online_pointer_only'])
        self.assertFalse(a['evidence'][1]['independent_note'])
        self.assertEqual(a['evidence'][1]['source_kind'],'official_beron_pointer')

    def test_fallback_keeps_advisory_policy(self):
        q='пълен член'
        r=semantic_intent.ask(q)
        self.assertEqual(r['assessment'],intent.ask(q)['assessment'])
        self.assertEqual(r['semantic']['status'],'fallback')

    def test_mcp_metadata_transmits_assessment(self):
        from test_mcp import Client
        c=Client();self.addCleanup(c.close);c.initialize()
        p=c.call('bg_ask',query='gram-article-soft',limit=1)['result']['structuredContent']
        a=p['metadata']['assessment']
        self.assertEqual(a['selection'],'exact_reference')
        self.assertFalse(a['automatic_edit_authorized'])

if __name__=='__main__':unittest.main()
