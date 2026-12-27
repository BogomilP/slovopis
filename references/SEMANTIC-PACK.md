# Optional local multilingual semantic pack — 0.21.1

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

## Historical v0.4.0 natural-language results

On a fresh, predeclared 30-positive/6-unrelated bilingual coverage sample, acceptable card retrieval improved from 10/30 top-one and 16/30 top-three (base) to 17/30 and 25/30 (fused); top-five 20/30 versus 25/30. Both rejected 6/6 unrelated prompts. Independently authored cases were hidden from the model development process. See [versioned validation](VALIDATION.json) and full test reports; this is a targeted small sample. Misranking remains: secondary citations, adjective articles, count-of-set contexts and some title/dash questions can fail. Every candidate still needs source verification. Cloud CPU only: mean per-process test 1.141s (including loading), isolated cold first query 0.954s, median warm 12.14ms, approximate peak RSS 586 MiB. No online model inference was invoked. Windows dependency preparation is separate and does not constitute a Windows hardware model test.

## Prebuilt optional offline add-ons

Keep these separate from the unchanged, dependency-free base release:

| Archive | SHA-256 | Size |
| --- | --- | ---: |
| `Slovopis-v0.4.0-E5-AVX2-model-pack.zip` | `b118602219ebb86d4ee9a4153bbc248dbd59ed918ee70914899bab17253a8c37` | 88,675,387 B |
| `Slovopis-v0.4.0-Windows-x64-CP312-offline-dependencies.zip` | `ff53fe4352bf2a6b1fb42c2c6e17def286d077644ce816ade021fac9f1633c90` | 42,314,025 B |
| `Slovopis-v0.4.0-Linux-x64-CP312-offline-dependencies.zip` | `6a65c0cdf10b9a8401f32de800cf3da624244eccf89332244c6e19913d04b321` | 51,208,943 B |

The model ZIP contains nine verified frozen files and no optional verification-only tokenizer, wheels, private data or application configuration. The v0.4.0 Windows CP3.12 wheelhouse contains 26 official PyPI wheels, including the two Windows-specific dependencies; the Linux CP3.12 wheelhouse contains 24. Both include a complete pinned hash lock, wheel metadata/provenance, preserved embedded licenses and the matching external Apache-2.0 notice for the Tokenizers 0.22.1 wheel. The target ABI and marker closure (28 required Windows dependency edges, 26 Linux edges) and exact PyPI per-file size/SHA-256 were verified, plus offline pip dry-runs with `--no-index --require-hashes`. This is not a Windows execution test or a universal Python installer: the target needs its own x64 CPython 3.12 environment. The Linux example assumes x86_64 glibc >= 2.28. Windows may need the already-installed compatible Microsoft VC++ x64 runtime.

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


## v0.5.0 update without downloading the model again

The publisher-pinned MIT AVX2 model weights and tokenizer are exactly unchanged. The new reference has 377 documents (346 original cards + 31 topic pointers), encoded in 754 views. Its version-bound vectors are 1,158,272 bytes, SHA-256 `06cdd327e31866ea8bb3ec63cc0981a15d2c5e303732daace7794e2c09472c63`. They cannot be used with an older corpus.

| New optional archive | SHA-256 | Compressed bytes |
| --- | --- | ---: |
| `Slovopis-v0.5.0-E5-vector-update.zip` | `a0799cbbd5476f2ae9b9ff1940247a3603057e1d640d3343d63bc05178c67f9f` | 1,069,839 |
| `Slovopis-v0.5.0-Windows-x64-CP311-offline-dependencies.zip` | `7222a81121681e6f93a5819ce3a842194abd6092c035588b55587586c0a75873` | 42,616,488 |

First-time setup may use the v0.4.0 model ZIP (the weights are identical) and the correct optional CPython wheelhouse, then apply the v0.5.0 vector update. Already equipped users only need the small update and the new base release. To create a NEW pack, from the **v0.5.0** base release run:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v040/semantic-pack" --vector-update "/absolute/local/Slovopis-v0.5.0-E5-vector-update.zip" --to-pack "/absolute/local/v050-semantic-pack" --sha256 a0799cbbd5476f2ae9b9ff1940247a3603057e1d640d3343d63bc05178c67f9f
```

The updater validates exact old model/tokenizer/config/model-card bytes and notice, update archive hash/size, exact three ZIP members, matching reference corpus/ordered IDs, numeric file size and digest. It copies into a deliberately new directory, without changing the prior pack or executable; explicit local E5 CPU query verified on the updated pack after copy. Reserve approximately 137 MB extracted storage for each complete pack (a physical copy protects the older version). No new model download. Do not copy unverified vectors or replace old files in place. The CP3.11 Windows x64 wheelhouse includes 26 exact PyPI releases, 23 reused verified wheels plus three CP3.11-specific variants, offline no-index require-hashes dependency dry-run passed; no actual Windows inference executed. Prior verified CP3.12 Windows/Linux dependencies are reusable. Optional pack and dependency archives not tracked in the repository.

For the conditional MCP tool, point a *new* registration at the selected optional interpreter and the v0.5.0 base server, use `--semantic-pack /absolute/local/v050-semantic-pack --semantic-strategy fused` or `supplement`. The latter preserves deterministic ordering with separate model candidates. Never hot-swap another agent’s active work or edit old configurations. The source of all lexical and editorial evidence stays distinct; optional E5 is only ranking.

### v0.5.0 evidence

Fresh independent natural questions: 24 in scope, four unrelated. Optional fusion found an acceptable intended card in the first three for 17/24 versus 11/24 built-in; top-one 11/24 vs 8/24; top-five 18/24 vs 15/24. Both rejected 3/4 unrelated questions. 28 standalone CLI launches took 36.619s with the local pack versus 2.810s base, including startup; no universal speed or accuracy claim. The separate repeated BulMMLU question-and-options diagnostic favours deterministic retrieval on direct-rule cases (25/25 top-five against 23/25 E5) and shows poor partial-rule hits. Use deterministic lookup or supplement strategy when useful; do not assume semantic fusion is always better. Neither provides a proofreading or answer solver.

## v0.6.0 vector-only update (historical)

The publisher-pinned MIT AVX2 weights and tokenizer remain unchanged. Version 0.6.0 encodes 398 documents (367 original cards +31 topic pointers) into 796 views. The vectors are 1,222,784 bytes, SHA-256 `234114008179893d98d7cd43dbdbe82b583ac73f146b01eb2965aed2a7f924a9`. The separate `Slovopis-v0.6.0-E5-vector-update.zip` is 1,129,388 bytes, SHA-256 `4beb45d9a88dd5477982e82b8069422f2573560bc0e5f8e1b78cea8ab0dbf408`. Vectors are bound to this exact corpus; old or absent pack falls back explicitly. The previously verified v0.4/v0.5 immutable model and platform-specific offline wheelhouses can be reused. From the **v0.6.0** base, create a NEW pack (never modify the existing one):

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v050-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.6.0-E5-vector-update.zip" --to-pack "/absolute/local/v060-semantic-pack" --sha256 4beb45d9a88dd5477982e82b8069422f2573560bc0e5f8e1b78cea8ab0dbf408
```

Alternatively copy the reviewed immutable model files to a new local directory and run `tools/build_semantic_pack.py --pack /absolute/local/v060-semantic-pack` with the already installed model-enabled Python. The base repository includes no model weights, vector ZIP, credentials or runtime wheelhouses. Verified actual offline updater from v0.5.0, unchanged nine files in the prior pack, CPU inference and nine semantic/fallback/MCP tests. Startup ~1.871s, vector encoding 10.902s in the cloud. Windows model execution not verified. Use an explicit new MCP registration; never hot-swap another client or current writing workflow.

Independent v0.6 syntax retrieval: 21 positives +4 unrelated; deterministic top1/3/5 10/12/14, fused 13/15/16; both rejected 4/4 unrelated. Repeated v0.5 sample: fused unchanged at 11/17/18; deterministic 8/11/14 (one prior top-five match lost); both 3/4 unrelated rejected. Source authority stays attached; this is candidate retrieval, not correctness.

## v0.7.0 vector-only update (historical)

The immutable MIT E5 AVX2 model and tokenizer are unchanged. Version 0.7.0 encodes 425 documents (394 original cards +31 topic pointers) into 850 views. The vectors are 1,305,728 bytes, SHA-256 `98da533da442e92b676a42b1d8a524a06051ba3868804e1fc9e5485fefe1ece3`. The separate `Slovopis-v0.7.0-E5-vector-update.zip` is 1,205,483 bytes, SHA-256 `8774c89b9ceab78e1723d472043a501a211408a9d704b0cf78792808e89f8a17`. Create a **new** pack using the unchanged verified model files of v0.6 or another compatible verified old pack:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v060-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.7.0-E5-vector-update.zip" --to-pack "/absolute/local/v070-semantic-pack" --sha256 8774c89b9ceab78e1723d472043a501a211408a9d704b0cf78792808e89f8a17
```

Actual upgrade was verified in a new directory, all nine previous pack files unchanged; CPU startup 2.316s, vector encoding 11.892s on the tested cloud machine. No runtime download or hot swap. Reuse an existing model-enabled interpreter/wheelhouse, verify before adoption; Windows model hardware execution remains untested. Fresh independently frozen v0.7 sample (23 in-scope, 4 unrelated) deterministic top-one/three/five 14/19/20, E5 fusion 17/20/21; both rejected 3/4 unrelated. This is candidate retrieval, not editorial correctness.

Repeated v0.6 prompts: deterministic 10/11/14 and fused 13/15/16; both 4/4 unrelated. Repeated v0.5 prompts: deterministic 8/12/13 and fused 11/16/17; both 3/4 unrelated. Some prior ranks declined; no tuning on those test sets. See the current validation report for exact comparisons.

## v0.8.0 vector-only update (historical)

The immutable MIT E5 AVX2 model/tokenizer are unchanged. Version 0.8.0 encodes 453 documents (422 original cards +31 topic pointers) into 906 views. The vectors are 1,391,744 bytes, SHA-256 `a7cf6a036d3dae0c6989cfb8159ebce8b92794714ce3071438f52c6b0eddbcd4`. Separate `Slovopis-v0.8.0-E5-vector-update.zip` 1,284,878 bytes, SHA-256 `f721bd94f6abd0f5e40fd0293662cb4c7d5e26d760b100e95d874390189ad31a`. Reuse explicitly verified old immutable files in a **NEW** local pack directory:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v070-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.8.0-E5-vector-update.zip" --to-pack "/absolute/local/v080-semantic-pack" --sha256 f721bd94f6abd0f5e40fd0293662cb4c7d5e26d760b100e95d874390189ad31a
```

Actual upgrade verified, all nine previous pack files unchanged; CPU model startup 2.175s and vector build 10.681s on the tested Linux cloud computer. No runtime download or hot swap; Windows model hardware execution remains unverified. Fresh independent 28-positive/6-unrelated/2-ambiguous sample: deterministic top1/3/5 12/19/20, E5 13/21/25; unrelated rejection 6/6 and 5/6, one ambiguity abstention each. Repeated v0.7 and v0.5 unchanged; repeated v0.6 deterministic loses one top1/top5 while E5 unchanged. All 152 fused queries used active local model or explicit abstention, zero fallback; ten sampled cold CLI parity checks match the warm evaluation. Production ranking/fusion remains unchanged after unsuccessful development-only variants. Candidate retrieval, not correctness.

## v0.9.0 vector-only update (historical)

The immutable MIT E5 AVX2 model/tokenizer are unchanged. Version 0.9.0 encodes 487 documents (456 original cards +31 topic pointers) into 974 views. Vectors: 1,496,192 bytes, SHA-256 `84242dd1fe45e724c339e8737fdee0cd6c81cc3026ef9d884389a0a1945d8758`. Separate `Slovopis-v0.9.0-E5-vector-update.zip`: 1,381,335 bytes, SHA-256 `f2f62f04f15a0f0d5d8bb6181160dcdeba22cf46896f783bcc083bac9a823bdd`. Reuse explicitly verified old immutable files in a **NEW** local pack directory:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v080-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.9.0-E5-vector-update.zip" --to-pack "/absolute/local/v090-semantic-pack" --sha256 f2f62f04f15a0f0d5d8bb6181160dcdeba22cf46896f783bcc083bac9a823bdd
```

Actual offline upgrade verified, all nine previous pack files unchanged; CPU startup 2.345s and vector build 14.179s on tested Linux cloud machine. Windows model hardware execution remains unverified. Fresh independent 34-positive/6-unrelated/3-ambiguous sample: deterministic top1/3/5 24/29/30, E5 29/32/32; both rejected 5/6 unrelated; ambiguity abstentions 1/3 and 0/3 respectively. All 195 natural-intent fused queries used active local model or explicit abstention, zero fallback; twelve sampled cold CLI parity checks match the warm evaluation. The separate repeated 118-row BulMMLU source diagnostic yielded weaker fused top-five direct results than deterministic, with no fallback. More content does not make semantic fusion universally superior. No model download or hot swap. Candidate retrieval, not correctness.

## v0.10.0 vector-only update (historical)

The immutable pinned MIT E5 AVX2 model/tokenizer are unchanged. Version 0.10.0 encodes 525 documents (494 original cards +31 topic pointers) into 1050 views. Vectors: 1,612,928 bytes, SHA-256 `e931b3ce8b7b86cf63835da6d43819830cd03ed96141779614676d872caacc7e`. Separate `Slovopis-v0.10.0-E5-vector-update.zip`: 1,489,053 bytes, SHA-256 `ab90b87375458608bbd7c1c09770c546263cf55ae473016564d90b1ece6368db`. Reuse explicitly verified old immutable files in a **NEW** local pack directory:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v090-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.10.0-E5-vector-update.zip" --to-pack "/absolute/local/v100-semantic-pack" --sha256 ab90b87375458608bbd7c1c09770c546263cf55ae473016564d90b1ece6368db
```

Actual offline side-by-side upgrade verified, all nine previous pack files unchanged; CPU model startup 2.607s and vector build 16.93s on tested Linux cloud machine. Windows model hardware execution remains unverified. Fresh independent sample (38 positive/8 unrelated/6 ambiguous): deterministic top1/3/5 18/25/29, E5 24/31/34. Raw unrelated rejections 8/8 and 7/8; ambiguity abstentions 1/6 both. New result-level advisory assessment always requires context verification and does not authorize or certify editing. It recommends clarification/abstention for all 6 ambiguous fused controls, and all 8 unrelated fused controls including one false candidate. No scoring/fusion change, no tuning, no calibrated ambiguity or correctness claim. All 247 fused queries across fresh/repeated/development sets used the local model or explicit abstention, with zero fallback; fourteen cold CLI parity samples matched. Retain prior pack and independently verify the new local registration before use.

## v0.11.0 vector-only update (historical; also compatible with v0.12)

Reuse the same pinned MIT E5 AVX2 model and tokenizer, without redownloading weights. Version 0.11.0 encodes 561 documents (530 original notes +31 topic pointers) into 1122 views. Vector file: 1,723,520 bytes, SHA-256 `95a5bf9340678a4004a5d9edc574020a1cb2fa74b32b3f86d04ef2f8be4ca697`. Separate `Slovopis-v0.11.0-E5-vector-update.zip`: 1,591,183 bytes, SHA-256 `bd9f51f79ad2ae7346b8f4dfaeab6a60b0d70841a949a9b6bebe61b1a7ca323a`. Apply to a **NEW** local pack directory only:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v100-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.11.0-E5-vector-update.zip" --to-pack "/absolute/local/v110-semantic-pack" --sha256 bd9f51f79ad2ae7346b8f4dfaeab6a60b0d70841a949a9b6bebe61b1a7ca323a
```

Actual offline side-by-side upgrade passed, all nine v0.10 pack files byte-identical afterwards; local Linux CPU startup 2.152s and selected vector build 13.883s. Windows hardware execution still not verified. New frozen 36-positive/8-unrelated/6-ambiguous sample, unscoped deterministic 17/20/25 top1/3/5 and E5 18/25/26; with the fixture author’s already-supplied correct topic scope, deterministic 21/25/28 and E5 23/27/30. Both rejected eight unrelated controls in both runs; raw ambiguity abstention 0/6 unscoped and 1/6 scoped. Every result still requires context verification. All 347 fused queries across eight unrestricted sets and the separate explicitly scoped fresh set were active or explicitly abstained, no fallback; 18 cold CLI parity samples across both engines matched. The scope argument is optional and implemented in both strategies. No automatic theme prediction or proofreading. Comparative scores do not guarantee a benefit on every query. Keep old pack and test the new version before changing any agent registration.

## v0.12.0 — same model pack, no update required

The exact 530-card/31-pointer/alias corpus is unchanged. The v0.11 pack, manifest, tokenizer, weights and `passages.npy` digest `95a5bf9340678a4004a5d9edc574020a1cb2fa74b32b3f86d04ef2f8be4ca697` are already compatible. No new vector ZIP, weights or dependencies. Keep a versioned verified local tool registration; existing pack can be read independently by both versions.

Default fused and supplement behavior are the same as v0.11. On the newly frozen 60-positive sample classic E5 scored 33/48/48 top1/3/5. Experimental field+reciprocal fusion improved to 40/50/51 but missed the preregistered +3 top-three gate; it remains research code only. Explicit `ranking=fielded` is the accepted standalone deterministic alternative, bypassing model execution even on a model-configured server (metadata semantic.status not_needed). It achieved 37/46/50, compared with classic deterministic 29/39/41, with different strengths. No model correctness or automatic edit claim. See [retrieval validation](RETRIEVAL-v120-NOTES.md).

## v0.13.0 vector-only update (historical)

Reuse the same pinned MIT E5 AVX2 model and tokenizer, without re-downloading model weights. Version 0.13.0 encodes 605 documents (574 original notes +31 topic pointers) into 1210 views. Vector file: 1,858,688 bytes, SHA-256 `ceacf7ba05cadc3714ab26971a6abd50b99b1236e5fa9c7489295aa9097f775b`. Separate `Slovopis-v0.13.0-E5-vector-update.zip`: 1,715,995 bytes, SHA-256 `7985f7e74f6191cd2afd54c1bd237a56d8d70af958e4a07c7efb028dd37dc367`. Apply to a **NEW** local pack directory only:

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v110-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.13.0-E5-vector-update.zip" --to-pack "/absolute/local/v130-semantic-pack" --sha256 7985f7e74f6191cd2afd54c1bd237a56d8d70af958e4a07c7efb028dd37dc367
```
Actual local offline side-by-side upgrade passed, all nine before-pack files unchanged; tested Linux CPU startup 2.207s, vector build 18.511s. Existing model rank-fusion algorithm unchanged; the new corpus changes candidate ordering, so compare fresh and repeated results documented in validation. Fielded alternate uses no model. Windows hardware execution still not verified. Do not hot-swap another client or modify its prior pack; verify the new local registration independently.


On the independently frozen 44 new positive questions, the updated E5 pack found 33/40/43 targets in top 1/3/5 (classic 31/38/39, fielded 39/40/40); all eight unrelated controls were rejected, none of six ambiguous controls raw-abstained, four of those six received clarification/abstention advice. Across all 403 fresh and repeated unscoped queries, the optional engine ran or explicitly abstained (340 active, 63 abstained; no fallback). On the repeated v0.12 sample, E5 top-three and top-five each declined by one; aggregate top-five change across eight older fixtures was zero. All frozen regression guards passed. No fusion or ranking formula change. See [v0.13 validation](VALIDATION-v130.json) and [full frozen report](../tests/V130-RETRIEVAL-RESULT.json).


## v0.14.0 vector-only update (historical)

Reuse the same pinned MIT E5 AVX2 model/tokenizer without new weights. Version 0.14.0 encodes 607 documents (576 notes +31 pointers) into 1214 views. Vector file: 1,864,832 bytes SHA-256 `d63db2f6de2e090da9333313b69b61e684091dfbac6cd98142e30ee2e8250d67`. Separate `Slovopis-v0.14.0-E5-vector-update.zip`: 1,721,551 bytes SHA-256 `4e007197063b7039dafb4209fc1a09e1b85d27d6749114c280d9e732217161cb`. Crosswalk reference metadata is intentionally not indexed in vectors and does not modify natural ranking.

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v130-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.14.0-E5-vector-update.zip" --to-pack "/absolute/local/v140-semantic-pack" --sha256 4e007197063b7039dafb4209fc1a09e1b85d27d6749114c280d9e732217161cb
```
Actual offline side-by-side upgrade passed, all nine before-pack files unchanged; tested Linux CPU startup 1.66s, rebuild 18.4s. In the 16-positive fresh independently authored sample, E5 top1/3/5 3/6/9, compared with classic 3/6/9 and fielded 8/10/12. All four new-specific questions top-five in all modes; 12 prior-fact positives equal actual v0.13 counts in every mode. All six unrelated controls rejected; no raw ambiguous abstention. Aggregate historical top-five delta zero across nine old fixtures for all modes. No fusion or rank tuning; do not infer correct edits. Cloud Linux CPU only, not Windows hardware. New pack directory only, retain old model vectors and client registration for rollback. See [current validation](VALIDATION.json) and [frozen report](../tests/V140-RETRIEVAL-RESULT.json).


## v0.15.0 vector-only update (historical)

Reuse the same pinned MIT E5 AVX2 model/tokenizer without new weights. Version 0.15.0 encodes 613 documents (582 notes +31 pointers) into 1226 views. Vector file: 1,883,264 bytes SHA-256 `877df72d2dd18c0e9b4fe3fd13bc4276d19331a2778261e7a0ff658190c81d4b`. Separate `Slovopis-v0.15.0-E5-vector-update.zip`: 1,738,683 bytes SHA-256 `3a95e1527edd8890c0783b8e1ca6aeae562989b6c215628364f0b4cf2dfbb43f`. The authority family is explanatory metadata, not a feature in the score or model.

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v140-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.15.0-E5-vector-update.zip" --to-pack "/absolute/local/v150-semantic-pack" --sha256 3a95e1527edd8890c0783b8e1ca6aeae562989b6c215628364f0b4cf2dfbb43f
```

Verified actual new side-by-side upgrade, exact vectors/manifest and all nine previous pack files unchanged; CPU Linux startup 1.011s and rebuild 17.765s. Tested actual new pack returns `gram-v150-moga-mozhe`, `source_family=ibe_explainer`, semantic status active. Fresh independent 20 positives: classic top-one/three/five 13/15/18, fielded 15/18/19, optional E5 13/16/16; twelve new-fact positives top-five 11/12, 12/12, 11/12 respectively. Earlier-fact fresh subset one top-five loss for E5; repeated historical net E5 top-five +1. Do not equate retrieval with grammatical correctness or universally better performance. No Windows hardware test, no new model weights. Prior pack/release stay intact for rollback. See [current validation](VALIDATION.json).

## v0.16.0 vector-only update (historical)

Reuse the same pinned MIT E5 AVX2 model/tokenizer without new weights. Version 0.16.0 encodes 631 documents (600 notes +31 pointers) into 1262 views. Vector file: 1,938,560 bytes SHA-256 `cffaaf1cb7428fe51c3060dd118d1d29e367deec6e151cce174f03c554dfb0b2`. Separate `Slovopis-v0.16.0-E5-vector-update.zip`: 1,789,635 bytes SHA-256 `6a7a849a33613332660e91cb8630c4aa0a2e17d69fd6dd8c782ffb60e50c5690`.

```sh
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v150-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.16.0-E5-vector-update.zip" --to-pack "/absolute/local/v160-semantic-pack" --sha256 6a7a849a33613332660e91cb8630c4aa0a2e17d69fd6dd8c782ffb60e50c5690
```

Actual side-by-side upgrade verified; all nine prior pack files unchanged and new manifest/vectors byte-identical. Local Linux startup 1.882s and rebuild 19.031s. New 18-fact fresh prompts top1/3/5 13/17/17 for fused, 13/17/17 classic and 16/17/17 fielded; optional model is not universally better. All three raw-rejected 3/4 unrelated and 0/4 ambiguous prompts. No inference provider, no new model download, no automatic install, no hot-swap. Windows hardware execution has not been separately established by this release.

## v0.17.0 vector-only update (historical)

Reuse the same pinned MIT E5 AVX2 model/tokenizer. Version 0.17.0 encodes 645 documents (614 notes +31 pointers) into 1290 views. Vector file: 1,981,568 bytes, SHA-256 `f6426803c7beb7378cc1f4bee8b96251168ab3d04707539c72400fbce42c8abf`. Separate `Slovopis-v0.17.0-E5-vector-update.zip`: 1,829,421 bytes, SHA-256 `295d6ff4f2f46dadd457caa7d61534bde87705697963c732b4cf043d8a7e3597`.

```bash
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v160-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.17.0-E5-vector-update.zip" --to-pack "/absolute/local/v170-semantic-pack" --sha256 295d6ff4f2f46dadd457caa7d61534bde87705697963c732b4cf043d8a7e3597
```

Validation: old nine pack file checksums unchanged after the offline copy, vector and immutable model bytes match the built pack. No download or provider inference by updater. Use the new pack only with this exact corpus; Windows hardware performance is not claimed. Optional E5 is never needed for dependency-free classic/fielded MCP, CLI or browser operation.

## v0.18.0 vector-only update (historical; also exact v0.19 compatibility)
Same immutable MIT model/tokenizer and archived revision, 657 documents (626 notes + 31 pointers), 1314 passage views. Vector file: 2,018,432 bytes, SHA-256 `4838be39bf96b8f00f74aa39d5716a22f27b36e5e8665f20c984cc997c8e6427`. Separate `Slovopis-v0.18.0-E5-vector-update.zip`: 1,863,370 bytes, SHA-256 `805925d49c85ed2f81836f8472480e47f2a6492f2fe92d187e547d464c7e988f`.

```bash
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v170-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.18.0-E5-vector-update.zip" --to-pack "/absolute/local/v180-semantic-pack" --sha256 805925d49c85ed2f81836f8472480e47f2a6492f2fe92d187e547d464c7e988f
```

Real offline upgrade tested: all nine old-pack hashes and all nine new-pack hashes verified. Exact independent new-card top-five is 9/11 fused, 10/11 classic, 11/11 opt-in fielded; do not claim new vectors universally beat deterministic retrieval. The base CLI, browser and MCP require no encoder. Windows hardware execution remains unverified.

## v0.19.0 compatibility (no new download)

The complete three-file canonical E5 corpus and immutable model files are byte-identical to v0.18. The existing verified v0.18 pack (657 documents, 1314 passage views; vector SHA-256 `4838be39bf96b8f00f74aa39d5716a22f27b36e5e8665f20c984cc997c8e6427`) is directly compatible, without vector rebuild or extra transfer. Exact legacy fused parity verified on 551 previous fixture rows and 27 replay queries. The new fact-review tool never invokes the encoder. No alternate fusion promoted. Windows hardware latency unverified.

## v0.20.0 vector-only update (historical; matched unpublished v0.21.0)

Reuse the same pinned MIT E5 AVX2 model/tokenizer. Version 0.20.0 encodes 668 documents (637 notes +31 pointers) into 1336 views. Vector file: 2,052,224 bytes, SHA-256 `491b40028d6d52d8b0a9237fb12c346c304535a9368552e9626c0ffd8a217f22`. Separate `Slovopis-v0.20.0-E5-vector-update.zip`: 1,894,549 bytes SHA-256 `bdee2f06ef13bab3af486c82432e9bdd0a304df02ec8497773fd4b9c4b45adc6`.

```bash
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v190-or-v180-semantic-pack" --vector-update "/absolute/local/Slovopis-v0.20.0-E5-vector-update.zip" --to-pack "/absolute/local/v200-semantic-pack" --sha256 bdee2f06ef13bab3af486c82432e9bdd0a304df02ec8497773fd4b9c4b45adc6
```

Actual offline side-by-side upgrade passed all nine old-pack and nine newly copied-model/vector file checks; no new model download. Frozen ten independent new fact prompts: classic top1/3/5 8/9/9, fielded 9/9/9, optional E5 8/10/10; union top5 10/10. Each raw mode rejected only two of four unrelated, none of four ambiguous. The previous pack remains intact for rollback; use the matching pack with v0.20 or the exact corpus-identical v0.21. Optional model is not a universal improvement, not a checker or default requirement. Windows hardware execution remains unverified.

## v0.21.0 unpublished feature-only snapshot (historical compatibility)

The feature-only release preserves the same exact canonical 637 notes, 31 pointers and aliases: 668 documents and 1,336 passage views. Reuse an independently verified v0.20 pack with the same pinned MIT E5 model/tokenizer and vector SHA-256 `491b40028d6d52d8b0a9237fb12c346c304535a9368552e9626c0ffd8a217f22`. No new encoding, model download or vector update is necessary. A mismatched earlier pack still fails closed, not silently regenerates. The new historical verb-pattern tool and finite review are independent deterministic reference lookups, excluded from passage indexing; neither invokes the optional encoder. No new retrieval accuracy claim is made. Preserve side-by-side deployment and existing validated rollback.


## v0.21.1 corrected canonical: regenerate vectors

Two original cards changed in place; 637 total notes and 31 pointers still yield 668 documents and 1,336 passage views. The corrected canonical SHA-256 is `21dc0b8e02818ecfbb347f20b6202251c27da64bbbcf8e2de236b24eac5ef7f8`. Despite unchanged document count, old v0.20/v0.21.0 vectors are not compatible. Reuse the same independently verified immutable MIT model/tokenizer in a new directory, regenerate a matching version-bound vector index with `tools/build_semantic_pack.py --pack /absolute/local/v211-semantic-pack`, and keep the prior working pack intact. Runtime never silently regenerates or downloads; absent/mismatched pack falls back. No optional model is needed for either the historical verb selector or finite evidence/errata lookups; neither is encoded into passages. No corrected-corpus ranking or new vector metrics are asserted here before independently sealed validation.

**v0.21.1 factual safety vector update:** 668 documents / 1,336 passage views. Exact vector file 2,052,224 bytes, SHA-256 `4b02b03fe4f934f7f64a1b02c907f5c609aade17895fc5012d38d7b9df9d8dd3`. The separate `Slovopis-v0.21.1-E5-vector-update.zip` is 1,894,596 bytes, SHA-256 `4d2ed3bebff1365f580ce3bca379d503871abec565fd07615810db45cc166658`. Actual offline updater verified all nine unchanged prior model-pack files and all nine exact new files against the independently rebuilt current pack. No model download. Keep the prior directory intact.

```bash
python3 tools/upgrade_semantic_pack.py --from-pack "/absolute/local/v200-pack" --vector-update "/absolute/local/Slovopis-v0.21.1-E5-vector-update.zip" --to-pack "/absolute/local/v211-pack" --sha256 4d2ed3bebff1365f580ce3bca379d503871abec565fd07615810db45cc166658
```
The earlier broad contrary-context visibility test failed at 4/8 union; this separate factual-safety correction is not a ranking improvement. [Current safety validation](VALIDATION-v211-SAFETY.json) records exact historical regression and direct context checks.
