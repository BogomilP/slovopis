"""Additive source family classifications and unchanged advisory policy."""
from pathlib import Path
import copy
import json
import shutil
import subprocess
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from source_authority import source_family
from intent import assess_query,ask
from test_mcp import Client

CASES=[
 ('https://www.balgarskiezik.eu/4-2019/10-Ez-kultura_BG_str.%20169-171.pdf#page=2','ibe_bulgarian_language_journal_research'),
 ('https://www.balgarskiezik.eu/4-2019/10-Ez-kultura_BG_str.%20169-171.pdf#page=3','unclassified'),
 ('https://www.balgarskiezik.eu/','unclassified'),
 ('https://beron.mon.bg/rechnik/3080','beron_codified_reference'),
 ('https://beron.mon.bg/rechnik/549/','beron_codified_reference'),
 ('https://beron.mon.bg/rechnik/0','beron_preface'),
 ('https://beron.mon.bg/leksema/abcd','beron_lexical_reference'),
 ('https://beron.mon.bg/','beron_project_reference'),
 ('https://beron.mon.bg/rechnik/other','beron_project_reference'),
 ('https://ibl.bas.bg/ezikovispravki/vaprosi/example/123','ibe_consultation'),
 ('https://ibl.bas.bg/pishi_pravilno/example/','ibe_explainer'),
 ('https://ibl.bas.bg/rbe/lang/bg/%D1%80%D0%B0%D1%84%D1%82/','ibe_lexical_reference'),
 ('https://ibl.bas.bg/wp-content/uploads/study.pdf#page=57','ibe_research_or_other'),
 ('https://ibl.bas.bg/','ibe_research_or_other'),
 ('https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943','state_transliteration_act'),
 ('https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16944','unclassified'),
 ('https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf','bipm_si_quantity_standard'),
 ('https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf#page=147','unclassified'),
 ('https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf?x=1','unclassified'),
 ('https://www.bipm.org.evil.test/documents/20126/41483022/SI-Brochure-9.pdf','unclassified'),
 ('https://www.bipm.org/','unclassified'),
 ('https://dv.parliament.bg/DVWeb/showMaterialDV.jsp?idMat=16943&other=1','unclassified'),
 ('https://beron.mon.bg.evil.test/rechnik/549','unclassified'),
 ('https://beron.mon.bg@evil.test/rechnik/549','unclassified'),
 ('https://evil.test@beron.mon.bg/rechnik/549','unclassified'),
 ('https://beron.mon.bg:443/rechnik/549','unclassified'),
 ('http://beron.mon.bg/rechnik/549','unclassified'),
 ('https://ibl.bas.bg.evil.test/pishi_pravilno/example','unclassified'),
 ('https://beron.mon.bg/rechnik/../leksema/abcd','unclassified'),
 ('https://beron.mon.bg/rechnik/%2e%2e/leksema/abcd','unclassified'),
 ('https://ibl.bas.bg/rbe/%2fother','unclassified'),
 ('https://ibl.bas.bg/rbe/abc%ZZ','unclassified'),
 ('https://beron.mon.bg/rechnik/549\\extra','unclassified'),
 (' https://beron.mon.bg/rechnik/549','unclassified'),
 ('https://beron.mon.bg/rechnik/549\n','unclassified'),
 ('https://example.org','unclassified'),
 ('','unclassified'),
 (None,'unclassified'),
 (42,'unclassified'),
]
class SourceAuthority(unittest.TestCase):
 def test_classification(self):
  for url,expected in CASES:
   with self.subTest(url=url):self.assertEqual(source_family(url),expected)
 def test_only_additive_advisory_evidence(self):
  rows=[{'id':'one','kind':'card','url':'https://beron.mon.bg/rechnik/549','authority':'Original guidance','confidence':'strong match','score':10},
        {'id':'two','kind':'card','url':'https://ibl.bas.bg/wp-content/uploads/study.pdf#page=57','authority':'Original descriptive research','confidence':'possible match','score':2},
        {'id':'three','kind':'topic','url':'https://beron.mon.bg/rechnik/0','confidence':'possible match','score':1}]
  before=copy.deepcopy(rows)
  a=assess_query('one',rows)
  self.assertEqual(rows,before)
  self.assertEqual(a['selection'],'exact_reference')
  self.assertEqual(a['recommended_action'],'inspect_exact_reference')
  self.assertEqual([x['source_kind'] for x in a['evidence']],['official_beron_pointer','other_source_pointer','official_beron_pointer'])
  self.assertEqual([x['source_family'] for x in a['evidence']],['beron_codified_reference','ibe_research_or_other','beron_preface'])
  self.assertEqual(set(a['evidence'][0]),{'id','match_basis','source_kind','source_url','source_family','independent_note','online_pointer_only','official_text_bundled','descriptive_scope'})
  self.assertTrue(a['evidence'][1]['descriptive_scope'])
  self.assertTrue(a['requires_context_verification']);self.assertFalse(a['normative_correctness_assessed']);self.assertFalse(a['automatic_edit_authorized'])
  self.assertTrue(all(not x['official_text_bundled'] for x in a['evidence']))
 def test_exact_card_mcp_parity(self):
  q='gram-article-soft'
  r=ask(q,25)
  self.assertEqual(r['assessment']['evidence'][0]['source_family'],'beron_codified_reference')
  c=Client();self.addCleanup(c.close);c.initialize()
  m=c.call('bg_ask',query=q,limit=1)['result']['structuredContent']
  self.assertEqual(m['items'],r['results'][:1]);self.assertEqual(m['metadata']['assessment'],r['assessment'])
 @unittest.skipUnless(shutil.which('node'),'optional Node available for local JS helper parity')
 def test_js_exact_family_parity(self):
  cases=[x[0] for x in CASES]
  script=(ROOT/'scripts/intent-web.js').read_text(encoding='utf8')
  script+='\nconsole.log(JSON.stringify(JSON.parse(process.argv[1]).map(iSourceFamily)));\n'
  got=json.loads(subprocess.check_output(['node','-e',script,json.dumps(cases,ensure_ascii=False)],encoding='utf8'))
  self.assertEqual(got,[x[1] for x in CASES])
if __name__=='__main__':unittest.main()
