# ear-ala

An executable model of parts of the U.S. Export Administration Regulations
(EAR, 15 CFR Parts 730–774), written in [Catala](https://catala-lang.org/).

Each Catala file quotes the regulation text it implements, paragraph by
paragraph, with the code directly underneath. A sync manifest records which
quoted paragraphs still match the current eCFR text, and which code has been
reviewed against the current quote.

**Status:** first slice only, § 734.9(c), the 9x515 Foreign-Direct Product rule.
Text pinned to the eCFR as of 2026-12-15 (see `VERSION.md`).
This is an experiment and not legal advice.

## Layout

```
common/ear_types.catala_en          shared types: ECCNs, items, technology
ear/part_734/s734_9.catala_en       § 734.9: shared product-scope scope, top level
ear/part_734/s734_9_c.catala_en     § 734.9(c), included by s734_9.catala_en
ear/part_740/supp1_740_country_groups.catala_en   GENERATED Country Groups D, E
ear/part_*/sync.toml                sync manifest for each Part
source/ecfr/<date>/                 pinned eCFR XML the quotes come from
tests/                              Catala test scopes (assertions)
tools/gen_country_groups.py         regenerates the Country Group module
tools/sync_check.py                 checks quotes against the snapshot and eCFR
tools/setup_catala.sh               installs Catala 1.3.2
```

## Use

```bash
tools/setup_catala.sh
```

```bash
clerk test
```

```bash
python3 tools/sync_check.py check --online
```

## What the model does and does not decide

It answers: *given* an item's classification, what technology it and its
production plant came from, and its destination, does § 734.9(c) make the
item subject to the EAR?

It does not classify items, decide what an item is a "direct product" of, or
decide whether a license is needed. Those are inputs, or later slices. See
`PLAN.md`.
