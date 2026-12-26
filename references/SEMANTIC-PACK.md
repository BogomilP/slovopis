# Optional local multilingual semantic pack — experimental 0.4.0

The default retrieval engine remains fully offline and dependency-free. The optional encoder is not a universal proof of Bulgarian correctness; it is a candidate-ranking aid for a local Python 3.10+ process. No model or wheel is committed to this source repository, no online inference or API is used, and the optional setup never runs automatically as part of a query.

## Model, license, pins

Original [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3) and independently quantized [deepfile/multilingual-e5-small-onnx-qint8](https://huggingface.co/deepfile/multilingual-e5-small-onnx-qint8/tree/953f3cbda2dea51e7e2845d697366e0f65925958) both explicitly declare MIT in their model cards. E5 uses 384-dimensional embeddings and supports Bulgarian and English among its multilingual data. Cite Wang et al., *Multilingual E5 Text Embeddings: A Technical Report* ([arXiv:2402.05672](https://arxiv.org/abs/2402.05672)). No Bulgarian editorial accuracy guarantee follows from language coverage. The converter's AVX2-specific unsigned int8 artifact is selected, not any AVX512-only variant. Keep the model attribution and original model cards/notice with any distributed model pack.

| Pinned artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| [model_quint8_avx2.onnx](https://huggingface.co/deepfile/multilingual-e5-small-onnx-qint8/resolve/953f3cbda2dea51e7e2845d697366e0f65925958/onnx/model_quint8_avx2.onnx) | 118,388,296 | 7486bedf9a52c6bab73586272c5bdc866ac077a77d6aac4ff1d8f3bdb02c7610 |
| [paired tokenizer.json](https://huggingface.co/deepfile/multilingual-e5-small-onnx-qint8/resolve/953f3cbda2dea51e7e2845d697366e0f65925958/tokenizer.json) | 17,082,800 | cd98e5698b201ba914efb8c18b6709fa8735ab71dcad8d2b431e52e8bf68d932 |

The source config and converter config are pinned in setup code. Original source model card and converter card are fetched and verified against exact Git-blob SHA-1 metadata; the large LFS model/tokenizer against SHA-256. Setup is bounded by the published byte sizes: no crawling, dynamic model resolution, or model-supplied Python. A local fixed graph is executed with CPUExecutionProvider only. ONNX Runtime is MIT, [official installation](https://onnxruntime.ai/docs/install/), [quantization documentation](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html); Tokenizers is Apache-2.0 ([license](https://github.com/huggingface/tokenizers/blob/main/LICENSE)). NumPy and transitive dependencies retain their own licenses. The original model card is not a substitute for dependency notices.

## Optional setup

From the complete release folder create a separate environment (example Python 3.12):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install onnxruntime==1.22.1 tokenizers==0.22.1 numpy==2.3.5
.venv/bin/python tools/setup_semantic_pack.py --pack "/absolute/local/path/to/semantic-pack"
.venv/bin/python tools/build_semantic_pack.py --pack "/absolute/local/path/to/semantic-pack"
.venv/bin/python scripts/semantic_intent.py --pack "/absolute/local/path/to/semantic-pack" "What mark goes before an explanation following a dialogue?"
```

On Windows use `.venv\Scripts\python.exe` and an absolute Windows path. Setup and initial dependency installation need Internet access unless the corresponding authenticated wheels and model files were acquired previously. The setup command is explicit; a user with an already verified transferred pack can skip it. The model and tokenizer together occupy 135,471,096 bytes (~129.2 MiB), and optional vectors are very small. Runtime has no need for CUDA, PyTorch, Transformers or hosted APIs. A specifically tested Linux wheel lock is kept separately from the source release; produce a Windows-specific lock with wheel bytes and SHA-256 before offline deployment, rather than passing a Linux wheel lock to Windows. Python 3.8 remains sufficient for the base reference.

For no-internet execution, use the local executable and explicit `--pack` path. The default CLI and MCP server remain unchanged unless an administrator explicitly supplies `--semantic-pack`. Example using the optional environment:

```sh
.venv/bin/python scripts/bgref.py --semantic-pack "/absolute/local/path/to/semantic-pack" ask "How do I mark a speaker break?"
.venv/bin/python scripts/mcp_server.py --semantic-pack "/absolute/local/path/to/semantic-pack" --semantic-strategy fused
```

The latter command is a stdio process to register with an MCP client, not a daemon; use the interpreter inside the optional environment. `--semantic-strategy supplement` keeps the deterministic ranking and provides separate semantic candidates in structured metadata. Existing tools and private-document opt-in remain unchanged. The optional model path is a server startup setting, not a query-controlled arbitrary file path. Do not hot-swap another agent’s active deployment.

 Do not call `from_pretrained`, Hub downloads or remote inference. For fully offline dependency installation, prepare a verified wheel directory on an approved connected environment, transfer it, and install with `pip --no-index --find-links`. Pin all resolved dependencies, retain their licenses and exact files/hashes. The installed model uses source-specific MIT terms; the original writing cards retain CC BY 4.0.

## How it works

The build script embeds only canonical original editorial cards and public topic pointers, not owner imports, conversation material, manuscript data or unrelated files. There are two separate text views per card: bilingual title and cues, and the original explanatory passage. Normalized vectors use E5 `passage: ` and queries use `query: ` in both languages, attention-mask mean pooling and L2 normalization. The manifest binds model, tokenizer, canonical card/topic/alias hashes, vector-file hash, exact ordered IDs and dimensions. Runtime validates pinned model sizes/hashes and numeric NPY (no pickle); stale or modified packs fall back instead of regenerating or fetching. Optional `--strategy supplement` leaves deterministic results in the original order and adds source-linked semantic candidates separately. Experimental `--strategy fused` interleaves lexical and model candidates, promotes only supported dual-view matches, and retains exact ID/section precedence. Quantized float cosine is a relevance score, not a probability, and thresholds are heuristics tuned on historical known development prompts, not universal accuracy guarantees.

A separate local process with no valid pack gives unchanged lexical results plus explicit fallback metadata; no automatic download, installation or hidden recovery. Private imports stay excluded. Query processing is local but a calling agent's own model provider may receive the returned excerpts. No persistent server or background worker is required.

## Verification

Run the standard-library fallback tests:

```sh
python3 -B -m unittest discover -s tests -p test_semantic_intent.py -v
```

For actual model tests set `SLOVOPIS_TEST_SEMANTIC_PACK` to the verified pack path in the optional environment, and run the same suite there. (This environment variable is for tests only, not automatic runtime model discovery.) Before adoption, compare preserved baseline and optional ranking on independently held-out bilingual prompts and unrelated negative queries. Verify peak memory, cold/warm latency, token IDs, finite unit vectors, exact ID lookup and source links against the actual consuming version. A fresh corpus edit intentionally invalidates the old pack. Regenerate vectors only after an authorized explicit rebuild. Keep weight binaries, downloaded artifacts, venvs, build caches and optional vector packs out of Git.

### Cloud prototype evidence (2026-12-26; not a new held-out evaluation)

Build on the frozen 298-card + 29-topic version: 327 documents, 654 passage views, 1,004,672-byte numeric array. Its SHA-256 is `5bdd40ef705a4359799c50d88fd3ee049c0d3c06b04a53724648df498df4ec5c`. With Python 3.12.16 and the pinned dependency versions above, 14 Bulgarian/English tokenization comparisons against the official tokenizer yielded identical token IDs and attention masks. Six optional model/fallback tests passed. The isolated query process consumed ~586 MiB peak RSS, cold first query 0.954 seconds, median warm query 12.14 ms, maximum 20.43 ms, with Python socket APIs blocked to test local behavior. These are measurements on the cloud system, not a Lenovo or phone benchmark; client subprocess-per-request startup can recur. Native ORT telemetry is disabled; the Python socket test alone is not an operating-system egress audit.

On 42 **already known** historical in-scope v0.3 prompts, deterministic top-1/top-3/top-5 were 24/33/33; final experimental fusion 27/35/38. Both rejected all four known unrelated inputs. Supplemented mode preserves deterministic ordering (46/46 comparisons). These prompts informed selection of the guarded fusion strategy and are explicitly development/regression data, not a newly independent performance claim. Run new unseen Bulgarian/English queries before selecting fusion over the default. The separate supplemental mode is useful even if rank fusion fails to improve independent results.

## Measured v0.4.0 results

On a fresh, predeclared 30-positive/6-unrelated bilingual coverage sample, acceptable card retrieval improved from 10/30 top-one and 16/30 top-three (base) to 17/30 and 25/30 (fused); top-five 20/30 versus 25/30. Both rejected 6/6 unrelated prompts. Independently authored cases were hidden from the model development process. See [versioned validation](VALIDATION.json) and full test reports; this is a targeted small sample. Misranking remains: secondary citations, adjective articles, count-of-set contexts and some title/dash questions can fail. Every candidate still needs source verification. Cloud CPU only: mean per-process test 1.141s (including loading), isolated cold first query 0.954s, median warm 12.14ms, approximate peak RSS 586 MiB. No online model inference was invoked. Windows dependency preparation is separate and does not constitute a Windows hardware model test.

## Prebuilt optional offline add-ons

Keep these separate from the unchanged, dependency-free base release:

| Archive | SHA-256 | Size |
| --- | --- | ---: |
| `Slovopis-v0.4.0-E5-AVX2-model-pack.zip` | `b118602219ebb86d4ee9a4153bbc248dbd59ed918ee70914899bab17253a8c37` | 88,675,387 B |
| `Slovopis-v0.4.0-Windows-x64-CP312-offline-dependencies.zip` | `ff53fe4352bf2a6b1fb42c2c6e17def286d077644ce816ade021fac9f1633c90` | 42,314,025 B |
| `Slovopis-v0.4.0-Linux-x64-CP312-offline-dependencies.zip` | `6a65c0cdf10b9a8401f32de800cf3da624244eccf89332244c6e19913d04b321` | 51,208,943 B |

The model ZIP contains nine verified frozen files and no optional verification-only tokenizer, wheels, private data or application configuration. The Windows wheelhouse contains 26 official PyPI wheels, including the two Windows-specific dependencies; the Linux wheelhouse contains 24. Both include a complete pinned hash lock, wheel metadata/provenance, preserved embedded licenses and the matching external Apache-2.0 notice for the Tokenizers 0.22.1 wheel. The target ABI and marker closure (28 required Windows dependency edges, 26 Linux edges) and exact PyPI per-file size/SHA-256 were verified, plus offline pip dry-runs with `--no-index --require-hashes`. This is not a Windows execution test or a universal Python installer: the target needs its own x64 CPython 3.12 environment. The Linux example assumes x86_64 glibc >= 2.28. Windows may need the already-installed compatible Microsoft VC++ x64 runtime.

Extract the official base release, model ZIP and correct dependency ZIP into separate directories. From the extracted dependency ZIP, create a **new** virtual environment and install only the locked wheelhouse; for example on PowerShell:

```powershell
py -3.12 -m venv C:/Slovopis/v040-semantic-venv
& C:/Slovopis/v040-semantic-venv/Scripts/python.exe -m pip install --no-index --only-binary=:all: --require-hashes --find-links ./wheelhouse -r ./requirements.txt
& C:/Slovopis/v040-semantic-venv/Scripts/python.exe -m pip check
```

Choose the absolute base release path and extracted model `semantic-pack/` directory, then run the additional CLI mode with the new virtual environment's Python. The identical explicit arguments apply to a **separate** supported MCP stdio registration, using that executable as `command` and the absolute `scripts/mcp_server.py` path. For example:

```json
{
  "mcpServers": {
    "slovopis-v040-semantic": {
      "command": "C:/Slovopis/v040-semantic-venv/Scripts/python.exe",
      "args": [
        "-B",
        "C:/Slovopis/v040/bg-writing-offline/scripts/mcp_server.py",
        "--semantic-pack",
        "C:/Slovopis/v040-model/semantic-pack",
        "--semantic-strategy",
        "supplement"
      ]
    }
  }
}
```

The example paths must be adapted to the local installation. Use `supplement` to preserve deterministic ordering or select `fused` explicitly after evaluating that experimental mode's results. The old CLI and MCP registration can stay unchanged. No global installation, registry edit, paid inference, active-job restart or model download happens at query time.
