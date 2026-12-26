# 0.12.0 — research-backed alternative search

**Scope:** retrieval engineering on the byte-identical public v0.11 corpus; no new official linguistic data or language facts. All 530 original cards, 31 pointers, 73 formatting/9 dialogue notes and nine licensed lexical supplements are unchanged. The cumulative source citation audit is still 257/339 navigation, 253/321 content-bearing and 237/266 terminal IDs; original checked timestamp unchanged. Citation breadth is not extraction or factual completeness.

## What shipped

An explicit alternative `ranking:"fielded"` for MCP `bg_ask`, CLI `ask --ranking fielded` and the offline browser Ask selector. It weighs terms across original title, English label, deduplicated bilingual cues, body, and example. Field lengths are normalized and term occurrence saturates; each query term contributes its best exact/productively similar alternative (up to five), rather than summing every similar form. Quoted tokens receive a bounded weight adjustment; this is token evidence, not proof of an exact quoted expression or contiguous match. The existing domain abstention and exact-reference route are retained, and the additional path is bounded. The selected algorithm uses no experimental phrase, structural or reciprocal fusion components. No new weights, network, dependency or query-time data downloads. Both modes return candidate references with context verification; fielded inferred ranks are labeled possible matches, never automatic edit judgments.

**Default remains classic.** Explicit opt-in was chosen because an existing behavioral test for “when I omit part of a quotation” finds BeRON source /3401 in the classic top three but the fielded ranker does not. We did not change that assertion or tune the new algorithm to recover that case. Choosing the other mode is a useful second opinion, not universally better retrieval. Explicit `ranking` reports requested, used and reason; classic fallback may occur for exact locators, no supported match, query bounds or invalid/missing local index. No model execution when fielded requested.

## Freeze protocol

[Predeclared research protocol](../research/retrieval-v120/PROTOCOL.md), [ranking code](../research/retrieval-v120/rankers.py), [development evaluation](../research/retrieval-v120/DEV-RESULT.json), [one-time confirmation](../research/retrieval-v120/CONFIRM-RESULT.json). Exact checkpoint 9d35e0dc6a01ffffd2683b38ad9be1fb415e78dd predates opening the separately authored fresh fixture. Two development-only sets chose algorithms. New dev 48 positives: classic deterministic top1/3/5 11/17/27, fielded 20/28/31; old 24-positive dev 9/13/16→13/15/17. Optional model dev classic fusion 15/19/27→20/32/36 new 48; old 24 11/16/18→13/18/20. Development results are not independent. There were no query-specific route edits or new aliases, and no tuning on fresh/historical comparison. The confirmatory harness internally calculated the candidate orders together for efficiency and retained/reported only the pre-selected and baseline orders; non-selected fresh outcomes were not read or used, although the protocol had described running only selected and baseline. This discrepancy did not change selected algorithms or release gates, and no alternate model candidate was evaluated to choose a replacement after confirmation.

## Fresh independent evidence

84 separately authored prompts, 60 positive balanced BG/EN across eight subjects plus 12 unrelated and 12 ambiguous. Subject labels were for analysis only, not passed to unscoped search. All alternatives predeclared.

| Mode | Top 1 / 60 | Top 3 / 60 | Top 5 / 60 | Unrelated rejected / 12 | Ambiguous raw abstention / 12 |
| :-- | --: | --: | --: | --: | --: |
| Classic deterministic (stable) | 29 | 39 | 41 | 10 | 1 |
| **Fielded deterministic (opt-in)** | **37** | **46** | **50** | 10 | 1 |
| Classic optional E5 fusion (stable) | 33 | 48 | 48 | 10 | 1 |
| Experimental field+reciprocal E5 (not deployed) | 40 | 50 | 51 | 10 | 1 |

The deterministic candidate passed the predeclared +3 top-three minimum, no top-five loss, permitted top-one/negative limits and old-fixture guard. Across seven repeated older fixture sets (v0.11 through v0.5), top-five deltas were +1,+1,+1,0,+1,+2,+5; individual questions can regress. The model experiment improved but gained only two top-three matches, below the frozen +3 minimum. **No reciprocal model change shipped.** Fresh hard-case ranks (classic → fielded): gerund aspect 5→1, article in direct address 2→1, institution agreement 17→5, number grouping 20→5; repeated conjunction unseen target remains outside first 25. One earlier article-in-address question instead regresses 7→23, another reason to retain classic. The actual fielded advisory policy suggests clarification/abstention for all 12 ambiguous controls versus 5/12 classic (not an ambiguity detector). Both modes miss relevant distinctions; fielded top-five misses include plural spelling, count exceptions, agreement, pronoun case, repeated conjunctions, complex conjunctions, da clause chains, a dialogue action distinction, negative participles and a usage distinction. Controls show neither engine is an ambiguity detector or complete proofreader.

See [implementation parity](../tests/V120-PRODUCTION-PARITY.json) and [release validation](VALIDATION.json) for exact shipped behavior. These are targeted synthetic question retrieval scores, not representative Bulgarian grammatical accuracy. Independent linguist review and authorized official data access remain separate barriers to completeness.
