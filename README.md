# ear-ala

An executable model of parts of the U.S. Export Administration Regulations
(EAR, 15 CFR Parts 730–774), written in [Catala](https://catala-lang.org/).

Each Catala file quotes the regulation text it implements, paragraph by
paragraph, with the code directly underneath. A sync manifest records which
quoted paragraphs still match the current eCFR text, and which code has been
reviewed against the current quote.

**Status (2026-12-20):** three of the eleven Foreign-Direct Product (FDP) rules
in § 734.9 are modelled: paragraph (b), the National Security rule; (c), the
9x515 rule; and (d), the "600 series" rule. 39 tests pass. Paragraphs (a) and
(e) through (k) are not modelled yet; (k) and (h) are next.
Text pinned to the eCFR as of 2026-12-15 (see `VERSION.md`).

**No person has reviewed the code against the regulation yet.** Every
`reviewed_by` entry in `sync.toml` reads "Claude … Not yet reviewed by a
person." The tests check that the code does what we read the text to say;
they cannot check that the reading is right. This is an experiment and not
legal advice.

## Layout

```
common/ear_types.catala_en          shared types: ECCNs, items, technology
ear/part_734/s734_9.catala_en       § 734.9: shared product-scope scope, top level
ear/part_734/s734_9_b.catala_en     § 734.9(b), included by s734_9.catala_en
ear/part_734/s734_9_c.catala_en     § 734.9(c), included by s734_9.catala_en
ear/part_734/s734_9_d.catala_en     § 734.9(d), included by s734_9.catala_en
ear/part_740/supp1_740_country_groups.catala_en   GENERATED Country Groups D, E
ear/part_772/s772_1.catala_en       § 772.1 definitions (only those used so far)
ear/part_*/sync.toml                sync manifest for each Part
source/ecfr/<date>/                 pinned eCFR XML the quotes come from
tests/                              Catala test scopes (assertions) and shared helpers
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

It answers one question: given facts about a foreign-produced item, do
§ 734.9(b), (c) or (d) make it subject to the EAR, and under which rule? It
stops there. Whether a license is needed is a later step (see `PLAN.md`).

These facts are **inputs**. The model does not decide them, and the answer is
only as good as they are:

| Input | Used by | Why it is an input |
|---|---|---|
| The item's ECCN | all | classification needs engineering judgment |
| Whether the item is located outside the United States | all | a fact |
| What "technology" or "software" the item, or the plant that made it, is a "direct product" of | all | a judgment about lineage |
| Whether that technology or software is of U.S. origin | all | a fact |
| Whether it "requires a written assurance" (Supp. 2 to Part 748 (o)(3)(i); § 740.6) | (b) | depends on how it was exported, not only on its ECCN |
| Whether the item's ECCN carries national security controls | (b) | stands in for the Commerce Control List (Part 774), not modelled yet |
| The destination | all | in (b), (c) and (d) the text tests the destination itself, with no "knowledge" standard |

The Country Groups (Supp. 1 to Part 740) are not inputs. They are generated
from the pinned eCFR text.

## Questions for legal review

Each point below is a reading the code takes where the text is unclear, or a
place where the text looks inconsistent. Each one is also recorded in
`drafting_notes` in `ear/part_734/sync.toml`, next to the paragraph it
concerns.

§ 734.9(b), National Security rule
1. (b)(1)(i)(A) puts no ECCN limit on the "technology" or "software". Any
   U.S.-origin technology that "requires a written assurance" qualifies. That
   is broader than (c) and (d).
2. (b)(1)(ii)(A) drops the cross-reference to Supp. 2 to Part 748 (o)(3)(i)
   that (b)(1)(i)(A) has. Read as the same test.
3. "Subject to national security controls as designated in the applicable
   ECCN": is an NS reason for control anywhere in the ECCN enough, or must it
   cover the item's own paragraph? Left to the user's input.

§ 734.9(c), 9x515 rule
4. (c)(1)(i)(B), read literally, includes the ".y" paragraphs of 9x515
   entries. We have not confirmed that BIS intends this.
5. (c)(1)(ii)(A) names only 9E515 "technology", where (c)(1)(i)(A) also names
   9D515 "software". Encoded literally.

§ 734.9(d), "600 series" rule
6. (d)(1)(ii)(B) leaves out ECCN 0A919, which (d)(1)(i)(B) includes. So an
   0A919 item made by a plant built with 600-series technology is not caught.
   Encoded literally; it is unclear whether that is deliberate.
7. (d)(2) leaves out Country Group D:2. Today every D:2 country is also in a
   listed group, so this changes nothing yet.

Decided for the next slice, (h), and open to review
8. Note 6 to (h)(2)(ii) says the "end-use requirements under paragraph (h)"
   apply when an entity headquartered in Macau or a D:5 country (or whose
   ultimate parent is) is a party. We will read it as gating all of (h)(2),
   following its words rather than its placement. Its heading in the eCFR is
   garbled ("Note to 6 paragraph").
9. Note 5 to (h)(1) (the presumption in Note 1 to ECCN 3A090) is left to the
   classification input until Part 774 is modelled.

Other apparent inconsistencies in § 734.9, recorded before their paragraphs
are modelled, are listed in `PLAN.md`.
