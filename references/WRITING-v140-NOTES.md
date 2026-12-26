# 0.14.0 — verified source navigation rather than duplicate cards

## Two selected new facts

In the previous 574-card corpus many relevant practical rules already existed under different exact source pointers. A narrow review of all 23 previously uncited terminal rule-page IDs confirmed that most were not new rule gaps. Only two new original cards were warranted. All earlier card records and aliases, 31 pointers, 73 formatting/9 dialogue notes and nine licensed supplemental sources are exact preserved.

- **Initial capitalization:** an independently displayed title or subtitle starts with a capital even when not a complete sentence; ordinary independent tabular text also starts with a capital. Distinguish the choice of final punctuation and preserve literal codes/data. [1122](https://beron.mon.bg/rechnik/1122), [1133](https://beron.mon.bg/rechnik/1133).
- **Separate negative `ни`:** distinguish the separate particle before verbs, adjectives, past active participles and gerunds from the lexicalized negative pronoun/adverb. [1729](https://beron.mon.bg/rechnik/1729).

The new guidance is authored in our own words with original examples. It is not the official source wording or a claim to every subrule. See [editorial review](V140-EDITORIAL-REVIEW.json).

## Exact-source bridge

An independent public-navigation metadata consistency check confirmed 339 navigation IDs, 321 content-bearing and 266 terminal. All 23 prior residual terminal IDs were individually checked against the exact public primary source and actual prior cards. No whole official outline or rule body was retained, stored or redistributed. The two new cards cite three terminal references, so standard card/pointer citation audit now has **266/339** navigation, **262/321** content-bearing, **246/266** terminal. The other **20** are exact-source bridges to existing relevant evidence, not structured card/pointer citations; deliberately excluded from those counts. The earlier complete v0.9 metadata baseline and all cumulative reports remain preserved.

All 266 observed terminal destinations now have a structured card/pointer citation or a separately reviewed bridge. This is only source navigation; not a claim that every rule, example, exception or word is present. 73 navigation IDs and 59 content IDs are still uncited structurally; many are higher-level groupings. Do not equate any source-link ratio with factual completeness.

| Status | Count of 23 reviewed residual references | Meaning |
|---|---:|---|
| `related` | 18 | Prior original local notes directly relevant to verified factual premises, not an assertion of complete equivalence. |
| `partial` | 2 | Narrower relevant evidence; sign classification (/93) is broad, and default count-form wording (/479) benefits from explicit limited scope note. |
| `new_note` | 3 | One of the two new independently authored clarifications plus related prior evidence. |

Use [the standalone human reader](../SOURCE-CROSSWALK.html), exact source locator in local Rules or Coverage, or [the structured evidence file](BERON-SOURCE-CROSSWALK.json). For agents use the *existing* tools:

```json
{"tool":"bg_section","arguments":{"query":"2647"}}
{"tool":"bg_coverage","arguments":{"query":"https://beron.mon.bg/rechnik/2647"}}
```

The CLI accepts `section 2647` and `coverage https://beron.mon.bg/rechnik/2647`. The exact result is the original local card record(s) and additive `source_crosswalk` metadata: checked exact source URL, status, local IDs and limited independently authored clarification. Requesting the known exact source returns the intended related evidence; it does not fetch the official page or tell an agent to edit a manuscript. The normal source `3080` and `3520` keep their 73 and 9 formatting notes. Natural-language `bg_ask` retains classic/default, fielded opt-in and optional E5 formulas; crosswalk metadata is not indexed in those engines.

## Independent frozen diagnostics

Sixteen new positive questions, six unrelated and four underspecified, balanced Bulgarian/English, independently source-checked on each precise factual premise. Four positives target the two genuinely new notes, twelve test existing prior evidence. Both prior and current actual offline implementations were run for those twelve applicable positives and ten negative controls; new-specific positive targets are not unfairly scored on the prior corpus.

| Mode | New sample top 1 / 3 / 5 of 16 | Prior-fact top 1 / 3 / 5 of 12, actual v0.13 → v0.14 | New-fact top 1 / 3 / 5 of 4 |
|---|---:|---:|---:|
| Classic | 3 / 6 / 9 | 2/2/5 → 2/2/5 | 1/4/4 |
| Fielded | 8 / 10 / 12 | 5/7/8 → 5/7/8 | 3/3/4 |
| Optional E5 | 3 / 6 / 9 | 2/3/5 → 2/3/5 | 1/3/4 |

All six unrelated controls reject in every mode; raw ambiguous abstention 0/4 in every mode, advisory clarify/abstain 2/4 classic and 4/4 in fielded/fused. All four new-specific queries within the first five candidates in every mode. Natural-language misses remain: gerund-subject and repeated-adverb compound queries not found by any mode; classic and E5 also miss selected count, currency, two-noun compound, adverb+adjective and multiword conjunction prompts, fielded misses some dialogue/stage questions. Exact-source navigation is separate and not counted as successful natural search. The twelve prior-fact positives have precisely equal threshold counts before/after. Repeated historical v0.13 ranks have unchanged top-one/three/five counts in all modes; across all nine prior sets summed top-five changes are zero (classic loses one each in frozen v0.12/v0.10, gains two in v0.5). All preregistered guards passed without tuning. This is bounded candidate retrieval, not proofreading accuracy or population-wide performance. See [protocol](../tests/V140-EVAL-PROTOCOL.md) and [full frozen report](../tests/V140-RETRIEVAL-RESULT.json).

## Remaining material gates

Full official authorized data access (lexicon, complete inflection assignments, exception notes, source bodies and current consultations), independent linguist review and actual clean/corrupt proofreading adjudication remain decisive. The nine licensed source supplements are unchanged; no new license grant. The prior candidate source inventory remains relevant without new data acquisition. No new duplicate notes to mechanically inflate citation metrics. Preserve independently frozen evaluation, explicit source/context checks, alternate and default ranks, and original records; no paid services or automatic corrections. [Quality roadmap](QUALITY-ROADMAP.md).
