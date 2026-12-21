# ear-ala

An executable model of parts of the U.S. Export Administration Regulations
(EAR, 15 CFR Parts 730–774), written in [Catala](https://catala-lang.org/).

Each Catala file quotes the regulation text it implements, paragraph by
paragraph, with the code directly underneath. A sync manifest records which
quoted paragraphs still match the current eCFR text, and which code has been
reviewed against the current quote.

**Status (2026-12-21):** eight of the eleven Foreign-Direct Product (FDP)
rules in § 734.9 are modelled: paragraph (b), the National Security rule; (c),
the 9x515 rule; (d), the "600 series" rule; (f), the Russia/Belarus/Crimea
rule; (h), the advanced computing rule; (i), the "supercomputer" rule; (j), the
Iran rule; and (k), the Semiconductor Manufacturing Equipment (SME) rule.
148 tests pass. Paragraphs (a), (e) and (g) are not modelled yet.
Text pinned to the eCFR as of 2026-12-15 (see `VERSION.md`).

**No person has reviewed the code against the regulation yet.** Every
`reviewed_by` entry in `sync.toml` reads "Claude … Not yet reviewed by a
person." The tests check that the code does what we read the text to say;
they cannot check that the reading is right.

> **Disclaimer.** This project is not legal advice. It is an experimental
> model that no lawyer has reviewed, and its answers may be wrong, incomplete
> or out of date. Do not rely on it to decide whether an item is subject to
> the EAR or needs a license. Check the current regulations and consult the
> Bureau of Industry and Security or qualified export-control counsel. The
> same disclaimer is in `NOTICE`, which redistributions must keep
> (Apache-2.0, section 4(d)).

## Layout

```
common/ear_types.catala_en          shared types: ECCNs, items, technology
ear/part_734/s734_9.catala_en       § 734.9: shared product-scope scope, top level
ear/part_734/s734_9_b.catala_en     § 734.9(b), included by s734_9.catala_en
ear/part_734/s734_9_c.catala_en     § 734.9(c), included by s734_9.catala_en
ear/part_734/s734_9_d.catala_en     § 734.9(d), included by s734_9.catala_en
ear/part_734/s734_9_f.catala_en     § 734.9(f), included by s734_9.catala_en
ear/part_734/s734_9_h.catala_en     § 734.9(h), included by s734_9.catala_en
ear/part_734/s734_9_i.catala_en     § 734.9(i), included by s734_9.catala_en
ear/part_734/s734_9_j.catala_en     § 734.9(j), included by s734_9.catala_en
ear/part_734/s734_9_k.catala_en     § 734.9(k), included by s734_9.catala_en
ear/part_740/supp1_740_country_groups.catala_en   GENERATED Country Groups D, E
                                    (plus Crimea, which is in no group)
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
§ 734.9(b), (c), (d), (f), (h), (i), (j) or (k) make it subject to the EAR, and under which rule? It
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
| Paragraph-level ECCN, e.g. 3B001.c.1 or 3A001.z | (h), (k) | classification |
| What a "technology", "software" or item is "for", e.g. "3E001 (for 3B commodities)" | (h), (k) | a judgment about its use |
| Whether the item is an integrated circuit, "computer", "electronic assembly" or "component" | (h) | a judgment under the § 772.1 definitions |
| For each commodity the item contains: the technology behind the plant outside the United States that made it | (k) | a judgment about lineage |
| The destination | (b), (c), (d) | these rules test the destination itself, with no "knowledge" standard |
| The destinations there is "knowledge" of | (f), (h), (j), (k) | "knowledge" (§ 772.1) is a judgment |
| Knowledge of incorporation into a non-EAR99 "part", "component", "computer" or "equipment" | (h) | as above |
| For "technology": known headquarters of its developer and the developer's ultimate parent, and whether it is for mask or wafer/die "production" | (h) | as above |
| Where a "supercomputer" the item is known to be for, or for whose parts it is known to be used, is located or destined | (i) | "supercomputer" (§ 772.1) and the end use are judgments |
| Whether the item is identified in supplement no. 6 or no. 7 to part 746 | (f) (both), (j) (no. 7) | a lookup by tariff code, not modelled |
| Where a Category 3–9 or supplement no. 7 "part", "component" or "equipment" the item is known to go into, or help develop or produce, is located or destined | (j) | "knowledge" |
| The countries whose government is known to be a party to the transaction | (j) | "knowledge" |
| Where a CCL or supplement no. 6 or 7 "part", "component" or "equipment" the item is known to go into, or help develop or produce, is produced or destined | (f) | "knowledge" |
| Headquarters countries of every party to the transaction, and of their ultimate parents | (h) | a fact about the parties; Note 6 sets no knowledge standard |

The Country Groups (Supp. 1 to Part 740) are not inputs. They are generated
from the pinned eCFR text. The generator also adds, in no group, destinations
that a modelled rule names but the tables do not: so far only the temporarily
occupied Crimea region of Ukraine, for (f).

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

§ 734.9(k), SME rule
8. (k)(1)(i) requires only that the technology be "subject to the EAR"; it
   need not be of U.S. origin. Prong (ii) requires U.S. origin. Encoded
   literally.
9. (k)(1)(ii)(A) says "3D991 (for 3B991 and 3B992)", but "3E991 (for 3B991
   or 3B992)". Both are read as "or".
10. The plant in (k)(1)(ii)(A) must be "located outside the United States".
    The model treats that as implied for a foreign-produced commodity. For the
    contained commodity in (B), the user must list only plants outside the
    United States.
11. A bare "3B001" classification, with no paragraph, matches nothing in the
    (k)(1) list. The user must classify to the paragraph.

§ 734.9(h), advanced computing rule
12. Note 6 to (h)(2)(ii) says the "end-use requirements under paragraph (h)"
    apply when an entity headquartered in Macau or a D:5 country (or whose
    ultimate parent is) is a party. We read it as gating all of (h)(2),
    following its words rather than its placement. **This decides most
    outcomes:** an item headed to China with no Macau or D:5-headquartered
    party is not caught, while one headed anywhere with such a party is. Its
    heading in the eCFR is garbled ("Note to 6 paragraph").
13. Without Note 6, (h)(2)(i) ("destined to any location worldwide") would be
    met by nearly every transaction.
14. Note 5 to (h)(1) (the presumption in Note 1 to ECCN 3A090) is left to the
    classification input until Part 774 is modelled.
15. (h)(1)(i)(A) requires only that the technology be "subject to the EAR";
    (h)(1)(ii)(A) requires U.S. origin. Encoded literally, as in (k).

§ 734.9(i), "supercomputer" rule
16. (i)(1) sets no test on the item itself, so any item, EAR99 included, is
    caught if it comes from the listed technology and is known to be for a
    "supercomputer" in the PRC or Macau. Encoded literally.
17. (i)(1)(ii) omits 4D993, which (i)(1)(i) lists. A plant built with 4D993
    "software" therefore does not count. Encoded literally; it is unclear
    whether that is deliberate.
18. "The PRC" is read as the "China" entry of the Country Group table, which
    has no separate entry for Hong Kong.

§ 734.9(j), Iran rule
19. Prong (i) requires U.S.-origin technology, unlike (h), (i) and (k), whose
    prong (i) requires only that it be "subject to the EAR". Encoded literally.
20. (j)(1)(ii)(A) says "any plant", where (h), (i) and (k) say "any complete
    plant". Read as the same.
21. "Any ECCN in Categories 3 through 9" includes product groups D and E, so
    foreign-produced "software" and "technology" can be caught items.

§ 734.9(f), Russia/Belarus/Crimea rule
22. (f)(1)(ii)(A) says "U.S.-origin" but drops "subject to the EAR", which
    (f)(1)(i)(A) has. Encoded literally, as in the plant prongs of (c), (d)
    and (i): U.S.-origin technology that is not subject to the EAR (e.g.
    published) still counts for a plant, but not for prong (i).
23. "Specified in any ECCN on the CCL" is read as "not EAR99". EAR99 items are
    caught only if identified in supplement no. 6 or 7 to part 746 (user
    inputs; the supplements are not modelled). Foreign-produced "software" and
    "technology" can be caught items.
24. Unlike (j), the input technology or software may be in any Category,
    Category 0 included (e.g. 0E606 or 0E521).
25. The temporarily occupied Crimea region of Ukraine is in no Country Group,
    so the generator adds it to the `Country` enumeration by hand-kept list.
    The rest of Ukraine does not count. Whether a known destination of
    "Ukraine" without more is enough is left to the user's knowledge input.
26. The incorporation limb of (f)(2) says the "part", "component" or
    "equipment" is "produced in or destined to" the named places, where
    (j)(2)(ii) says "located in or destined to". So a part merely located in
    Russia (produced elsewhere, not destined there) does not count under
    (f). Encoded literally. The text also has a typo: `or” development”`.
27. (f) has no end-user test. The military end-user rule for Russia and
    Belarus is (g), not modelled yet; an item can meet both. Exclusions
    (e.g. for food and medicine) and license exceptions are in § 746.8, which
    the model does not reach.

Other apparent inconsistencies in § 734.9, recorded before their paragraphs
are modelled, are listed in `PLAN.md`.

## License

Apache License 2.0; see `LICENSE` and `NOTICE`. The quoted regulation text
and the eCFR snapshots under `source/` are U.S. Government works in the public
domain and are not covered by the license.

`python3 tools/sync_check.py check` fails if the disclaimer sentence "This
project is not legal advice." is missing from `README.md` or `NOTICE`.
