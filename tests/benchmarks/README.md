# BulMMLU Bulgarian Spelling and Grammar: independent rule-evidence benchmark

Source: DCL-IBL (Department of Computational Linguistics, Institute for Bulgarian Language, Bulgarian Academy of Sciences), **BulMMLU Dataset**, IfGPT project. Repository README declares CC BY 4.0. Pinned commit `6400a54722da54c45c09fafdcf81a5761fdd4e63`. Source: https://github.com/DCL-IBL/BulMMLU-Dataset/tree/6400a54722da54c45c09fafdcf81a5761fdd4e63 . License: https://creativecommons.org/licenses/by/4.0/ . Related research: Svetla Koeva (2026), *Towards a new Grammar Checker for Bulgarian*, CLIB 2026 proceedings, pp. 188 onward, https://dcl.bas.bg/clib/wp-content/uploads/2026/09/CLIB2026_PROCEEDINGS_v1.0.pdf#page=198 .

The repository license is explicit, but the reviewed publication excerpt and README do not establish provenance/rights of every underlying example sentence. **We do not redistribute question text, choices, or answer keys**, even though the dataset is publicly licensed. Only this independent row-index mapping, aggregate metadata, local test harness and results (without source text or keys) are redistributed. The source must be fetched separately from the rights holder using the pinned URL. Test-only use; exclude raw files from retrieval indexes, training, public package and logs. A public benchmark is not a genuinely unseen private test of a foundation model; training contamination cannot be ruled out.

## Reproduction

Fetch the exact public test CSV to your Git-ignored staging folder, without changing its bytes:

https://raw.githubusercontent.com/DCL-IBL/BulMMLU-Dataset/6400a54722da54c45c09fafdcf81a5761fdd4e63/BulMMLU/Test/Spelling%20and%20Grammar.csv

Exact bytes 50,452; SHA-256 `b8ea43e70314386917ef302a25cf672f93759de9f2af43c51862ad1cee8ee2f9`; Git blob `3b3e645d95453735ba30c54ade53c863f759a6fc`. The pinned README (Git blob `fb7b35de25874825762d2f84cd656da02bae0017`) is available at the same commit. CSV delimiter semicolon, headerless six fields: original question, four ordered choices, answer letter. 118 distinct rows; answer-key distribution A=31, B=29, C=26, D=32. No test-answer keys are returned by the harness or sent to ranking models; only original question plus the four choice strings in original order are used, with neutral option labels. No hidden examples reconstructed.

`python -B tests/benchmarks/evaluate_bulmmlu.py --csv PATH --root PATH_TO_SLOVOPIS_0_4_0 --out RESULT.json` scores deterministic rule retrieval. With an already installed, verified local semantic runtime, run under that Python interpreter and add `--pack ABSOLUTE_PACK_PATH` to compare fused and deterministic retrieval. The baseline uses exactly the frozen 298-card v0.4.0 edition; evaluating a new reference edition requires a new separately preregistered mapping, not changing the mapping after seeing outputs. The harness verifies source and card SHA256. Use only a trusted local project and model pack. No API calls, network or installation performed by harness.

The mapping marks directly relevant cards, partial guidance where a specific rule or lexical fact is missing, genuinely unsupported rules, and a single ambiguous case. Acceptable alternative IDs were specified before retrieval. Rule-evidence coverage and retrieval hit@1/@3/@5 are not correctness of spelling/grammar decisions, **not multiple-choice accuracy**, not an evaluation of actual proofreading corrections, and not a comprehensive coverage score. Partial hits do not become direct hits. Unsupported/ambiguous rows have no positive target, so count candidate production on those rows separately, not false negatives. The source contains near-template clusters; per-row results are correlated. No confidence calibration or solver accuracy implied.

### v0.5.0 repeated-source diagnostic

The original v0.4 map and first 0.5 no-upgrade coverage review are preserved. An independently predeclared second 0.5 map incorporates later independently authored general usage cards; the author did not inspect the benchmark questions or answer key. Broad public categories informed coverage priorities, so this is not a new held-out test. See `bulmmlu-v050-coverage-addendum-v2.json` and `bulmmlu-v050-retrieval.json`. Both old-map and new-map metrics are reported from the same answer-key-blind query run. Clean/corrupt correction performance and multiple-choice correctness are not measured.

### v0.9.0 repeated-source diagnostic

A second independent answer-key-blind review of all 118 pinned rows, after the v0.9 corpus was fixed and before retrieval, conservatively upgrades precisely two items: one direct and one partial. Map `bulmmlu-v090-coverage-addendum.json` freezes 26 direct, 58 partial, 33 unsupported, one ambiguous; old maps are preserved unchanged. No tuning on this benchmark.

```sh
python -B tests/benchmarks/evaluate_bulmmlu_v090.py --csv PATH --root PATH_TO_SLOVOPIS_0_9_0 --out RESULT.json
# Optional verified local model-enabled interpreter: also pass --pack ABSOLUTE_PACK_PATH.
```

On the new map deterministic direct hit@1/@3/@5: 4/19/25 of 26; fused 6/14/20 of 26. Partial hit@5: 2/58 both. On the same frozen v0.5 map, deterministic direct hit@5 remains 25/25; fused declined from 23/25 to 20/25. Every direct and partial row produced candidates, and unsupported rows can also produce candidates. The 118 fused runs had active local model status. These are repeated rule-evidence results, not answer correctness, proofreading accuracy or a newly held-out sample. The report contains only row indices, target IDs and ranked IDs, not question or choice text or answer keys. All original source attribution and exclusions above apply.
