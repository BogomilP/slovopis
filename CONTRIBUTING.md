# Contributing to a local working copy

Start from the release tag on a new branch. For a public contribution, open a pull request describing the observed issue, the exact source and the expected behavior. Offline contributors can exchange a patch or Git bundle instead. Never submit manuscript excerpts or private imported records without permission.

## A new usage note

Read [the authority-first policy](references/AUTHORITY-SOURCES.md) before choosing a rule source. Prefer exact current official codified references and relevant IBE consultation/explanatory context; use independently verified lexical, scholarly and corroborating sources for the scope they actually support. Record disagreements and dates rather than manufacturing a unique answer.
1. Add a stable ID to `references/editorial-cards.json`. Use a question a writer might actually ask, a short conditional explanation, an original Bulgarian example and a verified source **pointer**. Clearly label an official normative consultation versus a descriptive research source; do not promote corpus/valency evidence to a mandatory rule. Distinguish a useful shortcut from a general rule and mention exceptions where necessary. Do not paste protected editorial prose or examples.
2. Add natural English/Bulgarian cues in `references/intent-aliases.json` and update `references/TOPICS.json` only if coverage changed. Do not build test success by simply copying all the test prompts into the aliases.
3. Rebuild the relevant artifacts following [BUILD.md](references/BUILD.md). Read the card in the browser and the PDF. Test at least one paraphrase and one near-miss that should *not* cite it.

## A new source or integration
Record the publisher, version, original URL, license covering the **data**, exact input hash, preserved fields and known omissions. Keep all source-specific license notices on results. If permission is unclear, record a pointer instead of adding the corpus.

Keep interfaces small and offline. Provide a JSON example, error case, Unicode test and a migration note for breaking changes. Do not add a remote provider or global install as a side effect of lookup.

## Before committing
Run the integrity and test instructions in the README; regenerate checksums when intentionally changing a tracked file. Check the staged file list. Do not commit credentials, private text, client settings, raw downloads or test browser binaries. Add a dated changelog entry and a new annotated tag for each released version; never move an existing release tag.
