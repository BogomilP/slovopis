"""Standard-library tests; actual ONNX tests opt in to a local verified model pack."""
from pathlib import Path
import tempfile,unittest,sys,os
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
import semantic_intent as s, intent

class SemanticFallbackTests(unittest.TestCase):
 def test_no_pack_same_results(self):
  q="Как се пише пряка реч?"
  self.assertEqual(s.ask(q)["results"],intent.ask(q)["results"])
  self.assertEqual(s.ask(q)["semantic"]["status"],"fallback")
 def test_missing_pack_same_results(self):
  q="How do I use the long definite article?"
  d=ROOT/"__semantic_pack_nonexistent_test__"
  self.assertFalse(d.exists())
  self.assertEqual(s.ask(q,d)["results"],intent.ask(q)["results"])
  self.assertEqual(s.ask(q,d)["semantic"]["status"],"fallback")
 def test_local_file_pin(self):
  p=ROOT/"scripts";f=p/"semantic_intent.py"
  with self.assertRaises(ValueError):s.check_file(p,"semantic_intent.py","0"*64,f.stat().st_size)
 def test_mcp_unavailable_pack_is_explicit_fallback(self):
  from test_mcp import Client
  c=Client('--semantic-pack',str(ROOT/'__semantic_pack_nonexistent_test__'));self.addCleanup(c.close);c.initialize()
  ret=c.call('bg_ask',query='пълен член')['result']['structuredContent']
  self.assertEqual(ret['metadata']['semantic']['status'],'fallback')
  self.assertEqual(ret['items'],intent.ask('пълен член')['results'])
 def test_relative_model_path_is_rejected(self):
  with self.assertRaises(ValueError):s.local_dir('relative-pack')
 def test_corpus_scope(self):
  docs,views=s.corpus()
  self.assertEqual(len(docs),len(views))
  self.assertTrue(all(d["kind"] in ("card","topic") and d["url"].startswith("https://") for d in docs))
  self.assertEqual(len(docs),len({x["id"] for x in docs}))

@unittest.skipUnless(os.environ.get("SLOVOPIS_TEST_SEMANTIC_PACK"),"optional validated local model pack not supplied")
class SemanticModelTests(unittest.TestCase):
 def test_model_active_and_exact(self):
  q="gram-article-soft";ret=s.ask(q,os.environ["SLOVOPIS_TEST_SEMANTIC_PACK"])
  self.assertEqual(ret["semantic"]["status"],"active")
  self.assertEqual(ret["results"][0]["id"],q)
 def test_mcp_optional_model_explicit_strategies(self):
  from test_mcp import Client
  p=os.environ['SLOVOPIS_TEST_SEMANTIC_PACK'];q='пълен член'
  for strategy in ('fused','supplement'):
   c=Client('--semantic-pack',p,'--semantic-strategy',strategy)
   try:
    c.initialize();ret=c.call('bg_ask',query=q)['result']['structuredContent']
    self.assertEqual(ret['metadata']['semantic']['status'],'active')
    if strategy=='supplement':self.assertEqual(ret['items'],intent.ask(q)['results'])
    self.assertTrue(ret['items'])
   finally:c.close()
 def test_results_are_source_linked(self):
  q="Какво да направя, ако не знам къде е запетаята в сложното изречение?"
  ret=s.ask(q,os.environ["SLOVOPIS_TEST_SEMANTIC_PACK"])
  self.assertEqual(ret["semantic"]["status"],"active")
  self.assertTrue(ret["results"])
  self.assertTrue(all("url" in r and "semantic_cosine" in r for r in ret["results"]))

if __name__=="__main__":unittest.main()
