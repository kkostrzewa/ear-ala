# Plan

## Scope

The target is the EAR (15 CFR Parts 730–774), not all of Title 15. Only the
parts of the EAR that compute an answer from facts are worth modelling in
Catala. Judgment calls stay as inputs, labelled as such:

| Stays an input | Why |
|---|---|
| ITAR vs. EAR jurisdiction | decided under 22 CFR Part 121 |
| ECCN classification, "specially designed" (§ 772.1) | needs engineering judgment and development records |
| "Direct product" lineage | which technology, software or plant an item came from |
| "Knowledge" facts | the EAR's knowledge standard is a judgment |
| Entity List membership and footnotes | a lookup in data, not a rule |

## Architecture

* **Mirror the CFR.** One directory per Part, one file per section (or per
  paragraph, joined with `> Include:`). A new slice has an obvious place.
* **§ 736.2 is the top level** (decided in issue #14, slice 14). The
  top-level scope, `S736_2.GeneralProhibitions`, returns each general
  prohibition as applies, does not apply or not modelled. A prohibition not
  yet built is not modelled; building it replaces that answer with a
  sub-scope, without changing callers. Part 732 is not quoted.
* **Quote, then code.** Each regulation paragraph is quoted verbatim under a
  `#### § <cite>` heading, as the first paragraph after it. Commentary and
  code follow.
* **Generate large tables.** Country Groups, the Commerce Country Chart and
  similar tables are generated from the pinned eCFR XML, never hand-edited.
* **Keep shared types small.** `common/ear_types.catala_en` holds only what
  more than one provision uses.

## Sync tracking

Three things can drift apart:

1. **The law and our quote.** BIS amended the text. Detected automatically.
2. **Our quote and our code.** One changed without re-checking the other.
   Detected automatically: the quote, the code under it, the code under no
   quote, and each generated table are hashed (see below).
3. **Our reading and BIS guidance** (FAQs, advisory opinions). Tracked by
   hand, with dates.

Each Part has a `sync.toml`, with one `[[source]]` table per quoted section
(the pinned snapshot file and the eCFR's latest amendment at the time). Each
quoted paragraph has:

| Field | Meaning |
|---|---|
| `cite` | the paragraph, e.g. `734.9(c)(2)` |
| `source` | the `[[source]]` id of its section, e.g. `734.4`; defaults to the first |
| `file` | the Catala file that quotes it |
| `text_hash` | hash of the normalized quote |
| `status` | `implemented`, `input` (judgment by design), `stub` or `out_of_scope` |
| `in_force` | whether the paragraph is in force, set by hand, with `in_force_source`. Text can be suspended without being changed |
| `code_reviewed_against` | the `text_hash` the code was last checked against |
| `code_hash` | hash of the code under the quote (its fenced blocks, up to the next heading) as last checked. Empty code has a hash too |
| `reviewed_by` | who did that check, and when |
| `depends_on` | other manifest entries it relies on: a generated table, a `code:<file>` entry, or another paragraph whose code implements this one (as § 738.4(a)(2)(ii)(B) holds the code for (a)(2) to (ii)(A)). Propagates through chains |
| `drafting_notes` | open questions and apparent drafting errors in the text |
| `guidance` | links to BIS guidance, each with the date it was read |

Generated tables have a `[[generated]]` entry with the hash of the source XML
(`source_hash`) and of the generated file itself (`output_hash`), so a
generator change that alters the output is caught too.

Code under no quote (shared types, scopes such as `FdpProductScope`, helpers
such as `content_counts`) has one `[[code]]` entry per file, with `file`,
`code_hash` and `reviewed_by`. Its id for `depends_on` is `code:<file>`. A
hand-written file with such code and no entry fails the check. A paragraph
whose own logic sits under no quote should list that file's `code:` entry in
`depends_on`; most do not yet, so a change there is flagged on the `[[code]]`
entry only, and the reviewer decides which paragraphs it touches.

Code is compared with its whitespace collapsed: reflowing is not a change,
but editing a comment inside a code block is. Commentary outside code blocks
is not hashed.

`tools/sync_check.py check` verifies offline that each quote matches its hash
and appears word for word in the pinned snapshot, that the code was
reviewed against the current quote, and that no code or generated table has
changed since it was last reviewed. `python3 tools/sync_check.py hashes FILE`
prints the hashes to copy into the manifest after a review.
`tools/test_sync_check.py` tests the checker itself. With `--online` it also asks the eCFR
versioner API whether the section has been amended since the snapshot, and
whether each quote still appears in today's text. `depends_on` propagates a
change in, say, a Country Group to every paragraph that uses it.

§ 734.9 alone was amended 16 times between 2022 and 2026, so the check runs
in CI (`.github/workflows/`):

* `checks.yml`, on every push and pull request to `main`: the offline check
  and the Python tests in one job, and `clerk test` and
  `tools/test_facts_that_matter.sh` in another.
  The Catala job installs Catala 1.3.2 with `tools/setup_catala.sh` (about
  3 minutes on GitHub's network) and caches `~/.opam`, keyed on the runner
  image, its OCaml version and the script's hash. CI does not replace
  running all of them locally before each commit (`CLAUDE.md`).
* `ecfr-drift.yml`, weekly (Mondays, 05:43 UTC) and by hand from the Actions
  tab (`workflow_dispatch`): `check --online`. If anything is out of sync it
  opens an issue labelled `ecfr-drift` listing each entry and its state, or
  comments on the open one, so there is never more than one. Close the issue
  once the move to a new snapshot (`VERSION.md`) is merged. If the eCFR API
  fails after retries, the checker exits 3, the run fails and no issue is
  opened: an API failure says nothing about the law. A run that fails this
  way needs a look, and a re-run once eCFR is back.

* `sync-status.yml`, weekly, on each push to `main` and by hand: writes the
  sync status file with `tools/sync_status.py` and publishes it on the
  `status` branch for ear-ala-web (issue #168; fields in `README.md`). Unlike
  `check --online`, it compares generated tables with today's text, and does
  not count an amendment that leaves our quotes alone as drift.

GitHub disables scheduled workflows in a public repository after 60 days
without repository activity, and says so only by email. When work pauses
for that long, re-enable `ecfr-drift` in the Actions tab, or run it by hand.

What `--online` covers: each `[[source]]` is looked up by `section`, or by
`appendix` for a supplement (Supplement No. 1 to Part 738, whose footnotes
are quoted, and Supplement No. 1 to Part 740). Every quote is compared with
the text eCFR serves as of the title's `up_to_date_as_of` date, and each
source and generated table is flagged `amended_since` if eCFR lists a later
version than its `ecfr_amended`. eCFR keeps listing a removed section, marked
as removed, but answers 404 for its text. Such a source, its paragraphs and a
removed generated table are `not_in_ecfr`, not an API failure (issue #170). Its
limits:

* A generated table is not compared with today's XML, only flagged by
  amendment date. After an `amended_since`, regenerate it from new XML and
  look at the diff.
* A quote is compared as a whole paragraph. A change elsewhere in the
  section (a new paragraph, a moved cross-reference) shows only as
  `amended_since`, never as `law_changed`.
* `amended_since` counts any version eCFR lists, including editorial ones.
* Changes in other Parts that a quote refers to, but does not quote, are not
  seen at all.

## Slices

Open work is tracked as GitHub issues: one per bite-sized slice (label
`slice`, plus `part-NNN`), and the maintainer's scope decisions (label
`needs-decision`): procedural provisions (#11), the large lists (#12),
Part 760 (#13) and Part 732 orchestration (#14). Issues labelled `blocked`
wait on one of them. Slices 11 to 14 below map to issues #105, #16 and #55
(slice 11), #52, #60, #67, #68, #27 and #30 (slice 12), #19 (slice 13), and
#20, #22 and #14 (slice 14). Claim an issue before starting (`CLAUDE.md`).

1. **Done: § 734.9(c), the 9x515 FDP rule.** Sets the patterns: quoted text,
   shared types, generated Country Groups, the reusable `FdpProductScope`,
   sync manifest, tests.
2. **Done: § 734.9(d), the 600-series rule.** Reused `FdpProductScope`
   unchanged, with different item lists per prong (0A919 qualifies under
   prong (i) only). Started `ear/part_772/` for the "600 series" definition.
3. **Done: § 734.9(b), the National Security rule.** Reused `FdpProductScope`.
   Added two user-supplied facts to the shared types:
   `TechnologyOrSoftware.requires_written_assurance` (Supp. 2 to Part 748
   (o)(3)(i), § 740.6) and `ForeignProducedItem.ns_controlled` (stands in for
   a Part 774 lookup). Both become sub-scopes when those Parts are modelled.
4. **Done: § 734.9(k), the SME rule.** Added ECCN paragraph matching
   (`T.matches`, by path prefix), user-supplied "for" qualifiers on
   technology (`for_items`), the optional third "contains" prong in
   `FdpProductScope`, and a `Transaction` input for "knowledge" facts
   (`destinations_known`).
5. **Done: § 734.9(h), the advanced computing rule.** Note 6 read as gating
   all of (h)(2) and Note 5 left to classification, both decided with the
   user. Added `kind` and `for_items` to items, and the (h)(2) knowledge and
   party facts to `Transaction`.
6. **Done: § 734.9(i), the supercomputer rule.** No item test in the product
   scope. Added the known "supercomputer" locations to `Transaction`.
7. **Done: § 734.9(j), the Iran rule.** Two alternative second tests. Added
   `in_supp7_part746` to items and two knowledge facts to `Transaction`.
8. **Done: § 734.9(f), the Russia/Belarus/Crimea rule.** Added
   `in_supp6_part746` to items and `known_ccl_or_supp6_7_incorporation_locations`
   to `Transaction`. Crimea is in no Country Group, so the generator now adds
   a hand-kept list of named destinations (`EXTRA_DESTINATIONS`) to the
   `Country` enumeration, in no group; decided with the user.
   **Done (issue #15): § 734.9(a)**, in `s734_9_a.catala_en`. (a)(1)(i)
   ('major component') is part of the plant-lineage input and is listed in
   the plant prongs' `depends_on`; (a)(2) (model certification) is not
   coded. (a)(3) decided with the user on 2026-12-21: a BIS notice is the
   input `Transaction.informed_by_bis_subject_to_ear` and a ground of its
   own, `FdpRule.IsInformed`. README question 71.
9. **Done: § 734.3 and § 734.4, items subject to the EAR and de minimis.**
   § 734.3 is the new top level for jurisdiction; it calls § 734.9 for
   (a)(4) and (a)(5) and § 734.4 for (a)(3). Every judgment stays an input,
   including which § 734.3(b) exclusions apply and whether U.S. content is
   "controlled" (supplement no. 2 to part 734, not modelled). The model only
   does the percentage arithmetic. Part 734's `sync.toml` now has one
   `[[source]]` per section; a paragraph names its section in `source`.
   **Done (issue #17): §§ 734.7, 734.8 and 734.10**, in
   `ear/part_734/s734_7.catala_en`, `s734_8.catala_en` and
   `s734_10.catala_en`, included by `s734_3.catala_en`. Decided with the
   user on 2026-12-21: the `Published`, `FundamentalResearch` and
   `PatentInformation` labels are dropped from `Exclusion`; `ScopeFacts`
   carries structured facts (`published`, `fundamental_research`,
   `patents`, `standards`) and § 734.3(b)(3)(i), (ii) and (iv) are computed
   from them, so § 734.7(b) and (c) and the conditions of § 734.10(b) apply
   automatically. The judgments (made public without restriction, arises
   from fundamental research, free to publish, the kind of prepublication
   review, released for a standards-related activity) stay inputs.
   README questions 74 to 79.
   **Done (issue #18): §§ 734.13 to 734.16**, in
   `ear/part_734/s734_13.catala_en` (module `S734_13`; §§ 734.14 to 734.16
   in `s734_14.catala_en` to `s734_16.catala_en`, included). Decided with
   the user on 2026-12-21: `ActivityDefinitions` computes the activity
   (export, reexport, transfer (in-country) or none), whether it is deemed,
   and the destinations, from structured facts about one event (a movement,
   a release, a spacecraft transfer, a change of end use or end user). It is
   **not connected** to `S736_2.GeneralProhibitions`, which keeps `activity`
   and `destination` as inputs; connecting them is a later change, and
   `S734_13` has its own `Activity` type so that `S736_2` can depend on it
   then. Whether an act is a release, whether the recipient is a foreign
   person and their most recent country, and the spacecraft's kind are
   inputs. The exceptions of §§ 734.17 to 734.20 are returned as pointers
   (`exceptions_to_check`) until issues #106 and #107 model them.
   README questions 85 to 87.
   **Done (issue #106): §§ 734.17 to 734.19.** §§ 734.17 and 734.18 are in
   `s734_17.catala_en` and `s734_18.catala_en`, included in `S734_13`;
   § 734.19 is the module `S734_19`. Decided with the user on 2026-12-21:
   (1) a release of encryption source code to a foreign person in the United
   States stays an `Export`, with `Section734_17` in `exceptions_to_check`,
   although § 734.17(a) read literally does not list it; (2) an activity
   § 734.18 describes is `NoActivity`, with the paragraph in
   `not_an_activity_under`, and § 734.18 also applies to the exports of
   § 734.17; (3) § 734.19 has scopes of its own (`AccessInformation`,
   `SoftwareKey`), because it says which authorization is needed and not that
   there is an export; (4) an embassy or affiliate transfer goes to its
   country, and making software available has no stated destination
   (`destination_not_stated`). `Movement` and `EndUseOrUserChange` carry new
   facts. README questions 88 to 95.
   **Done (issue #107): § 734.20**, in `s734_20.catala_en`, included in
   `S734_13`. Decided with the user on 2026-12-21: (1) a deemed reexport that
   (a), (b) or (c) describes is `NoActivity`; when the user has not given the
   facts (`NotGiven`) it stays a `Reexport` with `Section734_20` in
   `exceptions_to_check`, which ordinary shipments and spacecraft transfers no
   longer return; (2) a release in the United States stays a deemed export;
   (3) "a national exclusively of a country in Country Group A:5" is read as
   having no nationality outside A:5; (4) substantive contacts with D:5
   countries defeat (c)(5)(ii) unless BIS determines otherwise. README
   questions 96 to 100.
10. **Done: §§ 738.3, 738.4 and the Commerce Country Chart.** The chart is
   generated (`tools/gen_country_chart.py`), and the `Country` enumeration
   now has one constructor per chart row, generated with the Country Groups
   from both snapshots. The item's column identifiers are an input (Part 774
   is not modelled). Footnotes 7 and 10 are coded; the rest are returned as
   pointers. `NoChartRequirement` is not "no license required". Not yet
   connected to § 734.4: that needs supplement no. 2 to part 734 (slice 13).
   `sync_check.py` now accepts table footnotes (`TFOOT` cells) as quotes.
   **Done (issue #21): §§ 738.1 and 738.2**, in `ear/part_738/s738_2.catala_en`
   (module `S738_2`; § 738.1 in `s738_1.catala_en`, included). Mostly
   description of how to read the CCL, quoted with no code. `EccnStructure`
   checks an ECCN's shape (category 0 to 9, three-digit entry number), its
   Table 1 row, the two unilateral patterns of (d)(1)(ii) and the 0Y521
   series; `column_reason` maps a chart column to its Reason for Control.
   Nothing calls `EccnStructure` yet: rejecting malformed ECCN inputs in the
   top-level scope would be a separate change. `sync_check.py` now also
   accepts an `<EXTRACT>` block and a table body as one quote each. README
   questions 69 and 70.
11. **§ 734.9(e) and (g).** Entity List footnote rules, with the 50 % ownership
   aggregation as its own scope (issue #55). The September 2025 affiliates rule
   (90 FR 47211) is stayed until January 10, 2027 (90 FR 50857, 91 FR 70789):
   the ownership sentences of § 734.9(e) and (g), § 744.11(a)(1), the
   introductory text of supplement no. 4 to part 744 and all of supplement no. 8.
   **Check the stay again on that date**: if it lapses, the eCFR text may not
   change, and `check --online` would not notice.
   **Done (issue #105): § 734.9(e)**, in `ear/part_734/s734_9_e.catala_en`, one
   scope per footnote (1, 4 and 5). Decided with the user on 2026-12-23: (1) the
   stayed sentences are quoted, marked in `in_force` and not coded, so the inputs
   ask about entities that carry the footnote themselves, and issue #55 is not
   needed first; (2) (e)(3)(ii)(A) is read literally, as incorporation only;
   (3) `S736_2` computes whether the item is subject to the EAR under
   § 734.4(a)(9) or § 734.9(e)(3), for § 742.6(a)(11), instead of asking the user
   (**done**, issue #180). The plant and "contains" prongs of (e)(3) share
   `sme_plant_input_qualifies` with (k). § 744.11(a)(2), the license
   requirements, is issue #52. README questions 144 to 150.
   **Done (issue #16): § 734.9(g)**, in `ear/part_734/s734_9_g.catala_en`, for
   footnote 3. Built like (e)(1): the stayed ownership sentences are quoted and
   not coded, following (1) above, and the designation and "knowledge" are inputs.
   The rule is encoded literally: no test on the item or the destination. The
   license requirements, § 746.8(a)(3), are in slice 12. README questions 154 to 156.
12. **License requirements** each rule points to: §§ 744.11, 746.8, 742.6,
   744.23, 746.7, 742.4.
   **Done (issue #24): § 742.1**, in `ear/part_742/s742_1.catala_en`
   (module `S742_1`). Only pointers: `Part742Coverage` returns Part 754 for
   the Short Supply ECCNs, Part 746 for Cuba and Iran, and §§ 742.8, 742.19
   and Part 746 for Iran and North Korea. Not called by any other scope; no
   Part 742 license requirement is modelled. README questions 72 and 73.
   **Done (issue #27): § 742.4(a)**, in `ear/part_742/s742_4.catala_en`
   (module `S742_4`, `NationalSecurityRequirement`): which of (a)(1) to (a)(5)
   require a license. Decided with the user on 2026-12-22: (1) it follows the
   text, not the Country Chart, with a test comparing them on every row, and
   Liechtenstein is treated as Switzerland; (2) it is not connected to
   `S736_2` (an item may also fall under § 742.6, so no requirement here
   cannot clear GP 1); (3) Hong Kong stays in no Country Group, but where
   treating it as China would add a requirement, `hong_kong_not_determined`
   says so; (4) supplement no. 4 to part 742 is an input until issue #41.
   § 742.4(b) to (d), the licensing policy, is issue #28. README questions
   101 to 108.
   **Done (issue #41): Supplements no. 4 and no. 7 to part 742.** No. 4 is
   generated (`tools/gen_supp4_742.py`, module `Supp4_742_countries`), and
   replaces the input in (4) above: `S742_4` takes the entity's location and
   looks it up. No. 7 is quoted in `supp7_742.catala_en`, included in
   `S742_4`. Decided with the user on 2026-12-22: (1) an entity located in
   Liechtenstein is treated as in Switzerland, in `S742_4` and not in the
   generated list; (2) no. 7 has no code, because its only use is the
   licensing policy in § 742.4(b)(7)(i) (issue #28), which is "not limited
   to" it. README questions 109 and 110.
   **Done (issue #30): § 742.6(a)(1) to (a)(5) and (a)(9)**, in
   `ear/part_742/s742_6.catala_en` (module `S742_6`,
   `RegionalStabilityRequirement`), built like `S742_4` and not connected to
   `S736_2`. Decided with the user on 2026-12-22: (1) (a)(9) is taken from
   issue #31, because (a)(1) leaves its items to it and they would otherwise
   get an empty answer; (2) a 6A003.b.4.b camera to India keeps the (a)(4)(i)
   requirement though (a)(4)(ii) exempts Country Group A:1; (3) a transaction
   that (a)(2), (3) or (9) describes but exempts does not fall back to (a)(1).
   (b) to (d) are issues #32 and #33. README questions 111 to 117.
   **Done (issue #31): § 742.6(a)(6)**, added to `S742_6`, which now takes
   `deemed` and returns `hong_kong_not_determined`. Decided with the user on
   2026-12-22: (1) Hong Kong is handled as in `S742_4`; (2) under Note 1 to
   (a)(6)(iii)(A)(1), either a U.S.-headquartered ultimate consignee or such an
   end user is enough; (3) what "software" or "technology" is for is a list
   (`for_items`), where one matching item is enough for a requirement and an
   exclusion needs all to match; (4) Liechtenstein is treated as Switzerland
   under (a)(6)(ii). README questions 118 to 126.
   **Done (issue #160): § 742.6(a)(7), (8) and (10) to (15)**, which completes
   § 742.6(a). Decided with the user on 2026-12-22: (1) Hong Kong as above,
   also where (a)(7) names China; (2) (a)(8) has no code; (3) NATO in (a)(14) is
   the § 772.1 listing; (4) (a)(10)(ii)(B)(1) is read literally, so 4D906 is not
   excluded; (5) `general_order_6_to_check` is returned for every deemed export
   or reexport that needs a license under (a)(10) or (a)(15). README questions
   127 to 134. `S740_2` now computes the § 742.6(a)(6)(iii)(A) destinations of
   § 740.2(a)(9)(ii) from `S742_6` (decided the same day), which replaces the
   input `destination_in_742_6_a6_iii_a`. README question 135.
   **First part done (issue #68): § 746.8(a)(1) to (a)(3)**, with (a)(12)(i), (ii) and
   (iii)(A), in `ear/part_746/s746_8.catala_en` (module `S746_8`,
   `RussiaBelarusRequirements`), and supplement no. 3 to part 746, generated
   (`tools/gen_supp3_746.py`; taken from issue #70). Decided with the user on
   2026-12-23: (1) (a)(1) is read literally, so it still applies where the coalition
   exclusion lifts (a)(2) and (a)(3), and `a_1_despite_coalition_exclusion` marks an
   answer that rests on this; (2) "from" a listed country is where the shipment leaves
   from, an input that may be left not stated; (3) (a)(12)(ii) lifts all three, only to
   or within Russia or Belarus, and its EAR99 software is not coded; (4) the
   requirements count under GP 3 for an item § 734.9 catches, and under GP 6 to Russia,
   Belarus or the Crimea region of Ukraine, which is otherwise not modelled; (5) where an
   exclusion lifts the requirement, GP 3 is not modelled unless another requirement
   stands. README questions 157 to 163. Left in issue #68: (a)(4) to (a)(8),
   (a)(12)(iii)(B) and (iv). § 746.8(b) to (d) are issue #69.
13. **Supplement no. 2 to part 734** (de minimis calculation), which would
   replace the "controlled" content input with a computation, using the
   Commerce Country Chart (slice 10).
14. **Part 736 (General Prohibitions), the top-level scope, and license
   exceptions (Part 740).** Decided with the user on 2026-12-21 (issue #14):
   * The top-level scope is anchored in § 736.2, not Part 732. It evaluates
     the ten general prohibitions, each through the Part it points to
     (GP 1: § 738.4 and Part 742; GP 2: § 734.4; GP 3: § 734.9; GP 4 to 10:
     Parts 744 and 746 and denial orders).
   * Part 732 is not quoted or coded. § 732.1(a)(1) and (a)(3) call it
     suggested steps and an overview of "certain requirements … though not
     all of them", and it is stale (it still refers to Shipper's Export
     Declarations and the U.S. Customs Service). The trace and the web page
     may follow its order of steps, citing § 732.1(a)(2) in commentary.
   * Each general prohibition's outcome has three values: applies, does not
     apply, or not modelled. "Nothing found" must never read as "no license
     required" while parts of the EAR are not modelled.
   * The top-level scope lives in `ear/part_736/`, next to the § 736.2
     quotes.
   * License Exceptions are modelled as "is exception X available" under
     § 740.2 and the exception's own terms, not as a verdict that no license
     is needed. § 732.1(e) notes they generally do not overcome GP 4 to 10.
   * Found while deciding: § 736.2(a)(1) refers to "§§ 746.5 and 746.10" for
     Russia and Belarus, both [Reserved] in the snapshot; the rules are now
     in § 746.8. Record it in `drafting_notes` and the README questions when
     § 736.2(a) is quoted (issue #20).
   * **Done (issue #20): §§ 736.1, 736.2(a) and (b)(1) to (b)(3), and the
     top-level scope** in `ear/part_736/s736_2.catala_en`. GP 1 reads the
     Country Chart (§ 738.4) for exports and for reexports of U.S.-origin
     items; GP 2 reads § 734.3(a)(3) and the chart for reexports of
     foreign-made items; GP 3 reads § 734.3(a)(4) and (a)(5). Where an answer
     turns on something not modelled (another provision the ECCN refers to,
     an uncoded chart footnote, the license requirements GP 3 points to), the
     prohibition is not modelled. Added the input `activity` (export,
     reexport, transfer (in-country)). README questions 46 to 52.
   * **Done (issue #164): §§ 742.4(a) and 742.6(a) under GP 1.** `S736_2` now
     runs `S742_4` and `S742_6`. Decided with the user on 2026-12-22: (1) their
     requirements count under GP 1 even if they are not on the Country Chart;
     (2) they decide the NS and RS columns, and the chart the others; (3) for
     Cuba, Iran and North Korea GP 1 applies when either requires a license and
     is otherwise not modelled; (4) GP 1 is not modelled for the items that only
     the CCL controls for RS reasons (3A069, 3E069, 3A999, 9A004.y); (5) GP 1
     stays literal on transfers (in-country), and the requirements are returned
     in outputs of their own. New inputs `deemed`, `ns_facts` and `rs_facts`.
     README questions 136 to 141.
   * **Done (issue #171): §§ 742.4(a) and 742.6(a) under GP 3.** Decided with the
     user on 2026-12-22: GP 3 applies when § 734.9 catches the item and either
     section requires a license, and is otherwise not modelled for such an item,
     never "does not apply", until Parts 744, 746 and 764 and the rest of Part 742
     are modelled. An "X" on the chart, § 738.3(a)(1) and a requirement that
     depends on Hong Kong being treated as China are not enough. README questions
     142 and 143; GP 2 is unchanged.
   * **Done (issue #183): the ground of jurisdiction for §§ 742.4(a)(4)(ii) and
     742.6(a)(6)(i)(A)(2).** `S736_2` computes whether the item is subject to the
     EAR under § 734.4(a)(8) or § 734.9(k), instead of asking the user. Decided
     with the user on 2026-12-23: (1) another ground as well does not matter;
     (2) where the user says the item is excluded for § 734.4(a)(8), that ground is
     not met, so the requirement stands if the item is subject to the EAR in another
     way. `FactsThatMatter` lists the facts about the entity for the commodities
     only, as neither ground reaches 3D992 or 3E992. README question 151. Issue #184
     replaced (2).
   * **Done (issue #184): the exclusion in § 734.4(a)(8).** `S734_3` works out whether
     the item is excluded from the § 742.4(a)(4) or § 742.6(a)(6) requirement, instead
     of asking the user, with the functions those sections use. Decided with the user on
     2026-12-23: (1) an item (a)(8) would catch but for the exclusion counts as on that
     ground, which reverses (2) above, and `a_8_ground_but_for_exclusion` marks an answer
     that rests on it; (2) an entity headquartered in Hong Kong is treated as in China in
     (a)(8), so the item stays subject to the EAR; (3) a deemed reexport is never
     excluded there; (4) `S734_3.ItemsSubjectToEar` takes the same facts as an input,
     `reexport_facts`, or `NotStated`, which keeps the item subject to the EAR. README
     questions 108 and 151 to 153. Issue #187 replaced (1).
   * **Done (issue #187): an excluded item that is subject to the EAR in another way.**
     Decided with the user on 2026-12-23, after reading the preamble of 89 FR 96790:
     (1) an item excluded for § 734.4(a)(8) is not on that ground, so §§ 742.4(a)(4) and
     742.6(a)(6)(i)(A) apply if another ground than § 734.9(k) makes it subject to the
     EAR, and `a_8_exclusion_undone_by_other_ground` marks an answer that rests on this;
     (2) for an entity headquartered in Hong Kong those requirements then apply too, and
     are *not determined* only if nothing but (a)(8) makes the item subject to the EAR;
     (3) an item that § 734.9(k) catches can still be excluded, whatever other ground it
     is on. README question 151.
   * **Done (issue #176): which facts can matter.** `S736_2.FactsThatMatter`
     lists the members of `ns_facts` and `rs_facts` that can change an answer.
     Each paragraph of §§ 742.4(a) and 742.6(a) that uses a fact has a
     `facts_a_...` under it, with the paragraph's own item and destination tests.
     Decided with the user on 2026-12-22: (1) the list does not depend on the
     answers; (2) the authorization of § 742.6(a)(2)(iii) or (v) is listed for
     every item § 742.4(a)(3) can reach (README question 104); (3) if it is not
     known whether the export is deemed, the facts of both cases are listed.
     `tools/test_facts_that_matter.sh` checks it in CI. No reading changed.
   * **Done (issue #178): the same for § 740.2.** `S740_2.FactsThatMatter` lists
     pairs of a restriction and a fact that can change whether it applies, so that
     ear-ala-web can name the blanks that could bar an exception and the bars that
     rest on a blank. Decided with the user on 2026-12-23. The list does not depend
     on any answer, the Country Chart columns included. `facts_...` stands under
     each paragraph; `tools/facts_that_matter/check_740_2.ml` checks it. No reading
     changed.
   * **Done (issue #166): § 738.3(a) and (a)(1).** GP 1 applies to the ECCNs that
     (a)(1) lists, to every destination. Other ECCNs that state a requirement in
     full are not modelled. README question 141.
   * **Done (issue #22): §§ 740.1 and 740.2(a)(1) to (a)(11)** in
     `ear/part_740/s740_2.catala_en` (§ 740.1 in `s740_1.catala_en`,
     included). `exception_route` gives, from § 740.1(a), the Part each
     general prohibition can be overcome under (Part 740 for GP 1, 2, 3 and
     8). `RestrictionsOnLicenseExceptions` takes the License Exception
     provision relied on (section and paragraph path), classification,
     Country Chart columns, destination, activity and facts, and returns
     the restrictions that bar it. Availability is *not available* or *not
     modelled*, never *available*, until the rest of § 740.2 (#110) and
     each exception's own terms are modelled. (a)(2) is not coded
     (circular, README question 54). Not connected to
     `S736_2.GeneralProhibitions` yet. The facts that Parts 742 and 746
     would supply (§ 742.7, § 742.11, the Russia/Belarus limited sanctions, Part 746's lists of
     permitted exceptions) are inputs for now; each becomes a sub-scope when
     its Part is modelled. § 772.1 "NATO" is quoted and coded literally.
     The DNR and LNR regions of Ukraine were added to `EXTRA_DESTINATIONS`.
     README questions 53 to 59.
   * **Done (issue #110): the rest of § 740.2**: (a)(12) to (a)(27), the
     notes to (a)(14) and (a), and (b) to (d), in the same scope. (a)(24) is
     [Reserved]; (b) and (d) are not coded (BIS's powers; a pointer to
     § 746.3). New inputs for facts from Parts 744, 748 and 774 and the ITAR
     (README inputs table). The generator now also emits Country Group A
     (for (a)(15), (a)(16), (a)(23)). Decided with the user on 2026-12-21:
     Hong Kong is its own destination in no group (it has no row in the
     pinned tables); footnote 4 to the A table is applied, so Crimea takes
     Ukraine's A designations; and (a)(13)'s third sentence ("to export") is
     read as exports only. README questions 60 to 68. Still to do in this
     slice: GP 4 to 10 (#108, #109), each exception's own terms, and
     connecting `S740_2` to `S736_2.GeneralProhibitions`.
   * **Done (issue #111): §§ 740.3 and 740.4, License Exceptions LVS and
     GBS**, in `ear/part_740/s740_3.catala_en` (module `S740_3`,
     `LicenseExceptionLvs`) and `s740_4.catala_en` (`S740_4`,
     `LicenseExceptionGbs`). Each checks the exception's own terms
     (`unmet_terms`) and runs `S740_2` with its section as the provision.
     Decided with the user on 2026-12-21: the availability is
     `NotAvailable` when an own term is unmet or § 740.2 bars the exception,
     and `NotModelled` otherwise, never `Available` (§ 740.2(a)(2) and Parts
     744 and 746 are not modelled); and GBS's "national security reasons
     only" is computed from `S738_4.CountryChart`, not taken as an input.
     The generator now also emits Country Group B (a list in the
     supplement, mapped to the chart's spellings by `B_ALIASES`); Crimea
     takes Ukraine's Group B designation under footnote 4. `sync_check.py`
     now accepts the text of an `<EXAMPLE>` (`<PSPACE>`) as a quote. The CCL
     facts (LVS value, "GBS-Yes", EI reasons) are inputs. README questions
     80 to 84.
15. **The Commerce Control List** (supplement no. 1 to part 774).
    * **Decided with the user on 2026-12-23 (issue #192; the CCL part of #12, whose
      other lists stay open):** a table is generated from the pinned XML, like the
      Country Chart. It refuses an entry it cannot read cleanly and never guesses.
      Its values are editable suggestions beside the entry's own text, and "not
      readable" or "not modelled" never reads as "no license required". Choosing the
      ECCN and the paragraph stays the user's input.
    * **Done (issue #192): the text of the entries.** `tools/gen_ccl_entries.py`
      writes `ear/part_774/supp1_774_entries.json`: 641 entries by ECCN, and the text
      between them (`README.md`, "CCL entry text"). Text only.
      It fails unless the text written is the whole text of the supplement, in order.
      `sync_status.py` compares it with today's text, so a change to any entry makes the
      state `drifted`; the supplement had about 12 substantive amendment dates a year
      from 2022 to 2026. README question 164.
    * **Done (issue #193): the references to §§ 742.4(a)(5), 742.6(a)(10) and (a)(15).**
      `tools/gen_ccl_section_references.py` writes the module
      `Supp1_774_section_references`: 32 entries cite at least one of them. Decided with
      the user on 2026-12-23: an entry that never cites a section is a "no", shown as
      such, not a blank. An unknown ECCN is `NoEntry`, not a "no". Six entries are
      refused. 3E001 is a "no" with a flag, because both sections name it although it
      cites neither. The inputs stay inputs. README questions 165 and 166.
    * **Done (issue #194): the Country Chart columns, by paragraph, and whether the entry
      refers to another provision.** `tools/gen_ccl_chart_columns.py` writes the module
      `Supp1_774_chart_columns`: 425 entries read, 216 refused, each listed with its
      reasons. Decided with the user on 2026-12-23: (1) a UN row counts as referring to
      another provision; (2) 9A604.y is read literally until June 1, 2027, with a flag,
      and the generator fails for a later snapshot; (3) a note that changes no
      requirement may be approved one by one, by its hash (`APPROVED_NOTES`). Until then
      its entry is refused. The user approved six notes on 2026-12-23, all on reporting
      under §§ 743.1 or 743.8, which unlocked 21 entries; 9 of the 216 wait only for
      another note. There are two flags for
      references, because `S736_2` asks about provisions other than §§ 742.4(a) and
      742.6(a), and `S738_4` about any. The inputs stay inputs. README questions 167 to
      171.
    * **Open:** LVS and GBS (#195), with a question to decide first; ear-ala-web (#196).

## Known issues in § 734.9 found so far

Found while building (e), and recorded in `sync.toml`: README questions 144 to
150. (e)(1) omits 5D002 and 5E002, which (e)(2) includes; probably deliberate.

Found while building (i), and recorded in `sync.toml`:

* (i)(1)(ii) omits 4D993, which (i)(1)(i) lists.
* (i)(1) sets no test on the item, so EAR99 items can be caught.

Found while building (b), and recorded in `sync.toml`:

* (b)(1)(ii)(A) drops the cross-reference to Supp. 2 to Part 748 (o)(3)(i)
  that (b)(1)(i)(A) has. Read as the same written-assurance test.
* "Subject to national security controls as designated in the applicable
  ECCN" leaves open whether an NS reason anywhere in the ECCN suffices, or
  only one that covers the item's own paragraph. Left to the input for now.

Found while building (d), and recorded in `sync.toml`:

* (d)(1)(ii)(B) omits 0A919, which (d)(1)(i)(B) includes. An 0A919 item made
  by a plant built with 600-series technology is not caught by (d).
* (d)(2) leaves out Country Group D:2, but every D:2 country in the current
  table is also in another listed group, so the omission changes nothing today.

Found while building (f), and recorded in `sync.toml`:

* (f)(1)(ii)(A) drops "subject to the EAR", which (f)(1)(i)(A) has, and
  restates its own lead-in.
* (f)(2) says "produced in or destined to", where (j)(2)(ii) says "located in
  or destined to". Also a typo: `or” development”`.

## Catala notes (version 1.3.2)

* No `text` type. ECCN paragraph paths are lists of letter or numeral steps.
* A module's name must match its file name.
* Constructors from another module are written `Module.Enum.Constructor`.
* Scopes cannot be called from top-level declarations, only from inside
  scopes. Tests use the scope under test as a sub-scope.
* `field` and `number` are reserved words.
* `f of x but replace {…}` parses as `f of (x but replace {…})`.
  Parenthesise the call.
* `List_en.sequence of a, b` excludes `b` (`sequence of 1, 2 = [1]`),
  although its doc comment gives an inclusive example.
* `not f of x` parses as `(not f) of x`. Write `not (f of x)`.
* `sum money of` is deprecated; use `Money.sum of`.
* `match f of x with pattern` does not parse: write `match (f of x) with
  pattern`. In patterns, constructors from another module are qualified too
  (`-- C.Row.Marked content cols:`).
* Top-level declarations in a test file are private to it; helpers shared by
  several test files live in the `Test_helpers` module.
