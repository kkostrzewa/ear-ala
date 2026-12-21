# Instructions for agents working in this repository

Read `PLAN.md` and `README.md` first. `PLAN.md` holds the design, the sync
manifest fields and the Catala notes; this file holds the rules.

## Priorities

Accuracy to the regulation text matters more than coverage. The work is
guided by a lawyer. A slice that is small and faithful beats a large one that
guesses. When in doubt, encode the text literally and record the doubt.

## Method

1. **Quote verbatim, then code.** Each regulation paragraph is quoted word for
   word from the pinned eCFR snapshot (`source/ecfr/<date>/`, see
   `VERSION.md`), under a `#### § <cite>` heading, as the first paragraph
   after it. The Catala code implementing it goes directly underneath.
   Never paraphrase, tidy or "fix" a quote, including its typos.
2. **Keep the sync manifest current.** Every quoted paragraph has an entry in
   its Part's `sync.toml` (fields in `PLAN.md`, "Sync tracking"). When you
   write or change code under a quote, check it against the quote, then set
   `code_reviewed_against` to the quote's `text_hash` and `code_hash` to the
   code's hash (`python3 tools/sync_check.py hashes FILE`). Do the same for
   the file's `[[code]]` entry when you change code under no quote, and for
   `output_hash` when you regenerate a table. Never update a hash without
   checking the code it covers: the hashes record what was reviewed. Where a
   paragraph's code sits under another quote, list that quote in its
   `depends_on`. Set `reviewed_by` truthfully: an agent writes
   `"Claude, <date>. Not yet reviewed by a person."` and never claims a
   person's review. Only Kevin, or the lawyer through him, marks a paragraph
   as reviewed by a person.
3. **Judgment calls stay inputs, never computed.** These include ECCN
   classification and "specially designed", "direct product" lineage,
   "knowledge", Entity List membership and footnotes, and ITAR vs. EAR
   jurisdiction. Model them as user-supplied facts and list each new one in
   the inputs table in `README.md`. Do not infer them from other inputs.
4. **Log ambiguities for legal review.** Where the text is unclear or looks
   inconsistent, pick a reading (usually the literal one), encode it, and
   record it in two places: `drafting_notes` on the paragraph in `sync.toml`,
   and a numbered entry under "Questions for legal review" in `README.md`.
   Say which reading the code takes. Do not resolve such a question silently,
   and do not treat it as settled until Kevin says it is.
5. **Ask before choices that change the model's meaning.** If a reading
   decides most outcomes (as Note 6 to § 734.9(h) does), ask Kevin before
   building on it, and record in `PLAN.md` that it was decided with him.
6. **Generate tables, never hand-edit them.** Country Groups and similar
   tables come from the pinned eCFR XML through the generators in `tools/`.

## Before every commit

```bash
eval "$(opam env --switch=catala)"   # Catala 1.3.2; install with tools/setup_catala.sh
clerk test
python3 tools/sync_check.py check
python3 -m unittest tools/test_sync_check.py
```

All three must pass. Update the test count and status in `README.md` when they
change.

## Disclaimer: always keep it

This project must always say that it is not legal advice.

* Keep the disclaimer block in `README.md` and the disclaimer in `NOTICE`.
  Both must contain the exact sentence "This project is not legal advice."
* Do not remove, weaken or move the disclaimer below the fold of `README.md`.
  Reword it only if the sentence above stays.
* Do not remove `check_disclaimer` from `tools/sync_check.py`. It fails if
  the sentence is missing.
* Any new user-facing document (a guide, a web page, generated output meant
  for people) carries the same disclaimer.

## Workflow

Kevin works solo. For each piece of work:

1. Create its own branch from the latest `main`. One task per branch.
2. Commit there, with the checks above passing.
3. Open a pull request to `main` that says what changed, which paragraphs
   were added or touched, and any new questions for legal review.
4. Merge it yourself once the checks pass. Do not wait for Kevin's review:
   GitHub does not let a PR's author approve it, so merging is the approval.

Merging does not mean a person reviewed the legal reading. That is tracked
separately, in `reviewed_by`.

## License

Apache-2.0 (`LICENSE`, `NOTICE`). Quoted regulation text and `source/` are
U.S. Government works in the public domain.
