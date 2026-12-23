# ear-ala

An executable model of parts of the U.S. Export Administration Regulations
(EAR, 15 CFR Parts 730–774), written in [Catala](https://catala-lang.org/).

Each Catala file quotes the regulation text it implements, paragraph by
paragraph, with the code directly underneath. A sync manifest records which
quoted paragraphs still match the current eCFR text, and which code has been
reviewed against the current quote.

**Status (2026-12-23):** The top-level scope, `S736_2.GeneralProhibitions`
(§ 736.2), returns for each of the ten general prohibitions *applies*, *does
not apply* or *not modelled*. General Prohibitions One to Three are modelled,
and Six only for part of § 746.8(a) (Russia and Belarus), where it can apply but
never reads *does not apply*; the others are *not modelled*, so the model never says
"no license required". § 734.3 (items subject to the EAR) and § 734.4 (de
minimis U.S. content) are modelled, with § 734.9 called from § 734.3(a)(4)
and (a)(5). §§ 738.3 and 738.4 and the Commerce Country Chart (supplement
no. 1 to part 738) are modelled: given an item's Country Chart column
identifiers, the model says whether the chart requires a license to the
destination. It is not yet connected to § 734.4. All eleven paragraphs
of § 734.9 are modelled. Its Foreign-Direct Product (FDP) rules are:
paragraph (b), the National Security rule; (c), the 9x515 rule; (d), the "600 series" rule; (e), the Entity List rules for
footnotes 1, 4 and 5 (without the 50 percent ownership sentences, which are
stayed until January 10, 2027); (f), the Russia/Belarus/Crimea rule; (g), the
Russia/Belarus-Military End User and Procurement rule for footnote 3 (again without
the ownership sentences); (h), the
advanced computing rule; (i), the "supercomputer" rule; (j), the Iran rule; and (k), the Semiconductor Manufacturing Equipment (SME) rule.
§ 734.9(a) is quoted: its is-informed authority ((a)(3)) is a further ground,
on the user's input that BIS has informed them. §§ 740.1 and
740.2, the restrictions on all License Exceptions, are modelled (all but
§ 740.2(a)(2), which is circular, and the pointers in (b) and (d)): the model
can say that a restriction bars a License Exception, but never yet that one
is available. License Exceptions LVS (§ 740.3) and GBS (§ 740.4) have their
own terms coded too, with the same limit. §§ 738.1 and 738.2 (how an ECCN is built) are quoted, with a
scope that checks an ECCN's shape. § 742.1 is quoted, with a scope that
returns the pointers to other Parts it gives. §§ 734.7, 734.8 and 734.10
(published, fundamental research, patents and standards-related activity)
are coded under § 734.3(b)(3). §§ 734.13 to 734.18 (export, reexport,
release, transfer (in-country), encryption software, and activities that are
none of these) are coded in a scope that computes the activity from facts
about one event; it is not connected to the top level yet. § 734.19 (access
information and software keys) has two scopes of its own. § 734.20
(activities that are not deemed reexports) is coded in the same scope as
§§ 734.13 to 734.18. § 742.4(a)
(national security license requirements) has a scope of its own, used by General
Prohibitions One and Three. Supplement no. 4 to part 742 is generated, and no. 7 is
quoted without code. § 742.6(a) (regional stability license requirements) has a
scope of its own too, used in the same way; the rest of § 742.6 is not modelled.
The text of every entry of the Commerce Control List (supplement no. 1 to part 774)
is generated for lookup by ECCN (see "CCL entry text"). From it the model reads which
entries reference § 742.4(a)(5), § 742.6(a)(10) or (a)(15), as a suggestion for those
inputs. `Supp1_774_chart_columns` suggests the Country Chart columns of 425 of the 641
entries, by paragraph, and whether the entry refers to another provision; it refuses
the others.
§ 746.8(a)(1) to (a)(3) (license requirements for Russia and Belarus, and for items
that § 734.9(f) and (g) catch) have a scope, with the exclusions of (a)(12) that bear
on them, used by General Prohibitions Three and Six; (a)(4) to (a)(8) are not
modelled. Supplement no. 3 to part 746 is generated.
`S736_2.FactsThatMatter` lists which of the facts §§ 742.4(a) and 742.6(a) take
can change an answer for an item, a destination and an activity, and
`S740_2.FactsThatMatter` does the same for § 740.2.
1104 tests pass.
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
ear/part_734/s734_3.catala_en       § 734.3: items subject to the EAR (top level)
ear/part_734/s734_4.catala_en       § 734.4: de minimis U.S. content
ear/part_734/s734_7.catala_en       § 734.7: published, included by s734_3.catala_en
ear/part_734/s734_8.catala_en       § 734.8: fundamental research, included by s734_3.catala_en
ear/part_734/s734_10.catala_en      § 734.10: patents, standards-related activity, included by s734_3.catala_en
ear/part_734/s734_13.catala_en      § 734.13: export; activity definitions (top level)
ear/part_734/s734_14.catala_en      § 734.14: reexport, included by s734_13.catala_en
ear/part_734/s734_15.catala_en      § 734.15: release, included by s734_13.catala_en
ear/part_734/s734_16.catala_en      § 734.16: transfer (in-country), included by s734_13.catala_en
ear/part_734/s734_17.catala_en      § 734.17: export of encryption software, included by s734_13.catala_en
ear/part_734/s734_18.catala_en      § 734.18: activities that are not exports, included by s734_13.catala_en
ear/part_734/s734_19.catala_en      § 734.19: access information and software keys
ear/part_734/s734_20.catala_en      § 734.20: activities that are not deemed reexports, included by s734_13.catala_en
ear/part_734/s734_9.catala_en       § 734.9: shared product-scope scope, top level
ear/part_734/s734_9_a.catala_en     § 734.9(a), included by s734_9.catala_en
ear/part_734/s734_9_b.catala_en     § 734.9(b), included by s734_9.catala_en
ear/part_734/s734_9_c.catala_en     § 734.9(c), included by s734_9.catala_en
ear/part_734/s734_9_d.catala_en     § 734.9(d), included by s734_9.catala_en
ear/part_734/s734_9_e.catala_en     § 734.9(e), included by s734_9.catala_en
ear/part_734/s734_9_f.catala_en     § 734.9(f), included by s734_9.catala_en
ear/part_734/s734_9_g.catala_en     § 734.9(g), included by s734_9.catala_en
ear/part_734/s734_9_h.catala_en     § 734.9(h), included by s734_9.catala_en
ear/part_734/s734_9_i.catala_en     § 734.9(i), included by s734_9.catala_en
ear/part_734/s734_9_j.catala_en     § 734.9(j), included by s734_9.catala_en
ear/part_734/s734_9_k.catala_en     § 734.9(k), included by s734_9.catala_en
ear/part_736/s736_2.catala_en       § 736.2: General Prohibitions One to Three, top-level scope
ear/part_736/s736_1.catala_en       § 736.1, included by s736_2.catala_en (no code)
ear/part_738/s738_4.catala_en       §§ 738.3, 738.4: reading the Commerce Country Chart
ear/part_738/s738_2.catala_en       § 738.2: the structure of an ECCN
ear/part_738/s738_1.catala_en       § 738.1, included by s738_2.catala_en
ear/part_738/supp1_738_country_chart.catala_en    GENERATED Commerce Country Chart
ear/part_740/s740_2.catala_en       § 740.2: restrictions on all License Exceptions
ear/part_740/s740_1.catala_en       § 740.1, included by s740_2.catala_en
ear/part_740/s740_3.catala_en       § 740.3: License Exception LVS
ear/part_740/s740_4.catala_en       § 740.4: License Exception GBS
ear/part_740/supp1_740_country_groups.catala_en   GENERATED Country Groups A, B, D, E,
                                    and the Country enumeration (every chart
                                    row, plus Crimea, the DNR and LNR regions
                                    of Ukraine and Hong Kong, which are on no
                                    table)
ear/part_742/s742_1.catala_en       § 742.1: what Part 742 covers (pointers only)
ear/part_742/s742_4.catala_en       § 742.4(a): national security license requirements
ear/part_742/s742_6.catala_en       § 742.6(a): regional stability license requirements
ear/part_742/supp7_742.catala_en    Supp. 7 to Part 742, included by s742_4.catala_en (no code)
ear/part_742/supp4_742_countries.catala_en        GENERATED Supp. 4 to Part 742 country list
ear/part_746/s746_8.catala_en       § 746.8(a)(1) to (a)(3), (a)(12): Russia and Belarus license requirements
ear/part_746/supp3_746_countries.catala_en        GENERATED Supp. 3 to Part 746 country list
ear/part_772/s772_1.catala_en       § 772.1 definitions (only those used so far)
ear/part_774/supp1_774_entries.json  GENERATED text of the Commerce Control List, by ECCN
ear/part_774/supp1_774_section_references.catala_en  GENERATED CCL entries that reference
                                    §§ 742.4(a)(5), 742.6(a)(10) and (a)(15)
ear/part_774/supp1_774_chart_columns.catala_en  GENERATED Country Chart columns of the CCL
                                    entries, and the entries refused, with the reasons
ear/part_*/sync.toml                sync manifest for each Part
source/ecfr/<date>/                 pinned eCFR XML the quotes come from
tests/                              Catala test scopes (assertions) and shared helpers
tools/gen_country_groups.py         regenerates the Country Group module
tools/gen_country_chart.py          regenerates the Commerce Country Chart module
tools/gen_supp4_742.py              regenerates the Supp. 4 to Part 742 module
tools/gen_supp3_746.py              regenerates the Supp. 3 to Part 746 module
tools/gen_ccl_entries.py            regenerates the text of the CCL entries
tools/gen_ccl_section_references.py regenerates the CCL section references module
tools/gen_ccl_chart_columns.py      regenerates the CCL Country Chart columns module
tools/sync_check.py                 checks quotes against the snapshot and eCFR
tools/sync_status.py                writes the sync status file (see below)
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
tools/test_facts_that_matter.sh
```

```bash
python3 tools/sync_check.py check --online
```

The Catala tests, the check of the two `FactsThatMatter` scopes on random answers, the
offline check and the checker's tests run on every
push and pull request to `main`; the online check runs weekly and opens an `ecfr-drift` issue when
the eCFR text has moved on. See `PLAN.md`, "Sync tracking".

## Sync status file

The `sync-status` workflow publishes a JSON file that says how much of the EAR
the model implements and whether its quotes still match the eCFR:

    https://raw.githubusercontent.com/kkostrzewa/ear-ala/status/sync-status.json

It lives on the `status` branch, which holds nothing else. The workflow runs
every Monday, on each push to `main`, and by hand. ear-ala-web displays the file.
**It covers only the text the model quotes, and says nothing about whether the
code reads that text correctly.** This project is not legal advice.

| Field | Meaning |
|---|---|
| `schema_version` | 1. It goes up if a field changes its meaning or is removed |
| `state` | `in_sync`: every quote and generated table matches the eCFR. `drifted`: the text of at least one changed, or its section was removed. `unknown`: the check gave no result |
| `implemented_percent` | words in quoted paragraphs marked `implemented`, as a share of all section text in Parts 730 to 774. Supplements are left out of both |
| `quoted_percent` | the same for all quoted paragraphs |
| `pinned_date` | the eCFR date the quotes were taken from |
| `ecfr_date_checked` | the eCFR date the quotes were compared with |
| `last_successful_check` | the day (UTC) a check last gave a result. A failed check does not change it |
| `days_out_of_date` | for each section or supplement whose text changed, the days from its latest amendment to `ecfr_date_checked`; the largest of these. A minimum: the change may have come in an earlier amendment. `null` if unknown |
| `changed_paragraphs`, `changed_tables` | the quoted paragraphs whose text changed or was removed; the supplements behind generated tables whose text changed |
| `amended_without_quote_change` | sections and supplements amended since the pin with no change to our quotes. They may hold a new paragraph, so they need a look |
| `last_successful_result` | when `state` is `unknown`: what the last successful check found, with its own `pinned_date` and `model_commit`. Otherwise `null` |
| `model_commit`, `model_commit_date` | the ear-ala commit the file describes |
| `scope_note` | the limits above, for display |

A new section, or a change in a section the model does not quote, is not
detected. The weekly `ecfr-drift` workflow is separate, and opens an issue.

## CCL entry text

`ear/part_774/supp1_774_entries.json` holds the text of the 641 entries of the
Commerce Control List (supplement no. 1 to part 774) as of the pinned date, to be
looked up by ECCN. **It is text only**, and an ECCN's presence or absence there
says nothing about whether a license is required. Choosing the ECCN stays the user's
input. This project is not legal advice.

| Field | Meaning |
|---|---|
| `disclaimer`, `source`, `ecfr_date`, `title` | the disclaimer, where the text comes from, the eCFR date, and the supplement's heading |
| `entries` | ECCN to its `heading` and its `blocks`, in the order of the text. `blocks` is empty where the heading is the whole entry (as for most items "subject to the ITAR") |
| `editorial_notes` (in an entry) | only where an editorial note of the eCFR names the entry: show it with the entry. Today only 9A005, whose text may be out of date |
| `other_text` | the text that belongs to no one entry, with the ECCN it stands `before` (`null` at the end): category headings, the EAR99 lines, and **notes that apply to several entries**, such as the notes to Category 5, Part 2, before 5A002 |
| `editorial_notes` (at the top) | all the editorial notes at the end of the supplement |

A block is one of `{"text"}`, `{"heading"}`, `{"note", "paragraphs"}` (`note` is the
note's own heading, which can be empty), `{"table"}` (with `head`, `body` and
sometimes `caption` and `foot`, each a list; all but `caption` hold rows of cells) and
`{"image"}` (a path on www.ecfr.gov: the formulas in 3B001 and 3B993, which are
pictures, so a page that does not show them must say that a formula is missing).
Where text has superscripts or subscripts it is a list instead of a string, such as
`["2 × 10", {"sup": "−4"}, " ohm cm"]`. **Show them as such**: joined up, this would
read "2 × 10−4". Bold and italics are left out.

## CCL section references

`Supp1_774_section_references` suggests answers for three inputs: whether the ECCN's
entry has a license requirement that references § 742.4(a)(5) (`cites_742_4_a_5`),
§ 742.6(a)(10) (`cites_742_6_a_10`) or § 742.6(a)(15) (`cites_742_6_a_15`). Each takes
a classification. No scope uses them: the user's input decides, and the suggestion
belongs beside the entry's text.

| Answer | Suggestion |
|---|---|
| `Cited` | yes |
| `NotCited` | no: nothing in the entry's text references the section |
| `NotCitedForParagraph` | no: the entry references it, for other paragraphs only |
| `DeeperParagraphNeeded` | none: it holds for part of this paragraph (3B001.c.1, for example). Ask for a deeper one |
| `NotReadable` | none: the entry references the section for a scope that is not read, such as "software" for another entry's items (3D001, 3D002, 3D992, 3E992; for (a)(15), 3E001 and 6E001). The user must read the entry |
| `NoEntry` | none: EAR99, or no entry with that number. Whether the paragraph exists is not checked |

**A "no" is about this one reference, never "no license required".** Where
`named_by_742_4_a_5_and_742_6_a_10_but_not_citing` is true (3E001), the "no" needs a
warning: see question 165.

## CCL Country Chart columns

`Supp1_774_chart_columns.requirements` takes a classification and suggests the item's
Country Chart columns and the input `refers_to_other_provision`. No scope uses it: the
user's input decides, and the suggestion belongs beside the entry's text. This project
is not legal advice.

| Answer | Suggestion |
|---|---|
| `Read` | the fields below |
| `NoRow` | none: the entry's table has no row for this paragraph (1B233.a). Say so |
| `DeeperParagraphNeeded` | none: the rows differ within this paragraph (3B001.c, or 0A617 without a paragraph). Ask for a deeper one. An item under 4A005 but not 4A005.z has none, because the entry describes it only in its heading: the user must read the entry |
| `ParagraphNotListed` | none: the rows differ by paragraph, and the entry lists no such paragraph. Where every row covers the entire entry, whether the paragraph exists is not checked |
| `NotReadable` | none: the entry was refused. The generated file lists each refused entry with the reasons. The user must read the entry |
| `NoEntry` | none: EAR99, or no entry with that number |

| Field of `Read` | Meaning |
|---|---|
| `columns` | the columns the entry names for the paragraph |
| `refers_to_other_provision` | for `S738_4` and `S740_4`: the entry refers to any other provision of the EAR for a requirement. A UN row counts |
| `refers_beyond_742_4_a_and_742_6_a` | for `chart_facts.refers_to_other_provision` of `S736_2`, which reads those two sections itself: the entry refers to one other than them |
| `states_requirement_in_words` | a row states a requirement in words, such as "To or within the United Arab Emirates or ...". No column shows it and it may cite no provision, so **show the row's text** |
| `literal_reading_of_9a604_y` | the answer rests on question 167 and needs a warning |

**No answer means "no license required"**, and neither does an empty list of columns:
0B999 names none, and requires a license to Iraq and North Korea.

A note in an entry's "License Requirements" section refuses the entry until the
maintainer approves that note, by its hash, as changing no requirement
(`APPROVED_NOTES` in the generator). Six are approved, all on reporting under §§ 743.1 or
743.8; 9 entries wait only for another note. To list the notes not yet approved, with
their text:

```bash
python3 tools/gen_ccl_chart_columns.py notes source/ecfr/2026-12-15/part774_supp1.xml 2026-12-15
```

## What the model does and does not decide

The top level is `S736_2.GeneralProhibitions`. For a transaction (an item,
a destination, and whether it is an export, a reexport or a transfer
(in-country)) it returns, for each of the ten general prohibitions of
§ 736.2(b), *applies*, *does not apply* or *not modelled*. *Applies* means a
license is needed unless a License Exception or other authorization overcomes
it; whether a License Exception is available is not modelled yet (see
`S740_2` below). *Not modelled* is never "no
license required". GP 1 is read through the Commerce Country Chart and the
license requirements of §§ 738.3(a)(1), 742.4(a) and 742.6(a), GP 2
through de minimis, and GP 3 through the FDP rules, as described below. GP 3
*applies* when § 734.9 catches the item and § 742.4(a), § 742.6(a) or
§ 746.8(a)(1) to (a)(3) requires a
license. Otherwise it is *not modelled* for such an item, because the other
license requirements it points to (the rest of Parts 742 and 746, Parts 744 and 764)
are not modelled. GP 6 *applies* when § 746.8(a)(1) to (a)(3) requires a license to
Russia, Belarus or the temporarily occupied Crimea region of Ukraine, and is
otherwise *not modelled*. GP 4, 5 and 7 to 10
are always *not modelled*. `ns_requirements` and `rs_requirements` list what
§§ 742.4(a) and 742.6(a) require even when no general prohibition modelled here
names the transaction, such as a transfer (in-country) of a U.S.-origin item:
**read them together with the ten answers**. `russia_requirements` does the same
for § 746.8(a)(1) to (a)(3).

Underneath, the model answers one question: is an item "subject to the EAR" under § 734.3, and
on which grounds? Those are: being in the United States, U.S. origin, U.S.
content with no de minimis level or above the de minimis levels of § 734.4,
the FDP rules of § 734.9 ((b) to (k)), a BIS
notice that the item is subject to the EAR under § 734.9 ((a)(3)), and the
note on items made from encryption items exported under License Exception
ENC; less the exclusions in § 734.3(b). It stops there. Whether a license is
needed is a later step (see `PLAN.md`).

Separately, `S738_4.CountryChart` answers one part of that later step: does
the Commerce Country Chart mark an "X" for the item's column identifiers and
the destination (§ 738.4(a)(2))? Its `NoChartRequirement` outcome does not
mean that no license is required: License Exceptions, General Prohibitions
Four through Ten, license requirements an ECCN states outside the chart, and
the rules the chart's footnotes point to are all outside it. `S734_9.ForeignDirectProductRules`
can still be called on its own for the FDP question alone.

`S734_13.ActivityDefinitions` reads §§ 734.13 to 734.18 and 734.20: from facts about one
event (a shipment or transmission, a release, a spacecraft transfer, a change
of end use or end user abroad, a transfer of encryption software to an embassy
or affiliate, making encryption software available abroad, or a launch into
space) it says whether the event is an export, a reexport, a transfer
(in-country) or none of them, whether it is a deemed export or reexport, and
the destinations it counts as going to (the final destination; for a release,
the person's most recent country of citizenship or permanent residency). When
§ 734.18 or § 734.20 makes it none of them, `not_an_activity_under` names the paragraph.
`destination_not_stated` marks an export for which the text names no
destination. `exceptions_to_check` lists what is left to check: § 734.20 for a deemed
reexport when the facts it asks about are not given, and § 734.17 for a release of encryption source
code (question 88). It is not connected to `S736_2.GeneralProhibitions`, which
still takes the activity and destination as inputs.

`S734_19.AccessInformation` says, for a transfer of "access information" (such
as a decryption key or password) made with "knowledge" that it would result in
an unauthorized release, which activity and destinations a "comparable
authorization" follows. It does not say whether an authorization is needed, and
when it returns nothing, § 734.15(b) may still apply (question 94).
`S734_19.SoftwareKey` gives a software license key the classification of the
software or hardware it is for.

`S738_2.EccnStructure` checks an ECCN against the structure § 738.2
describes: a category from 0 to 9 and an entry number of three digits. It
also reads the entry number against Table 1 to § 738.2(d)(1) and the
unilateral patterns of (d)(1)(ii), and says whether the ECCN is in the 0Y521
series (§ 738.1(a)(3)). It does not classify items, and it does not infer an
item's Reasons for Control from its number. No other scope calls it yet, so
an ECCN outside that structure is not rejected elsewhere.
`S738_2.column_reason` gives the Reason for Control that a Country Chart
column identifier names.

`S742_1.Part742Coverage` gives, for an item and a destination, the pointers
§ 742.1 makes away from Part 742: Part 754 for the Short Supply ECCNs of
(b)(1), Part 746 for Cuba and Iran ((c)), and §§ 742.8 and 742.19 and Part
746 for Iran and North Korea ((d)). None of Part 742's own license
requirements are modelled, so an empty list says nothing about them. No
other scope calls it yet.

`S742_4.NationalSecurityRequirement` says which paragraphs of § 742.4(a)
require a license for national security reasons. An empty list means only that
§ 742.4(a) requires none: other reasons for control, Part 744 and Part 746 are
outside it. Always read it with `hong_kong_not_determined`, which lists the
paragraphs that would require a license if Hong Kong is to be treated as China
(question 108). `S736_2.GeneralProhibitions` calls it.

`S742_6.RegionalStabilityRequirement` says which paragraphs of § 742.6(a)
require a license for regional stability reasons. An empty list means only that
§ 742.6(a) requires none: other reasons for control, Part 744 and Part 746 are
outside it, and the CCL states some regional stability requirements that
§ 742.6(a) does not (questions 126 and 127). Always read it with
`hong_kong_not_determined`, as for § 742.4(a) (question 118). For a deemed
export or reexport, `general_order_6_to_check` says when General Order No. 6,
which is not modelled, may authorize it. `S736_2.GeneralProhibitions` calls it.

`S746_8.RussiaBelarusRequirements` says which of § 746.8(a)(1) to (a)(3) require a
license, after the exclusions of (a)(12)(i), (ii) and (iii)(A). **An empty list does
not mean that no license is required**: (a)(4) to (a)(8) (oil and gas, the items in
supplements no. 2, 4, 5 and 6, and EAR99 software) are not modelled, and an exclusion
lifts requirements of § 746.8 only. `excluded` names each requirement an exclusion
lifted. `coalition_exclusion_not_determined` says that a requirement might be lifted
if the country the item is shipped from were stated, and
`a_1_despite_coalition_exclusion` marks an answer that rests on question 157.
`S736_2.GeneralProhibitions` calls it, and returns these in its `russia_...` outputs.

`S736_2.FactsThatMatter` lists the facts in `ns_facts` and `rs_facts` that can
change a result of `S736_2.GeneralProhibitions` for an item's classification, a
destination, an activity and whether it is a deemed export or reexport (yes, no
or not known). A fact is listed if it can matter for some answers to the others,
so the list does not depend on any answer. It is meant for telling a user which
blank answers could matter. A fact that is not listed changes nothing **in this
model**, and an empty list does not mean that no license is required. It says
nothing about the other inputs, among them what "software" or "technology" is for
(`rs_facts.for_items`). `tools/test_facts_that_matter.sh` compares the lists with
the results on random answers; that is evidence, not proof.

`S740_2.RestrictionsOnLicenseExceptions` takes the License Exception
provision the user relies on (a section of Part 740 and its paragraph, such
as § 740.9(a)(4)) and checks it against the restrictions of § 740.2. It
returns the restrictions that bar it, and an availability of *not
available* if any does, else *not modelled*. It never returns *available*:
§ 740.2(a)(2) is not modelled, and neither are the own terms of most
exceptions. `S740_2.exception_route` says, for each general prohibition,
whether § 740.1(a) lets a Part 740 exception overcome it (GP 1, 2, 3 and 8).
It is not connected to `S736_2.GeneralProhibitions` yet. Facts that would
come from Parts 742 and 746 (whether § 742.7 or § 742.11 reaches the item,
whether Part 746 lists the exception), from Parts 744 and 748 (the Unverified List, the parties to
the transaction) and from Part 774 (supplement no. 5's item-specific
exceptions) are inputs until those Parts are modelled.

`S740_2.FactsThatMatter` lists the facts of § 740.2 (`RestrictionFacts`) that can
matter for a provision, an item's classification, a destination and an activity,
each with the restriction it can matter to. It is meant for telling a user which
blank answers could bar the exception, and which bars rest on a blank answer. As
with `S736_2.FactsThatMatter`, a fact is listed if it can matter for some answers
to the others (the Country Chart columns included), so the list does not depend on
any answer, and `tools/test_facts_that_matter.sh` compares it with the results on
random answers. A fact that is not listed changes nothing **in this model**; an
empty list would not mean that the exception is available.

`S740_3.LicenseExceptionLvs` and `S740_4.LicenseExceptionGbs` check License
Exceptions LVS and GBS: their own terms (`unmet_terms` lists those not met)
and, through `S740_2`, the restrictions of § 740.2. They return *not
available* if an own term is not met or a restriction bars the exception,
else *not modelled*, never *available*. LVS looks at one ECCN entry of one
order; run it once per entry. GBS reads the Country Chart (`S738_4`) to see
whether the chart indicates a license requirement for national security
reasons only.

These facts are **inputs**. The model does not decide them, and the answer is
only as good as they are:

| Input | Used by | Why it is an input |
|---|---|---|
| Whether the transaction is an export (from the United States), a reexport (including an "export from abroad") or a transfer (in-country) | § 736.2(b)(1) to (b)(3) | follows the definitions in §§ 734.13 to 734.16, modelled in `S734_13.ActivityDefinitions` but not connected yet |
| The item's ECCN | all | classification needs engineering judgment |
| Whether the item is located outside the United States | all | a fact |
| What "technology" or "software" the item, or the plant that made it, is a "direct product" of. A plant counts through a 'major component' of it too: "equipment" essential to the "production" of an item, including testing "equipment" (§ 734.9(a)(1)(i)) | all | a judgment about lineage; whether equipment is a 'major component' is a judgment |
| Whether BIS has informed the person, by specific notice or by amending the EAR, that the item is subject to the EAR under § 734.9 (`informed_by_bis_subject_to_ear`) | § 734.9(a)(3) | a fact about BIS's notice, outside the regulation's text |
| Whether that technology or software is of U.S. origin | all | a fact |
| Whether it "requires a written assurance" (Supp. 2 to Part 748 (o)(3)(i); § 740.6) | (b) | depends on how it was exported, not only on its ECCN |
| Whether the item's ECCN carries national security controls | (b) | stands in for the Commerce Control List (Part 774), not modelled yet |
| Paragraph-level ECCN, e.g. 3B001.c.1 or 3A001.z | (e)(3), (h), (k) | classification |
| What a "technology", "software" or item is "for", e.g. "3E001 (for 3B commodities)" | (e)(3), (h), (k) | a judgment about its use |
| Whether the item is an integrated circuit, "computer", "electronic assembly" or "component" | (h) | a judgment under the § 772.1 definitions |
| For each commodity the item contains: the technology behind the plant outside the United States that made it | (e)(3), (k) | a judgment about lineage |
| The destination | (b), (c), (d) | these rules test the destination itself, with no "knowledge" standard |
| The destinations there is "knowledge" of | (f), (h), (j), (k) | "knowledge" (§ 772.1) is a judgment |
| Knowledge of incorporation into a non-EAR99 "part", "component", "computer" or "equipment" | (h) | as above |
| For "technology": known headquarters of its developer and the developer's ultimate parent, and whether it is for mask or wafer/die "production" | (h) | as above |
| Where a "supercomputer" the item is known to be for, or for whose parts it is known to be used, is located or destined | (i) | "supercomputer" (§ 772.1) and the end use are judgments |
| Whether the item is identified in supplement no. 6 or no. 7 to part 746 | (f) (both), (j) (no. 7) | a lookup by tariff code, not modelled |
| Where a Category 3–9 or supplement no. 7 "part", "component" or "equipment" the item is known to go into, or help develop or produce, is located or destined | (j) | "knowledge" |
| The countries whose government is known to be a party to the transaction | (j) | "knowledge" |
| Where a CCL or supplement no. 6 or 7 "part", "component" or "equipment" the item is known to go into, or help develop or produce, is produced or destined | (f) | "knowledge" |
| Knowledge that the item will be incorporated into, or used to develop or produce, a "part", "component" or "equipment" produced, purchased or ordered by an entity with a footnote 1, footnote 3 or footnote 4 designation; for footnote 5, incorporation only | (e)(1), (e)(2), (e)(3), (g) | "knowledge"; the Entity List is a lookup, not modelled. Only entities that carry the footnote themselves, while the ownership sentences are stayed (until January 10, 2027) |
| Knowledge that an entity with a footnote 1, 3, 4 or 5 designation is a party to any transaction involving the item | (e)(1), (e)(2), (e)(3), (g) | as above |
| Where a "facility" at which logic or DRAM "advanced-node integrated circuits" are produced is located, if an entity located there is known to be a party, or to produce, purchase or order something the item will be incorporated into | (e)(3) | "knowledge", and what a facility makes, are judgments; the model tests for Macau and Country Group D:5 |
| Headquarters countries of every party to the transaction, and of their ultimate parents | (h) | a fact about the parties; Note 6 sets no knowledge standard |
| Whether the item is of U.S. origin | § 734.3(a)(2) | a fact |
| Which exclusions in § 734.3(b) apply, other than (b)(3)(i), (ii) and (iv) (exclusive control by another agency, printed matter, catalog courses, and the rest) | § 734.3(b) | each is a judgment; exclusive ITAR control is the jurisdiction question |
| Whether the "technology" or "software" is unclassified, and whether it has been made available to the public without restrictions upon further dissemination (`published`) | § 734.7(a), (a)(1)–(4) | a judgment; (a)(1) to (a)(4) are examples |
| To whom it was submitted, and whether with the intention that it be made publicly available if accepted | § 734.7(a)(5) | a fact about the submission and the submitter's intent |
| Whether it is firearm production "software" or "technology" posted on the internet in a format ready for CNC or additive manufacturing equipment | § 734.7(c) | a judgment; the ECCNs named are the firearm's |
| Whether it arises during or results from fundamental research; whether the researchers are free to publish it apart from any prepublication review; the kind of prepublication review | § 734.8 | judgments, applying the definition in (c) and the notes |
| The patent documents the "technology" is contained in, and whether an invention secrecy order covers it | § 734.10(a), § 734.3(b)(3)(iv) | facts about the documents |
| Whether it is released for a "standards-related activity"; anti-terrorism-only control; the conditions of (b)(1)(iii) and (iv) beyond the ECCN paragraph; whether the standard is, or is intended to be, "published" | § 734.10(b) | judgments; the CCL's reasons for control are not modelled |
| Whether the item was developed or produced from U.S. encryption items exported under License Exception ENC (§ 740.17(a)) | § 734.3, note to (a)(4) | § 740.17 is not modelled |
| The event (`event`): a shipment or transmission (where from, final destination, transit countries), a release of "technology", source code or object code, a transfer of registration, control or ownership of a spacecraft, a change of end use or end user abroad, a transfer of "software" in the United States to an embassy or affiliate of a foreign country, making "software" available for transfer abroad, or a launch into space | §§ 734.13 to 734.18 | whether an act is a "release" or a change of end use or user, and who is an "affiliate" of a foreign country, are judgments |
| Whether the recipient of a release is a "foreign person" (`recipient_foreign_person`), and their most recent country of citizenship or permanent residency (`recipient_country`) | §§ 734.13(a)(2), (b), 734.14(a)(2), (b) | § 772.1 definition; facts about the person |
| Whether a spacecraft provides space-based logistics, assembly or servicing of any spacecraft (`logistics_assembly_or_servicing`), and every country the recipient is in or a national of (`recipient_countries`) | §§ 734.13(a)(3), 734.14(a)(3) | a technical judgment; facts about the recipient |
| Whether the item, "technology" or source code is subject to the EAR (`item_subject_to_ear`) | §§ 734.13(a)(3), 734.14 | what `S734_3` computes, not connected yet |
| Whether "software" is encryption source code or object code (`encryption_software`, `EncryptionSourceCode`), and whether it is controlled for "EI" reasons under ECCN 5D002 (`ei_controlled_5d002`) | § 734.17 | § 772.1 definitions; classification |
| Whether "software" made available is accessible to persons outside the United States; whether the precautions are adequate to prevent unauthorized transfer; whether it is an Internet transfer of a § 740.17(b)(2) product; whether each measure of (c)(1) to (3) is in place | § 734.17(b)(2), (c) | adequacy is a judgment; § 740.17 is not modelled |
| Whether a change of end use or end user concerns "technology" or "software", involves no "foreign person", and results in a release to a foreign or prohibited person | § 734.18(a)(3) | facts about the parties; § 772.1 definition |
| For "technology" or "software" sent, taken or made available (`Protection`): whether it is unclassified, is never unencrypted between originator and recipient, has its means of decryption given to a third party, and is secured by FIPS 140-2 modules with the NIST procedures or by equally effective means; and the countries where it is intentionally stored | § 734.18(a)(5), (b) | technical judgments; "intentionally" is a judgment |
| The transfer of the "technology" or "software" that a transfer of access information is compared with (`comparable_transfer`), and whether there is "knowledge" that it would result in an unauthorized release | § 734.19(a) | "knowledge" |
| The classification of the software or hardware a software key is for, and whether the key allows use, renews a license or unlocks dormant functionality | § 734.19(b) | classification; a fact about the key |
| For a release abroad, the facts of § 734.20 (`deemed_reexport_facts`), or that they are not given: whether the releasing entity is outside the United States and authorized to receive the "technology" or source code, and its "knowledge" that export to the person's country would be authorized | § 734.20(a), (b)(1), (c)(1) | "knowledge"; license requirements are not computed |
| The person's employment (employed for at least a year, or a contract employee and the conditions of (d)(2)(ii) and its note), whether it is bona fide, whether they are a proscribed person, and every country they are a national of | § 734.20(b), (c)(2), (d)(2) | judgments and facts about the person |
| Whether the release is entirely within the country named; the countries where the entity is located, conducts official business or operates; whether it has effective procedures to prevent diversion; which situation of (c)(5) applies, including screening for "substantive contacts" and what it found | § 734.20(b)(4), (c)(3) to (c)(5), (d)(1) | judgments and facts about the entity; the ITAR is not modelled |
| Whether the foreign-made item is a commodity, software or technology, and its total value | § 734.3(a)(3), § 734.4 | EAR99 has no product group to read it from; values follow supplement no. 2 to part 734 |
| Each piece of U.S.-origin content: classification, kind, value, and whether it is "controlled" | § 734.3(a)(3), § 734.4 | "controlled" depends on whether it would need a license to the destination (supplement no. 2 to part 734), which needs the Commerce Country Chart |
| For content: AT-only software, integrated circuit, memory circuit, and its License Exception ENC history | § 734.4(a)(1), (a)(8), (a)(9), (b), notes to (c)(1) and (d)(1) | CCL lookups and facts about how it was exported |
| For computers: whether APP exceeds the level in 4A003.b or 4A994.b, and whether the destination is Computer Tier 3 | § 734.4(a)(1) | technical judgment; "Computer Tier 3" is not modelled |
| Whether equipment is for advanced-node IC "development" or "production", and whether the first exporting country lists it | § 734.4(a)(3) | end use and a foreign control list |
| Whether the item is a "military commodity" | § 734.4(a)(5) | a judgment under § 772.1 |
| A Footnote 5 entity; "knowledge" of advanced-node logic or DRAM production | § 734.4(a)(9) | Entity List; "knowledge" |
| Whether the one-time report for commingled technology was filed | § 734.4(c)(3), (d)(3) | a fact |
| The destination as a row of the Commerce Country Chart: a territory, possession, dependency or department not on the chart is entered as its country | § 738.3(b) | whether a place is such a territory is a fact outside the chart |
| The item's Country Chart column identifiers (e.g. NS Column 2, AT Column 1), for its own ECCN paragraph | § 738.4(a)(2)(i) | read from the ECCN's "License Requirements" section; `Supp1_774_chart_columns` suggests an answer |
| Whether the ECCN's "License Requirements" section refers to another provision of the EAR; at the top level, to one other than § 742.4(a) or § 742.6(a) | § 738.4(a)(1), (a)(2)(ii)(B) | a CCL lookup; `Supp1_774_chart_columns` suggests an answer for each of the two |
| Whether the export or reexport is a deemed one (`deemed`) | §§ 742.4(a), 742.6(a) | computed by `S734_13.ActivityDefinitions`, not connected yet |
| Whether the item is in the list of ECCNs in footnote 10 to the chart (firearms to Australia and the United Kingdom) | supp. no. 1 to part 738, footnote 10 | some entries turn on facts the classification does not carry |
| The License Exception provision relied on: its section of Part 740 and paragraph path (e.g. § 740.9(a)(4)) | § 740.2(a) | which exception and paragraph to use is the user's choice; their terms are not modelled |
| Whether the user's authorization to use License Exceptions has been suspended or revoked (`authorization_suspended_or_revoked`) | § 740.2(a)(1) | a fact |
| Whether the item is one "primarily useful for surreptitious interception" controlled under the listed ECCNs (`interception_item`), or the "technology" the second sentence names (`interception_technology`) | § 740.2(a)(3) | the list nests "for" qualifiers; classification |
| Whether the item is consigned to and for the official use of a U.S. Government agency (`consigned_to_usg_official_use`) | § 740.2(a)(3) | a fact |
| Whether the item is subject to the license requirements of § 742.7 (`subject_to_742_7`) | § 740.2(a)(4) | § 742.7 is not modelled |
| Whether an MT-controlled item goes as part of a spacecraft, manned aircraft, land vehicle or marine vehicle, or in quantities appropriate for replacement parts (`mt_part_of_vehicle_or_replacement_quantities`) | § 740.2(a)(5)(ii) | a fact about the transaction |
| Whether a 2A001 or 2A101 commodity goes as a one-for-one replacement for equipment previously legally exported (`mt_one_for_one_replacement`) | § 740.2(a)(5)(ii) | a fact |
| Whether a license is required based on the limited sanctions on Russia or Belarus (`license_required_by_limited_sanction`), and whether Part 746 lists the License Exception for the destination (`listed_in_part_746`) | § 740.2(a)(6) | Part 746 is not modelled |
| Whether 6E001 or 6E002 "technology" is technology that (a)(7)(i) or (ii) describes (`infrared_or_image_intensifier_technology`) | § 740.2(a)(7) | a technical judgment |
| Whether 3D or 3E software or technology is "associated" with the listed 3B items (`associated_3d_3e_software_or_technology`) | § 740.2(a)(9)(i) | a judgment |
| Whether the item is (a)(9)(ii)(A)'s associated software and technology, or is listed in (B) (`a9_ii_other_listed_item`) | § 740.2(a)(9)(ii) | classification and "for" qualifiers |
| Headquarters countries of the entity the item goes to and of its ultimate parent (`recipient_headquarters`) | § 740.2(a)(9)(ii) | a fact about the parties |
| For § 742.4(a): the item's Country Chart columns; whether its NS entry references § 742.4(a)(5); whether a 6A003.b.4.b camera has 111,000 or fewer elements and a frame rate of 60 Hz or less; whether a camera goes under a § 742.6(a)(2)(iii) or (v) authorization | § 742.4(a)(1) to (a)(3), (a)(5)(i) | Part 774 and § 742.6 are not modelled; `Supp1_774_section_references` suggests an answer for the references |
| Where the reexporting entity is located (`entity_location`; looked up in supplement no. 4 to part 742); whether that country has equivalent controls; where the entity and its ultimate parent are headquartered | § 742.4(a)(4)(ii); through it, § 734.4(a)(8) | facts about the entity, and "located" is not defined; equivalence is a judgment |
| For a deemed export or reexport: whether the person was already employed as of September 6, 2024; whether they are a prohibited person under Part 744; whether the "software" or "technology" is for the items (B)(1) names | § 742.4(a)(5)(ii) | facts about the person; Part 744 is not modelled; classification |
| For § 742.6(a): the item's Country Chart columns; for a 6A003.b.4.b camera, whether its frame rate is over 60 Hz, whether it has over 111,000 elements, whether it is to be embedded in a civil product, and whether it is fully packaged as a consumer-ready civil product | § 742.6(a)(1), (a)(2), (a)(4) | Part 774 is not modelled; facts about the item and its use |
| Whether the export or reexport is authorized by the terms of a BIS license described in (iii) or (v) (`authorized_under_a_2_iii`, `authorized_under_a_2_v`) | § 742.6(a)(2)(iii), (v) | depends on the license, and on whether the recipient is a "civil end-user" or an "authorized company" |
| Whether a 0A919 item is reexported as part of a military deployment, and by a unit of which government (`military_deployment`; looked up in Country Group A:1) | § 742.6(a)(3) | facts about the reexport |
| For § 742.6(a)(6)(i)(A): the same facts about the ground of jurisdiction and the reexporting entity as for § 742.4(a)(4)(ii) | § 742.6(a)(6)(i)(A)(2) | as for § 742.4(a)(4)(ii) |
| What "software" or "technology" is for (`for_items`) | §§ 738.3(a)(1), 742.6(a)(6)(i)(B), (ii), (iii)(A), (a)(10)(ii)(B) | classification |
| Where an export from abroad originates (`exported_from`); where the developer of the "technology" and its ultimate parent are headquartered; whether the "technology" is the direct product of "software" subject to the EAR; whether it is for the "production" of the listed commodities | § 742.6(a)(6)(ii) | facts about the transaction and the developer; "direct product" lineage |
| Where the ultimate consignee, the end users and their ultimate parents are headquartered; whether the § 743.10 reporting requirements are followed | § 742.6(a)(6)(iii)(A)(1), Note 1 | facts about the parties; the reports are due after the transaction |
| Whether the ultimate consignee and all end users are approved in supplement no. 8 to part 740 (`consignee_and_all_end_users_approved_in_uae`) | § 742.6(a)(6)(iii)(A)(2) | a list of entities, not modelled; some approvals expire |
| Whether a .y item is for use in, with, or for the International Space Station | § 742.6(a)(7) | a fact about the use |
| Whether the ECCN's RS entry references § 742.6(a)(10) or (a)(15) for the item; for a deemed export or reexport, the facts about the person listed for § 742.4(a)(5)(ii)(A) | § 742.6(a)(10), (a)(15) | Part 774 and Part 744 are not modelled; facts about the person; `Supp1_774_section_references` suggests an answer for the references |
| Whether the item goes to an entity with a Footnote 5 designation | § 742.6(a)(11) | Entity List |
| Whether the commodity is subject to the license requirements of § 742.11 (`subject_to_742_11`) | § 740.2(a)(10) | § 742.11 is not modelled |
| The countries the item is shipped from (`shipped_from`; none for an export from the United States) and manufactured in (`manufactured_in`) | § 740.2(a)(12), (a)(20) | facts about the transaction and the item's history |
| Whether supplement no. 5 to part 774 identifies the exception relied on for the item's 0Y521 entry (`item_specific_0y521_exception`) | § 740.2(a)(14) | Part 774 is not modelled |
| The value of "600 Series Major Defense Equipment" (§ 772.1) in the contract the items are sold under (`contract_600_series_mde_value`), and whether the export is to U.S. Government end users (`usg_end_user`) | § 740.2(a)(15), (a)(16) | applying the definition is a judgment; facts about the contract and end user |
| Whether a party to the transaction (§ 748.5) is on the Unverified List (`party_on_unverified_list`) | § 740.2(a)(17) | a list lookup; who is a party is a judgment |
| Whether the exporter or reexporter to Hong Kong has a Hong Kong import license or a written statement that none is required (`hk_import_license_or_statement`); the same for a Hong Kong export license when reexporting from Hong Kong (`hk_export_license_or_statement`) | § 740.2(a)(19), (a)(20) | facts |
| Whether a USML Category I(h)(2) "(foreign) defense article" is incorporated, or known to be going to be, into the firearm (`usml_i_h_2_defense_article`) | § 740.2(a)(21) | ITAR jurisdiction and "knowledge" |
| Whether the item is eligible for § 740.24 (`eligible_for_740_24`) | § 740.2(a)(22) | § 740.24 is not modelled |
| The value of the semi-automatic firearms or shotguns in the contract or export (`firearms_value`); whether they go to personnel and agencies of the U.S. Government (`to_usg_personnel_or_agencies`) or are for official use by an agency of NATO (`nato_agency_official_use`) | § 740.2(a)(23) | facts about the transaction |
| Whether the ultimate consignee and every end user in the UAE are approved for STA in supplement no. 8 to part 740 (`uae_parties_approved_for_sta`) | § 740.2(a)(26) | a list lookup, not modelled |
| Whether 3E001 or 6E001 "technology" is for the commodities (a)(27) lists (`a27_technology_for_listed_commodities`) | § 740.2(a)(27) | "for" qualifiers; classification |
| Whether the item is subject to the exclusive export control jurisdiction of another U.S. Government agency (`exclusive_jurisdiction_of_other_agency`) | § 740.2, note to (a) | the jurisdiction question |
| Whether BIS has informed the exporter that a notice must be submitted before using any License Exception, and none has been (`bis_notice_required_not_submitted`) | § 740.2(c) | a fact |
| The LVS value in the ECCN entry's "LVS" paragraph, or none (`lvs`) | § 740.3(a), (b), (d) | a CCL lookup; Part 774 is not modelled |
| For the commodities in the order under the ECCN entry: actual selling price (`selling_price`), shipping charges (`shipping_charges`), current U.S. market price to the same type of purchaser (`market_price`) | § 740.3(c)(2) | facts; what to leave out of the prices is the user's call |
| Whether there is an "order" with its kinds, quantities and selling prices finalized (`order_terms_finalized`) | § 740.3(c)(1) | a fact and a judgment |
| Whether the order was split, misrepresented as several orders, or structured to meet the LVS value (`order_split_or_structured`), or LVS is used to evade license requirements by another device (`evasion`) | § 740.3(d)(1)(ii), (iii), (d)(4) | a judgment about intent |
| Total value of exports this calendar year of commodities under the ECCN to the same ultimate or intermediate consignee, this shipment included (`annual_value_to_consignee`) | § 740.3(d)(2) | facts about past exports |
| Whether a 5A002 item is a component or spare part controlled for "EI" reasons (`ei_component_or_spare_part`), and whether it is destined to support a commodity previously authorized (`supports_previously_authorized_commodity`) | § 740.3(d)(5) | a CCL lookup and a fact |
| Whether the ECCN entry is identified by "GBS-Yes" on the CCL (`gbs_yes`) | § 740.4 | a CCL lookup; Part 774 is not modelled |
| The country the item is reexported or exported from abroad from (`shipped_from`), or that it is not stated | § 746.8(a)(12)(iii) | a fact: where the shipment leaves from, not where the item was made |
| Which civil end user of (A) to (F), if any, the item is for (`civil_end_user`) | § 746.8(a)(12)(ii) | who owns or is headquartered where, and what is a "civil" end user, are judgments |
| Whether a 5A992.c or 5D992.c item has been 'classified in accordance with § 740.17' (`classified_in_accordance_with_740_17`) | § 746.8(a)(12)(ii) | a fact; § 740.17 is not modelled |

The Country Groups (Supp. 1 to Part 740), the Commerce Country Chart
(Supp. 1 to Part 738) and the lists in Supp. 4 to Part 742 and Supp. 3 to Part 746 are not inputs. They are generated
from the pinned eCFR text. The Country Group generator also adds destinations that a
modelled rule names but the tables do not: the temporarily occupied Crimea
region of Ukraine, for § 734.9(f); the so-called Donetsk People's Republic
(DNR) and Luhansk People's Republic (LNR) regions of Ukraine, for
§ 740.2(a)(6); and Hong Kong, for § 740.2(a)(12), (a)(13), (a)(19) and
(a)(20). They are in no group, except that Crimea takes Ukraine's Country
Group A and B designations (footnote 4 to the A table).

## Questions for legal review

Each point below is a reading the code takes where the text is unclear, or a
place where the text looks inconsistent. Each one is also recorded in
`drafting_notes` in the Part's `sync.toml`, next to the paragraph it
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
25. The temporarily occupied Crimea region of Ukraine is in no Country Group
    D or E, so the generator adds it to the `Country` enumeration by
    hand-kept list. (Since question 61 it takes Ukraine's Country Group A
    designations, which § 734.9(f) does not use.)
    The rest of Ukraine does not count. Whether a known destination of
    "Ukraine" without more is enough is left to the user's knowledge input.
26. The incorporation limb of (f)(2) says the "part", "component" or
    "equipment" is "produced in or destined to" the named places, where
    (j)(2)(ii) says "located in or destined to". So a part merely located in
    Russia (produced elsewhere, not destined there) does not count under
    (f). Encoded literally. The text also has a typo: `or” development”`.
27. (f) has no end-user test. The military end-user rule for Russia and
    Belarus is (g); an item can meet both. The license requirement and its
    exclusions are in § 746.8(a)(2) and (a)(12) (questions 157 to 163); the
    license exceptions, in § 746.8(c), are not modelled.

§ 734.3, items subject to the EAR
28. (a)(4) and (a)(5) name the "direct product" and plant prongs of § 734.9,
    but not its third prong (an item that "contains" a commodity made by a
    listed plant, used by § 734.9(e)(3) and (k)). Read as: "as described in
    § 734.9" takes in all of § 734.9.
29. (b)(1)(v) lists PTO-regulated patent-application technology among items
    not subject to the EAR, yet itself says such technology "is subject to the
    EAR" and that exports not approved under PTO regulations must comply with
    the EAR. Read as excluding only exports approved under 37 CFR part 5.
30. The note to (b)(2) and (b)(3) says encryption source code in electronic
    form "remains subject to the EAR (see § 734.17)", which sits uneasily with
    the exclusion of published § 742.15(b) source code. The model does not
    test the medium; only the third sentence (public 5D002 object code) is
    encoded.
31. Only "controlled" U.S.-origin content counts, and what is controlled
    depends on the destination (supplement no. 2 to part 734). That is a user
    input, and most de minimis outcomes turn on it.

§ 734.4, de minimis U.S. content
32. (a)(8) says "related to the SME FDP rule" and (a)(9) "for items related to
    the Footnote 5 FDP rule". Both are read as labels, not as conditions that
    the item fall under § 734.9(k) or (e)(3).
33. (a)(1) refers to "Computer Tier 3 destinations", which the modelled text
    does not define, and to APP levels in 4A003.b and 4A994.b, not checked
    against Part 774. All are inputs.
34. (a)(3) sets no U.S.-content test of its own. It is reached only through
    § 734.3(a)(3), so equipment with no controlled U.S. content is not caught.
35. (a)(4)'s list "9E003.a.1 through a.6, a.8, .h, .i, and .l" is read as
    9E003.a.1 to a.6, a.8, h, i and l.
36. (a)(6) is read from the content's paragraph: content classified only to
    the entry (e.g. "9A515") is caught by neither (i) nor (ii).
37. (b)(2) (5A992, 5D992, 5E992.b) is read as content with no requirement
    beyond the de minimis levels.
38. (c) says "Except as provided in paragraphs (a) and (b)(1)(iii)"; read as
    pointing at the E:1/E:2 limit in (b)(1)(iii), which the model applies.
    Neither (c) nor (d) is checked against whether the transaction is in fact
    a reexport.
39. Note (3) to (c)(1) and (d)(1) (software that is not AT-only or EAR99) is
    read as limiting what the exclusion covers: the commodity can still be
    excluded, the software must be assessed on its own, and its value still
    counts. The opposite reading would make more items subject to the EAR.
40. (c)(3) and (d)(3): the exclusion for commingled technology is applied only
    once the one-time report has been filed.

§§ 738.3 and 738.4 and the Commerce Country Chart
41. § 738.4(a)(1) says that where an ECCN's "License Requirements" section
    refers to a specific section of the EAR, "this section would not apply".
    Read as covering only the requirements stated by reference, not as
    setting the chart aside for the column identifiers the same ECCN also
    lists (3A090, for example, lists NS, RS and AT columns and refers to
    § 742.6(a)(6)). The opposite reading would let a reference displace the
    chart.
42. A destination not on the chart takes its country's row under § 738.3(b);
    the user makes that call. Hong Kong is not a row of the chart. Whether it
    is entered as China under § 738.3(b), or is treated as China by some other
    provision, is left to the user (see also question 18).
43. Footnote 8 is attached to Pakistan, but its text is word for word that of
    footnote 9 (attached to Ukraine): additional license requirements for the
    Crimea, DNR and LNR regions of Ukraine under § 746.6. It reads like a
    drafting error. The model only returns the footnote number to the user.
44. Footnote 7 (India) is read as applying only when RS Column 2 is among the
    item's column identifiers ("for RS column 2 reasons") and the item is
    classified under 6A003.b.4.b or 9A515.e or a paragraph below them.
45. Footnote 10 (Australia, United Kingdom) names no reason for control. It is
    applied as a license requirement of its own, whatever the item's columns.
    Whether the item is in its list is an input.

§ 736.1, introduction
46. The introductory text says exports must be cleared "through the U.S.
    Customs Service", a name that has been stale since 2003 (now U.S. Customs
    and Border Protection). Export clearance (Part 758) is not modelled, so
    this changes nothing in the code.

§ 736.2, General Prohibitions One to Three
47. Note 1 to § 736.2(a)(1) says supplements no. 2, 4 and 6 to part 746 are
    used for Russia and Belarus "under §§ 746.5 and 746.10". Both sections are
    "[Reserved]" in the snapshot; the rules are now in § 746.8. Read as an
    out-of-date cross-reference. The note sets no test the model codes.
48. GP 2 says "reexport or export from abroad" and GP 3 "export from abroad,
    reexport, or transfer (in-country)". "Export from abroad" is not defined;
    § 734.14(a)(1) makes any shipment "from one foreign country to another
    foreign country" a reexport. The model has no separate value for it: the
    user enters it as a reexport. GP 1 names only an export (from the United
    States) and a reexport of a U.S.-origin item, so a transfer (in-country)
    of a U.S.-origin item is not reached by GP 1.
49. GP 1 is read through the Country Chart. Where the chart marks no "X" but
    the ECCN refers to another provision, the row has no cells (Cuba, Iran,
    North Korea), the destination is not on the chart, or the row carries a
    footnote the model does not code (footnotes 1, 6, 8 and 9, which
    point to Part 746), GP 1 is *not modelled*. Footnotes 2, 3 and 4 point to
    §§ 742.4(a) and 742.6(a), which GP 1 now reads too (questions 136 to 141).
50. GP 2 (b)(2)(i) is a complete sentence: the foreign-made item must
    "require a license according to any of the provisions in the EAR" and
    incorporate more than a de minimis amount of controlled U.S. content.
    (A) to (C) follow it with no words joining them to it (GP 1 has "if each
    of the following is true"), and (B) and (C) narrow the license test to the
    Country Chart. The model returns *applies* when above de minimis and the
    chart marks an "X" for the item's own ECCN (both readings agree), and
    *not modelled* when above de minimis and the chart does not (under (A) to
    (C) GP 2 would not apply; under (i) other provisions could still require a
    license). "Foreign-made" is read as "not of U.S. origin".
51. GP 3 (b)(3)(i) requires that the item be "subject to a license
    requirement in part 736, 742, 744, 746, or 764". The list names Part 736
    itself, and does not name Part 738, the Country Chart. The model does not
    treat an "X" on the chart by itself as a Part 742 requirement. For the NS
    and RS columns it reads §§ 742.4(a) and 742.6(a) instead (question 142).
52. An item that is subject to the EAR only under the note to § 734.3(a)(4)
    (foreign items made from U.S. encryption items exported under License
    Exception ENC, § 740.17(a)) is reached by none of GP 1 to 3 as written:
    it is not of U.S. origin (GP 1), the note is not de minimis (GP 2), and
    it is not subject to the EAR "pursuant to § 734.9" (GP 3). Encoded
    literally: GP 1 to 3 do not apply to it. § 740.17 is not modelled.

§§ 740.1 and 740.2, restrictions on License Exceptions
53. § 740.1(a) says Part 740 exceptions overcome General Prohibitions One,
    Two, Three and Eight; § 736.2(b) names only GP 1 to 3 as ones a License
    Exception can overcome. The model follows § 740.1(a) (GP 8's own text
    also contemplates exceptions).
54. § 740.2(a)(2) is circular as written: an export subject to a general
    prohibition that "is not eligible for a License Exception". Not coded;
    it needs GP 4 to 10 and each exception's own terms.
55. (a)(3)'s first sentence is read as one test: an item "primarily useful
    for surreptitious interception" and controlled under the listed ECCNs.
    It is an input, because the list nests "for" qualifiers. The proviso for
    items consigned to a U.S. Government agency is read as covering the
    first sentence only, not the second (5E001.a technology, 5E980).
56. (a)(4)(i) points to the § 772.1 listing of NATO members, which omits
    Finland, Sweden, Montenegro and North Macedonia. Encoded literally, so
    (a)(4) bars License Exceptions to those four.
57. (a)(5): "controlled for MT reasons" is read as MT Column 1 being among
    the item's Country Chart column identifiers. (a)(5)(i)'s "to export" is
    read as covering reexports and transfers (in-country) too, because the
    condition sentence names no activity.
58. (a)(6): the first limb ("the export or reexport ... to a sanctioned
    destination") is read as not catching transfers (in-country). The second
    limb (a license required by the limited sanctions on Russia or Belarus)
    names no activity and is read as catching all three. The DNR and LNR
    regions of Ukraine are added as destinations in no Country Group.
59. (a)(11): a 0A919 classification is read as a "military commodity
    subject to ECCN 0A919".
60. Hong Kong is named in (a)(12), (a)(13), (a)(19) and (a)(20), but it has no
    row in the pinned Country Group tables or Commerce Country Chart (since
    2020 BIS has not treated it apart from China; that rule is not in the
    pinned text). Decided with the maintainer: Hong Kong is its own
    destination, in no group. A user who enters Hong Kong gets no chart row
    (GP 1 *not modelled*) and is not in Country Group D:5 for § 734.9.
61. Footnote 4 to the Country Group A table says Ukraine's designations
    "also apply to the Crimea region of Ukraine", for the supplement and any
    EAR provision that references the Country Groups. Decided with the
    maintainer: the generator applies it, so Crimea is in A:2, A:3 and A:4.
    No modelled provision uses those groups yet.
62. (a)(12)(i) and (ii) except items "destined to, or in, Country Group
    D:5", read from the destination ("in" for a transfer (in-country)). So an
    item shipped from or manufactured in D:5 and going elsewhere gets neither
    exception, and an item to Hong Kong gets neither, because (i) and (ii)
    name only D:5.
63. (a)(13)'s third sentence ("Only the following license exceptions may be
    used to export '600 series' items to destinations other than ... D:5 or
    Hong Kong") is read literally, as exports only. Decided with the
    maintainer. This differs from question 57, where (a)(5)(i)'s "to export"
    is read as covering all three activities because its condition sentence
    names none.
64. (a)(15) and (a)(16) say "exports of": reexports and transfers
    (in-country) are not caught. The exception needs both an export to "U.S.
    Government end users" (an input) and § 740.11(b). "$14,000,000 or more"
    and "$25,000,000 or more" are read as at least those amounts.
65. (a)(19) and (a)(20): "controlled on the CCL for NS, MT, NP Column 1, or
    CB reasons" is read from the item's Country Chart column identifiers (NS 1
    or 2, MT 1, NP 1, CB 1 to 3). (a)(19) catches an export or reexport whose
    destination is Hong Kong, not a transfer (in-country) within it; (a)(20)
    catches a reexport shipped from Hong Kong.
66. (a)(22): "is eligible for § 740.24" is an input. "License Exception IEC
    is available as specified in § 740.24" is read as permitting any
    paragraph of § 740.24.
67. (a)(23): "semi-automatic firearms or shotguns controlled under ECCNs
    0A506, 0A507, or 0A508" is read as any item in those entries; the user
    enters the value of such items. The third exception ("where a license
    exception would otherwise be available ... to a destination specified in
    Country Groups A:5 or A:6 ... except Mexico, South Africa, or Turkey") is
    read from the destination; whether the exception would otherwise be
    available is its own terms, not modelled. "Turkey" is the table's
    Türkiye.
68. (c)'s second sentence (BIS may require a notice "before using any License
    Exception") is coded as a restriction: none may be used until the notice
    is submitted. Its first sentence, and (b), feed the (a)(1) input
    (suspended or revoked). The note to paragraph (a) (exclusive jurisdiction
    of another agency) is coded as an input that bars every exception,
    although § 734.3(b)(1) already takes such items outside the EAR; this
    scope is not connected to § 734.3.

§§ 738.1 and 738.2, the structure of the CCL
69. § 738.2(d)(1) says the "second and third digits" of an ECCN identify the
    type of controls, while Table 1 gives ranges of the "Last 3 digits". The
    model reads Table 1 as ranges of the three-digit entry number, as the
    table gives them. Table 1 has no row for 400 to 499 or 700 to 899; the
    model returns "no row" there. The rows are not used to decide an item's
    Reasons for Control, which (d)(1)(i) says are not mutually exclusive.
70. § 738.2(d)(1)(ii) gives two patterns "for example": "99" as the second
    and third digits (unilateral) and "2" then "9" (unilateral, nuclear
    nonproliferation). The model codes only those two (entry numbers 990 to
    999, and 290 to 299). It does not say whether other numbers, such as
    980 to 989, are also unilateral.

§ 734.9(a), definitions and is-informed authority
71. § 734.9(a)(3) lets BIS inform persons that foreign-produced items are
    subject to the EAR "pursuant to § 734.9". Decided with the maintainer: it
    is read as a ground of its own (`IsInformed`), on the user's input, that
    makes the item subject to the EAR under § 734.9 whether or not (b) to
    (k) reach it, for items located outside the United States. So GP 3 is
    *not modelled* for such an item, and § 734.3(a)(4)/(a)(5) treat it as
    caught by § 734.9. The license requirements a notice may state are not
    modelled. (GP 3 now *applies* to such an item if § 742.4(a) or § 742.6(a)
    requires a license; see question 142.)

§ 742.1, what Part 742 covers
72. § 742.1(b)(1) lists the ECCNs with Short Supply controls ("These ECCNs
    are: ..."). The model reads the list as given; the CCL is not pinned, so
    whether other entries carry "SS" controls is not checked. The
    parenthetical to 1C984 ("except when commingled with natural gas ...")
    is read as describing the entry, so any 1C984 item points to Part 754.
73. § 742.1(c) says Part 742 does not cover exports and reexports to
    "embargoed destinations (Cuba and Iran)". § 740.2(a)(6) names more
    "sanctioned destinations" (North Korea and the Crimea, DNR and LNR
    regions of Ukraine). The model follows § 742.1(c) literally: only Cuba
    and Iran get the Part 746 pointer under (c); North Korea gets one under
    (d).

§§ 734.7, 734.8 and 734.10, published, fundamental research, patents
74. § 734.7(a) says unclassified "technology" or "software" is "published"
    when made available to the public without restriction "such as through"
    (a)(1) to (a)(5). The model reads the list as examples: whether the item
    was made available without restriction is one input, and (a)(5)
    (submission to co-authors, researchers or conference organizers with
    the intent to publish) is a route of its own. Neither § 734.7 nor
    § 734.8 nor § 734.10(a) is limited in the model to items that are
    "technology" or "software"; the user is trusted on that.
75. § 734.7(b), read literally, keeps published 5D002 *source code* subject
    to the EAR even when it meets § 742.15(b); only the object code gets out.
    The note to § 734.3(b)(2) and (b)(3) excludes the object code too, and
    says nothing about the source code (see question 30). The model follows
    (b) literally. The object-code judgment is the same input as the note's
    (`PublicEncryptionObjectCode`).
76. § 734.7(c) names "software" or "technology" for the production of a
    firearm "controlled under ECCNs 0A501, 0A506, 0A507, or 0A509". The
    model reads the ECCNs as the firearm's, so (c) is one input and is not
    read from the item's own classification (for example 0D501 or 0E501).
77. § 734.8(c) defines fundamental research as research for which "the
    researchers have not accepted restrictions for proprietary or national
    security reasons", while Note 3 to § 734.8(b) says research under
    government-imposed national security controls "qualifies" once the
    controls are satisfied and the researchers are free to publish. The
    model leaves "arises during or results from fundamental research" as
    one input and does not code the definition's parts, so it takes no
    side; the user applies both.
78. § 734.3(b)(3)(iv)'s proviso "unless covered by an invention secrecy
    order" is applied only to patents and open applications
    (§ 734.10(a)(1)), the clause it sits in. The applications in
    § 734.10(a)(2) to (a)(4) are excluded whatever the secrecy order input
    says.
79. § 734.10(b)(1)(iv): "technology classified under ECCN 9E515.a, .b, or
    .f (limited to technology for 9A515.a.4)". The model reads the
    parenthetical as limiting all three paragraphs, not only .f. That is the
    narrower reading of the exclusion.
80. Footnote 4 to the Country Group A table says that "the designations for
    Ukraine also apply to the Crimea region of Ukraine" for the whole
    supplement, so the model puts Crimea in Country Group B too. § 740.4
    excepts "Ukraine" from GBS; the model reads that literally, as not
    excepting Crimea. The same footnote says no License Exceptions other
    than those § 746.6(c) lists are available for Crimea, and § 740.2(a)(6)
    bars them unless Part 746 lists them, so LVS and GBS to Crimea are still
    not available unless the user says Part 746 lists them.
81. § 740.3(d)(2) is headed "Restriction on annual value of LVS orders", but
    its text limits "the total value of exports per calendar year to the
    same ultimate or intermediate consignee of commodities classified under
    a single ECCN". The model reads the text: all exports under that ECCN to
    the consignee count, not only those made under LVS. The input
    `annual_value_to_consignee` is described that way.
82. § 740.4 requires that "the Commerce Country Chart ... indicates a license
    requirement to the ultimate destination for national security reasons
    only". The model reads the chart's marked columns and the two footnotes
    it codes (7: RS Column 2; 10: firearms), and requires every ground to be
    NS Column 1 or 2. Footnotes the model does not code, and other
    provisions the ECCN's "License Requirements" section refers to, are not
    read as reasons the chart indicates. A requirement on another ground
    found there would make GBS unavailable, and the model would not see it.
83. Country Group B is a list of names that are spelled differently from the
    other Country Group tables and the Commerce Country Chart ("The
    Bahamas", "Saint Lucia", "Sao Tome & Principe", "Seychelles"). The
    generator maps them to the chart's rows (`B_ALIASES`), including the
    list's own typo "Cote d'lvoire" (a lower-case L) as Cote d'Ivoire. The
    so-called DNR and LNR regions of Ukraine are in no Country Group, so
    they are not in Group B although Ukraine is; § 740.2(a)(6) bars LVS and
    GBS there in any case.
84. § 740.3(c)(2): net value is "the actual selling price ... less shipping
    charges, or the current market price ..., whichever is the larger". The
    model reads "less shipping charges" as qualifying the selling price
    only, and compares the result with the market price.
85. §§ 734.13(b) and 734.14(b) make a deemed export or reexport go to the
    foreign person's "most recent country of citizenship or permanent
    residency". The user enters that one country (`recipient_country`); the
    model does not choose among several. § 734.14(a)(2) asks whether the
    person is "of a country other than the foreign country where the release
    or transfer takes place"; the model reads "of a country" as the same
    country, so a release abroad to a foreign person whose most recent
    country is the country of release is not a deemed reexport, whatever
    their other citizenships.
86. §§ 734.13(a)(3)(i) and 734.14(a)(3)(i) describe spacecraft "not eligible
    for export [reexport] under License Exception STA (i.e., spacecraft that
    provide space-based logistics, assembly or servicing of any
    spacecraft)". The model reads the "i.e." as the definition, takes it as
    an input, and does not consult § 740.20. "To a person in or a national
    of any other country" is read, for an export, as any country other than
    the United States, and for a reexport, as any country other than the one
    the transferor is in.
87. §§ 734.13(c) and 734.14(c): an item that "will transit through a country
    or countries to a destination identified in the EAR" counts as going to
    that destination. The model takes the final destination as the
    destination and does not use the transit countries, reading "a
    destination identified in the EAR" as any destination.
88. § 734.13(a) defines export "[e]xcept as set forth in § 734.17", and
    § 734.17(a) says the export of encryption source code and object code
    "means" two things, neither of them a release to a foreign person in the
    United States. Is such a release of encryption source code still a deemed
    export under § 734.13(a)(2)? Read literally, no. But § 740.17 excludes
    from License Exception ENC the "release of source code or technology to
    any national of" an E:1 or E:2 country, and § 740.17(f) speaks of "deemed
    exports", though both could be about technology or releases abroad. The
    model keeps it an export and returns § 734.17 as a section to check,
    because wrongly answering "no export" is the more harmful mistake.
89. § 734.17(a) does not say which encryption software it covers, while (b) is
    limited to "software" controlled for "EI" reasons under ECCN 5D002. The
    model applies (a)(2), transfers to an embassy or affiliate, to all
    encryption source code and object code, and (b)(2) only to 5D002 "EI"
    software. (b)(2) does not say where the "software" or the person making
    it available must be; the model reads it as about "software" in the
    United States, as an export starts there.
90. § 734.17(c): for products eligible under § 740.17(b)(2), precautions
    "shall include such measures as" (1) to (3). Is each measure required, or
    are they examples? The model requires all three, and also that the
    precautions be adequate under (b)(2).
91. § 734.17 names no destination for its exports. For a transfer in the
    United States to an embassy or affiliate, the model uses the country whose
    embassy or affiliate it is. For making software available abroad it gives
    no destination and says so (`destination_not_stated`).
92. § 734.17 makes no exception for § 734.18, though § 734.13(a) excepts both.
    The model applies § 734.18(a)(5) to the exports of § 734.17 too, because
    § 734.18(a) says without limit that its activities "are not exports", and
    applies it to software made available only in encrypted form, on the
    strength of (c). It does not apply (a)(5) to a change of end use or end
    user, which is not by itself "[s]ending, taking, or storing".
93. § 734.18(a)(5): (iv) asks whether the data is "[n]ot intentionally stored"
    in a D:5 country. The user lists where it is stored; when the final
    destination is a D:5 country, the model does not assume that the
    recipient's copy is stored there. In (iii), "or other equally or more
    effective cryptographic means" is read as an alternative to the FIPS
    140-2 modules and the NIST procedures together, not to the modules alone.
94. § 734.19(a) requires a "comparable authorization" for transferring access
    information only with "knowledge" that an unauthorized release would
    result, but § 734.15(b) requires one for any act causing a release
    "through use of 'access information'", with no such condition. The model
    applies the condition to (a) only and quotes § 734.15(b) without coding
    it. Note 1 to (a) counts object code as released "software"; the model
    reads it as widening the releases (a) looks at, so where releasing object
    code to a foreign person is not itself a deemed export or reexport, no
    comparable authorization applies.
95. § 734.19(b) classifies a software key "under the same ECCNs on the CCL" as
    the corresponding item. An EAR99 item has no ECCN; the model reads its key
    as EAR99. Note 2 takes keys that unlock dormant functionality out of (b)
    without saying how they are classified; the model gives no answer.
96. § 734.20(b)(4) and (c)(3) allow a release "within the United States", but
    § 734.20 only says what is not a deemed reexport, and a release in the
    United States is a deemed export (§ 734.13(a)(2)). The model does not let
    § 734.20 change a release in the United States, which leaves those words
    with little or no effect.
97. § 734.20(b)(3) requires "a national exclusively of a country in Country
    Group A:5". The model reads this as having no nationality outside A:5, so
    a national of two A:5 countries qualifies. It could also mean exactly one
    nationality, which would be stricter.
98. § 734.20(c)(5)(ii)(B) requires that the entity screen the employee for
    substantive contacts with D:5 countries, and says that an employee who has
    them "shall be presumed to raise a risk of diversion, unless BIS
    determines otherwise". It does not say that such an employee cannot
    qualify. The model treats the contacts as defeating (ii) unless BIS has
    determined otherwise; the other situations in (c)(5) stay available.
99. § 734.20(c) is headed "Release to other than Country Group A:5 nationals",
    but its text does not exclude them. The model follows the text, so an A:5
    national can qualify under (c) too.
100. § 734.20(b)(4) requires the release to take place within "any such
    country". The model reads this as any country in Country Group A:5, not
    only the country the employee is a national of.

§ 742.4(a), national security (NS) license requirements

101. § 742.4(a)(1) requires a license to "all destinations" but three, and
    (a)(2) to all but Country Group A:1. The model includes Cuba, Iran and
    North Korea, though they have no cells in the Country Chart and § 742.1(c)
    says that Part 742 "does not cover" the license requirements that apply to
    Cuba and Iran.
102. Liechtenstein is not in Country Group A:1, so § 742.4(a)(2) read alone
    requires a license for it, but the Country Chart has no "X" in NS Column 2
    and § 738.3(b) says to refer to Switzerland, which is in A:1. The model
    treats Liechtenstein as Switzerland.
103. § 742.4(a)(2) names no activity. The model reads it, like (a)(1), as
    covering exports and reexports but not transfers (in-country), which only
    (a)(4) names.
104. § 742.4(a)(3) also covers "cameras being exported or reexported pursuant
    to an authorization described in § 742.6(a)(2)(iii) or (v)". The heading
    is "6A003.b.4.b", but these words are not limited to it, and neither is
    the model. Such a camera can also fall under (a)(2); both are returned.
105. § 742.4(a)(4)(ii)(B) and (C) apply to items subject to the EAR under
    § 734.4(a)(8), which itself asks whether the item is excluded from the
    § 742.4(a)(4) requirement. The model breaks the circle in § 734.4(a)(8), by
    asking whether the item would be excluded if (a)(8) applied (question 152), and
    `S736_2` computes the ground from §§ 734.3, 734.4 and 734.9 (question 151). "Equivalent controls" in (C), which needs
    "the same license review policy", is also an input.
106. § 742.4(a)(5)(ii)(A) takes 3E905 "technology" for nationals of D:1 and D:5
    countries out of the exclusion and says to see General Order No. 6. That
    order may itself authorize some of these releases. The model returns the
    requirement and a flag to check the order (`general_order_6_to_check`).
107. § 742.4(a)(5)(ii)(B)(1) limits some ECCNs with "for ..." and takes that
    as an input. The words after 3D907 and 3E905 are read as describing the
    whole entry, as in the CCL headings, so those two need no such input.
108. § 742.4(a)(4) and (a)(5) turn on Macau and Country Groups D:1 and D:5, and
    do not name Hong Kong, which the model keeps in no group (question 60). Is
    Hong Kong to be treated as China here? The model does not decide: it
    answers as written and lists in `hong_kong_not_determined` what would also
    require a license if so. In § 734.4(a)(8), which asks about the same exclusion,
    an entity headquartered in Hong Kong is treated as headquartered in China.
    Otherwise an item could leave the EAR without a word on Hong Kong. The item then
    stays subject to the EAR, and the list shows the requirement. If the item is
    subject to the EAR in another way, see question 151(b). Decided with the
    maintainer.
109. § 742.4(a)(4)(ii)(B) turns on where the reexporting entity is "located",
    which is not defined. For a branch in one country of a company in another,
    is it the branch's country or the company's? The model does not decide: the
    user enters the location. It is a separate input from the headquarters.
110. Liechtenstein is not in supplement no. 4 to part 742, but Switzerland is,
    and § 738.3(b) says Liechtenstein "serves as one territory with Switzerland
    for purposes of the EAR". The model treats an entity located in
    Liechtenstein as located in Switzerland, as in question 102. Unlike there,
    this is about an entity's location and not a destination on the Country
    Chart, which is what § 738.3(b) is about. The reading removes a license
    requirement.

§ 742.6(a), regional stability (RS) license requirements

111. For a fully packaged consumer camera in 6A003.b.4.b with 111,000 or fewer
    elements and 60 Hz or less, § 742.6(a)(4)(ii) exempts Country Group A:1,
    which includes India. But (a)(4)(i) says a license "continues to be
    required" for 6A003.b.4.b items to India for RS Column 2 reasons, as does
    footnote 7 to the Country Chart. The model requires a license under (i).
    The other reading is that (ii), the special rule, displaces (i), which is
    headed "most RS Column 2 items"; but (ii) does not say so, while (a)(1)
    does say "rather than" where a special rule displaces it. Decided with the
    maintainer.
112. § 742.6(a)(1) leaves "transactions described in" (a)(2), (3) or (9) to those
    paragraphs. The model reads this as covering a transaction that such a
    paragraph describes and then exempts (an authorized camera, a military
    deployment), so it needs no license under (a)(1) either. Decided with the
    maintainer.
113. The model treats Liechtenstein as Switzerland under § 742.6(a)(4), as in
    question 102. It does not do so for the Country Group A:1 destinations of a
    license under (a)(2)(iii), where the reading would extend an authorization,
    nor for the governments in (a)(3).
114. § 742.6(a)(3) names only reexports of 0A919 items. The model reads an
    export of one as not "described in" (a)(3), so (a)(1) applies to it if RS
    Column 1 is among its columns, with no exemption for a deployment.
115. § 742.6(a)(2)(i), (a)(4) and (a)(9) name no activity. The model reads them
    as covering exports and reexports but not transfers (in-country), which
    only (a)(5) names, as in question 103.
116. The second group in § 742.6(a)(2)(ii), cameras "to be embedded in a civil
    product", has no limit on elements or frame rate, so it takes in every
    camera of (iv). The model reads both literally. Either authorization, (iii)
    for a camera under (ii) or (v) for one under (iv), then lifts all of (a)(2),
    even for an embedded camera over 60 Hz that (i) also describes.
117. § 742.6(a)(5) lists eight ECCNs "controlled for RS reasons on the CCL". The
    model reads these words as describing the whole of each entry, not as a
    further condition. The CCL's own wording ("RS applies to entire entry")
    supports this.
118. § 742.6(a)(6), (a)(10) and (a)(15) turn on Macau or Country Groups D:1, D:4
    and D:5, (a)(7) names China, and none names Hong Kong. The model answers as in question 108: as written, with
    `hong_kong_not_determined` listing what would also require a license if Hong
    Kong is to be treated as China. Decided with the maintainer.
119. § 742.6(a)(6)(i)(A)(1) requires a license for "exports, reexports, and
    transfers (in-country)", where § 742.4(a)(4)(i), for the same items, adds
    "exports from abroad". Its exclusions still speak of items "exported from
    abroad". The model enters an export from abroad as a reexport, so the
    requirement covers it. Is the omission meant to change anything?
120. § 742.6(a)(6) limits some ECCNs by what the "software" or "technology" is
    for, and does not say what happens when it is for several items. The model
    requires a license if any one of them is a listed item. Decided with the
    maintainer.
121. § 742.6(a)(6)(ii) excludes destinations in Country Groups A:5 and A:6.
    Liechtenstein is in neither, but Switzerland is in A:5, and the model treats
    Liechtenstein as Switzerland, as in questions 102 and 110. This removes a
    license requirement. Decided with the maintainer. Against it, § 742.6(a)(14)
    lists Liechtenstein and Switzerland separately, which suggests that the EAR
    does not always mean one by the other; that bears on questions 102, 110 and
    113 too.
122. § 742.6(a)(6)(ii) is "consistent with" § 734.9(h)(1)(i)(B)(1) and (h)(2)(ii).
    The model reads this as a pointer, so it does not also require that the
    "technology" be for a mask or an integrated circuit wafer or die, as (h)(2)(ii)
    does. The requirement reaches "any destination worldwide" but Country Groups
    A:5 and A:6. The United States is in neither, so read literally an export
    from China to the United States needs a license. The model cannot take the
    United States as a destination and gives no answer for one.
123. Note 1 to § 742.6(a)(6)(iii)(A)(1) lifts the requirement for "an ultimate
    consignee or end user" headquartered in the United States or with a parent
    there. The model reads "or" literally, so either party is enough: a shipment
    to a U.S.-owned consignee in Malaysia for an end user headquartered in China
    needs no license under (1). Paragraph (2) says "the ultimate consignee and
    all end users", so the difference may be deliberate, or the note may be meant
    to cover both parties. **This reading is permissive.** Decided with the
    maintainer. The note also depends on reports under § 743.10 that are due
    after the transaction; following them is an input.
124. § 742.6(a)(6)(iii)(A)(2) excludes destinations in Country Groups A:5 or A:6
    and then adds "or the United Arab Emirates", which is in A:5. The model reads
    the exclusion as limiting only the Country Groups, so the United Arab
    Emirates stays covered. The CCL's own wording supports this.
125. The exception in § 742.6(a)(6)(iii)(A)(2) for "approved entities in the United
    Arab Emirates" is applied only when the destination is the United Arab
    Emirates.
126. The CCL and § 742.6(a) disagree in places, and the model follows § 742.6(a).
    The CCL (as of 2026-12-15) controls 3A069 and 3E069 for RS
    to Macau and Country Group D:5, citing § 742.6(a)(12) and (a)(13), but (a)(12)
    is about Pakistan and (a)(13) is reserved. It controls 3A999 for RS to Iraq,
    but (a)(5) does not list 3A999. For these the model returns no requirement
    although the CCL states one. For 3E001 "technology" for 3A001.z and 3A090, the
    CCL names Country Groups D:1, D:4 and D:5 but not the United Arab Emirates or
    the five countries of (a)(6)(iii)(A)(1), which the text does.
127. § 742.6(a)(7) covers .y paragraphs of "a 9x515 or '600 series' ECCN". The CCL
    applies the same control, citing (a)(7), to 9A004.y, which is neither. The
    model follows the text and returns no requirement for 9A004.y.
128. § 742.6(a)(10) requires a license "to export or reexport", and (a)(15), which
    is otherwise alike, "to export, reexport, or transfer (in-country)". The model
    reads both literally, so (a)(10) does not cover a transfer (in-country).
129. General Order No. 6 (Supplement No. 1 to Part 736) authorizes some deemed
    exports and reexports that § 742.6(a)(10) and (a)(15) leave subject to a
    license: 3E905 "technology" for certain employees, and some quantum
    "software" and "technology". It is not modelled. The model returns the
    requirement and `general_order_6_to_check`. Under § 742.4 the same flag is
    returned for 3E905 only (question 106), though the order's quantum paragraph
    refers to § 742.4(a)(5) too.
130. § 742.6(a)(10)(ii)(B) excludes "software" and "technology" for named items and
    does not say what happens when it is for other items as well. The model gives
    the exclusion only if every item it is for is a named one. Under § 742.4(a)(5)
    the same point is left to the user's input (question 107). Decided with the
    maintainer.
131. § 742.6(a)(10)(ii)(B)(1) ends with "'technology' for quantum items in ECCNs
    4D906 or 4E906". 4D906 is "software". The model reads the words literally:
    4E906 is excluded and 4D906 is not. § 742.4(a)(5)(ii)(B)(1) names 4D906
    "software" expressly, so the same release needs a license for RS and not for
    NS reasons. This may be a drafting slip. Decided with the maintainer.
132. The "full exclusion" in § 742.6(a)(10)(ii)(B)(2) names 3D001, 3D002 and 3E001
    for equipment in 3B001.c.1.a and c.1.c. The CCL applies (a)(10) to 3D992 and
    3E992 for the same equipment. These are not named, so a deemed export of them
    needs a license under (a)(10), although (a)(6)(iv) excludes it from (a)(6).
133. § 742.6(a)(11) applies "when the item is not subject to the EAR pursuant to
    § 734.4(a)(9) or § 734.9(e)(3)". The model reads an item that is subject to the
    EAR on one of those grounds and on another as outside (a)(11) and left to
    § 744.11, which is not modelled. `S736_2` works out the ground itself, from
    §§ 734.3, 734.4 and 734.9. An item of U.S. origin is subject to the EAR for
    that reason and not on either ground.
134. § 742.6(a)(14) excepts "North Atlantic Treaty Organization (NATO) member
    states" without pointing to § 772.1. The model uses the § 772.1 listing, as in
    question 56, so 0A502.f items need a license to Finland, Sweden, Montenegro
    and North Macedonia, which are members that the listing omits. Decided with
    the maintainer.
135. § 740.2(a)(9)(ii) restricts License Exceptions for a destination "specified in
    § 742.6(a)(6)(iii)(A)". The model computes this from the countries that
    paragraph names. Hong Kong is not among them (question 60), so the restriction
    does not apply to it by destination, and unlike § 742.6 (question 118) the
    model does not flag this.

§§ 742.4(a) and 742.6(a) under General Prohibition One

136. GP 1 (ii) asks whether a license is required "as indicated on the Country
    Chart", and says that its scope is the item and destination "as that
    combination is reflected on the Country Chart". Many requirements of
    §§ 742.4(a) and 742.6(a), such as § 742.6(a)(6) for advanced computing items,
    are not on the chart. The model counts them under GP 1. For this: footnote 1
    to (ii) speaks of "selected controls that are not specified on the Country
    Chart", and § 740.1(a) describes GP 1 by what the ECCNs indicate. Against it:
    the words of (ii). Read literally, those requirements would fall under none
    of the ten prohibitions for an export from the United States. Decided with
    the maintainer.
137. The chart marks an "X" in an NS or RS column for some transactions that the
    text of § 742.4(a) or § 742.6(a) exempts, such as a camera authorized under
    § 742.6(a)(2)(iii) or a military deployment under (a)(3). For those columns
    the model follows the text, so GP 1 does not apply on that ground. **This
    reading is permissive**: § 738.4(a)(2)(ii)(A) says that an "X" means a license
    application "must be submitted" unless a License Exception applies. Decided
    with the maintainer.
138. For Cuba, Iran and North Korea the chart has no cells. The model returns that
    GP 1 applies when § 742.4(a) or § 742.6(a) requires a license, which rests on
    reading "all destinations" literally (question 101), and *not modelled*
    otherwise. § 742.1(c) says that Part 742 "does not cover" the requirements for
    Cuba and Iran, which points to GP 6 and Part 746 instead. Decided with the
    maintainer. The model treats a destination that is not on the chart (Hong
    Kong, Crimea, the DNR and LNR regions) in the same way.
    Two points for the review, from Part 746 as of 2026-12-18, which is not pinned
    or modelled. First, §§ 746.2(a), 746.4(a) and 746.7(a)(1)(i) themselves require
    a license for items controlled in an NS or RS column to Cuba, North Korea and
    Iran. So this reading probably does not change whether a license is needed, but
    which License Exceptions could apply: § 740.1(a) offers those of Part 740 for
    GP 1 and GP 3, while § 736.2(b)(6)(ii) allows for GP 6 only those that Part 746
    authorizes. Second, the answer may differ by country: § 742.1(c) names only Cuba
    and Iran, and § 746.4(a) says that "other provisions of the EAR, including parts
    742 and 744, also apply" to North Korea.
139. For the items that the CCL controls for RS reasons and § 742.6(a) does not
    (questions 126 and 127), GP 1 is *not modelled* instead of *does not apply*:
    3A069 and 3E069 to Macau and Country Group D:5, 3A999 to Iraq, and 9A004.y to
    China, Russia and Venezuela, with Hong Kong as China. The list is written by
    hand from the CCL as of 2026-12-15. The online check says when the CCL has been
    amended, but not whether these entries changed, and there may be other such items. Decided with the
    maintainer.
140. GP 1 does not name transfers (in-country), and GP 2 and GP 3 do not reach a
    U.S.-origin item. So a transfer within China of a U.S.-origin 3A090.a item,
    for which § 742.6(a)(6)(iii) requires a license, is under none of the three as
    written (see question 48). The model keeps to the text and returns the
    requirement separately, in `rs_requirements`. Decided with the maintainer. Is
    it meant to fall under another prohibition, or does § 742.6 apply of its own
    force?
141. § 738.3(a) says that some ECCNs "state their license requirements in full"
    instead of through the chart or another provision. § 738.3(a)(1) lists some that
    need a license to all destinations (such as 5A980), and GP 1 *applies* to those
    everywhere, though they are not on the chart (as in question 136). For 5D001 and
    5E001.a, one 5A001.f.1 item in `for_items` is enough (as in question 120). Other
    ECCNs that state a requirement in full are not modelled, so **GP 1 can wrongly
    be *does not apply* for them** unless the user also enters that the ECCN refers
    to another provision.

§§ 742.4(a) and 742.6(a) under General Prohibitions Two and Three

142. GP 3 asks whether the item is "subject to a license requirement in part 736,
    742, 744, 746, or 764". The model returns *applies* when § 742.4(a) or
    § 742.6(a) requires a license, whichever paragraph of § 734.9 caught the item,
    and for Cuba, Iran and North Korea too (as in question 138; § 742.1(c) points
    to Part 746 for Cuba and Iran, which GP 3 also names). Otherwise it returns
    *not modelled*, never *does not apply*, for an item § 734.9 catches. Because the
    list does not name Part 738, the ECCNs of § 738.3(a)(1), such as 5A980, are
    *not modelled* under GP 3, though GP 1 *applies* to them (question 141).
    Decided with the maintainer.
143. GP 2 (C) asks for a license requirement "as indicated on the Country Chart",
    and the model reads the chart alone there, for the NS and RS columns too. So GP 2
    *applies* to a foreign-made 0A919 item above de minimis that is reexported to
    Chad in a military deployment, though § 742.6(a)(3) exempts it, while GP 1
    follows the text of § 742.6(a) in such cases (question 137). And where
    § 742.4(a) or § 742.6(a) requires a license that the chart does not show, GP 2
    is *not modelled* (question 50). Should GP 2 read the two sections as GP 1 does?

§ 734.9(e), Entity List FDP rules
144. The last three sentences of the (e) introductory text extend the end-user
    scope to foreign entities owned 50 percent or more by listed entities. They
    are stayed until January 10, 2027 (90 FR 50857; 91 FR 70789), as the eCFR's
    effective date note says. The model quotes them and does not code them: only
    an entity that carries the footnote itself counts. **From that date the model
    can miss affiliates**, unless the stay is extended. Decided with the
    maintainer.
145. (e)(2) points to § 744.11(a)(2)(ii) for the requirements for footnote 4
    entities, which is "[Reserved]". They are in § 744.11(a)(2)(iv), which
    footnote 4 of the Entity List cites. Read as a stale cross-reference; it does
    not affect the answer.
146. (e)(3)(ii)(A) covers only a commodity that "will be incorporated into" a
    "part", "component" or "equipment". (e)(1)(ii)(A) and (e)(2)(ii)(A) add "or
    will be used in the 'production' or 'development' of" one. Encoded literally,
    so a tool known only to be used to make a footnote 5 entity's products is
    caught by (e)(3) only if (B), on parties, is met. Is that intended? Decided
    with the maintainer, for legal review.
147. (e)(3)(i)(A) leaves out 3D992 and 3E992, which (e)(3)(i)(B) lists, and limits
    3D901 to "for 3B903", which (B) does not. Encoded literally.
148. The items in (e)(3)(i) do not match two related lists. It excepts 3B001.g and
    .h, which § 734.4(a)(9) does not except. And § 744.11(a)(2)(v) requires a
    license for 3B611 items subject to the EAR under § 734.4(a)(9) or (e)(3), but
    (e)(3)(i) does not list 3B611. Encoded literally.
149. (e)(3)(i) lists 3B001, 3B002 and 3B991 with exceptions. A classification that
    stops above an excepted paragraph, such as a bare "3B001", is caught (the
    opposite of question 11). The user must classify to the paragraph.
150. Note 2, that an item includes a wafer "whether finished or unfinished", is
    attached to (e)(1)(i) only. The model takes a wafer as an item under every
    rule. Both limbs of each end-user scope need "knowledge", so a footnote entity
    that is a party without the user's "knowledge" does not count, unlike under
    Note 6 to (h)(2)(ii) (question 12).

§§ 742.4(a)(4)(ii) and 742.6(a)(6)(i)(A)(2), the ground of jurisdiction
151. Both sections exclude certain reexports of an item "subject to the EAR
    pursuant to § 734.4(a)(8) or § 734.9(k)". (a) The model excludes an item that
    is subject to the EAR on one of those grounds and on another too, such as the
    rule in § 734.9(b), as it reads § 742.6(a)(11) (question 133). There § 744.11
    takes over; here nothing does. Does the exclusion cover such an item? (b) An
    item that is excluded for § 734.4(a)(8) may still be subject to the EAR in
    another way, for example because its U.S. content exceeds 25 percent. The model
    does not count it as on the ground of § 734.4(a)(8), which by its own terms does
    not reach it, so the two license requirements apply, unless § 734.9(k) also
    catches the item. The preamble of the rule (89 FR 96790, December 5, 2024) does
    not address such an item. For this reading: it says that in § 742.4(a)(4)(i) "the
    current license requirement remains" (page 96795), and before the rule that
    requirement excluded only deemed exports and deemed reexports, so the item needed
    a license; the preamble announces no relief. On the other reading, a U.S.-origin
    integrated circuit would free an item that needs a license without one. Against
    it: the preamble says without qualification that commodities subject to the EAR
    under § 734.4(a)(8) "do not require a license" if the entity qualifies (page
    96795), and that § 734.4(a)(8) is to control items "to the same extent" as the SME
    FDP rule does (page 96796), while under (a) an item that § 734.9(k) catches is
    excluded even above 25 percent. "The current license requirement remains" also
    counts against the reading in (a). `S736_2` returns
    `a_8_exclusion_undone_by_other_ground` when an answer rests on (b). Decided with
    the maintainer, for legal review (issue #187, which reversed issue #184).

§ 734.4(a)(8), the exclusion
152. § 734.4(a)(8) applies "unless excluded" from the requirement in § 742.4(a)(4) or
    § 742.6(a)(6), and those exclusions cover an item only if it is subject to the EAR
    under § 734.4(a)(8) or § 734.9(k). Read literally, this contradicts itself where
    § 734.9(k) does not apply: if the item is excluded, it is not subject under (a)(8),
    and so it is not excluded. The model reads "excluded" in (a)(8) as: would be
    excluded if (a)(8) applied. An item the exclusion covers is then not subject to the
    EAR on that ground. If it is subject to the EAR on another, question 151(b) arises.
    If the facts about the entity are not given, the model takes the item as not
    excluded. Decided with the maintainer.
153. The exclusions also name deemed exports and reexports. Those are releases of
    "technology" or source code, and § 734.4(a)(8) covers commodities only, so the two
    cannot meet. If a commodity is entered with a deemed reexport all the same, the
    model does not take it out of the EAR. Decided with the maintainer.

§ 734.9(g), Russia/Belarus-Military End User and Procurement FDP rule
154. The last two sentences of the (g) introductory text extend the end-user scope
    to foreign entities owned 50 percent or more by listed entities. Like those of
    (e), they are stayed until January 10, 2027, and the model quotes them and does
    not code them: only an entity that carries footnote 3 itself counts. **From that
    date the model can miss affiliates**, unless the stay is extended (question 144).
155. (g)(1) is wider than (f)(1) in two ways. It sets no test on the item, so an
    EAR99 item in neither supplement no. 6 nor no. 7 to part 746 is caught. And
    (g)(1)(i) asks only that the "technology" or "software" be "subject to the EAR",
    where (f)(1)(i)(A) also asks for U.S. origin. Nothing in (g) limits the
    destination, although its title names Russia and Belarus. Encoded literally.
156. The title says "Military End User", but (g)(2) turns on a footnote 3
    designation alone. So a Russian or Belarusian 'military end user' that is not on
    the Entity List with footnote 3 does not bring a foreign-produced item under (g).
    § 744.21(a)(2) reaches such an entity in Russia or Belarus without a listing,
    but only for items already subject to the EAR (text as of 2026-12-15, not pinned
    here). Encoded literally.

§ 746.8(a), Russia and Belarus license requirements
157. The coalition exclusion, (a)(12)(iii)(A), lifts "paragraphs (a)(2) and (3)" and
    not (a)(1), which covers "any item subject to the EAR" in any ECCN to Russia or
    Belarus. So an item with an ECCN that is subject to the EAR *only* through
    § 734.9(f) or (g), shipped from Germany to Russia, still needs a license under
    (a)(1). For this: the words; and § 746.7(a)(1)(ii), on Iran, carves out items
    subject to the EAR only through its own FDP rule, which (a)(1) does not. Against:
    for direct shipments to Russia or Belarus it leaves the exclusion of (a)(2) little
    to do (EAR99 items of supplements no. 6 and 7, of which (a)(6) covers no. 6
    anyway); BIS says the listed countries are "excluded from the requirements of the
    Russia and Russia-MEU FDP rules" (87 FR 12226); and the (a) introductory text
    speaks of an "order of review" in which some requirements "take precedence". We
    found no BIS statement on the overlap. Decided with the maintainer;
    `russia_a_1_despite_coalition_exclusion` marks the answers that rest on it. **It
    decides most coalition cases to Russia and Belarus.**
158. (a)(12)(iii) excludes "exports or reexports from the countries listed". Read as
    the country the shipment leaves from, whatever the item's country of production or
    the company's headquarters. Decided with the maintainer. If the country is not
    stated, the requirement stands and the answer says so.
159. (a)(12)(ii) says that the listed encryption items "do not require a license" to or
    within Russia or Belarus for the listed civil end users. Read as lifting (a)(1),
    (a)(2) and (a)(3). **This reading is permissive** for (a)(3): it holds even where a
    footnote 3 entity is a party to the transaction. § 744.11 is not modelled and may
    still require a license. "That have been 'classified in accordance with § 740.17'"
    is read with 5A992.c and 5D992.c and not with 5A991. Decided with the maintainer.
160. (a)(12)(ii) also excludes software designated EAR99 and identified in (a)(8)(ii).
    § 734.9(g) can catch EAR99 software, so the exclusion can bear on (a)(3) too. It is
    not coded, so **the model can overstate (a)(3)** for such software. Decided with
    the maintainer.
161. A requirement of § 746.8(a)(1) to (a)(3) counts under GP 3 for an item § 734.9
    catches, and under GP 6 if the destination is Russia, Belarus or the temporarily
    occupied Crimea region of Ukraine. GP 6 covers a country "embargoed by the United
    States or otherwise made subject to controls". Against: its title is "Embargo", and
    § 746.1(a) lists only Cuba, Iran and North Korea under comprehensive controls. It
    matters for License Exceptions: GP 6 allows only those part 746 authorizes, as does
    § 746.8(c). When an exclusion lifts the requirement, GP 3 is *not modelled* unless
    another requirement stands. GP 1 and GP 2 do not read § 746.8. Decided with the
    maintainer.
162. (a)(2) and (a)(3) say "reexport, export from abroad, or transfer (in-country)", so
    an export from the United States of an item those rules catch needs no license under
    them. And they name items subject to the EAR under § 734.9(f) or (g), so a BIS notice
    under § 734.9(a)(3) alone does not bring an item under them. Encoded literally.
163. (a)(12)(i) ends with "notwithstanding the exclusion in this paragraph (b)". Read as
    paragraph (i), an out-of-date cross-reference.

Supplement no. 1 to part 774, the Commerce Control List (text only)

164. An editorial note of the eCFR says that 88 FR 71936 (October 18, 2023) amended
    9A005, but that "the amendment could not be incorporated due to missing text". So
    the eCFR's text of 9A005 may not be the text in force. The file gives the eCFR's
    text and attaches the note to the entry. What does 9A005 say now?
165. The deemed export exclusions of §§ 742.4(a)(5)(ii)(B)(1) and
    742.6(a)(10)(ii)(B)(1) name 3E001, "for 'EUV' masks and reticles in ECCN 3B001.q",
    and § 742.6(a)(10)(ii)(B)(2) names it for 3B001.c.1.a and c.1.c. That assumes that
    the two sections require a license for this "technology". But they do so only
    "when the ECCN includes" a requirement that references them, and 3E001 has none.
    The suggestion for 3E001 is therefore "no" for both, with a flag. **This can hide a
    worldwide license requirement** if a row is missing from 3E001. Is one missing, or
    are the exclusions wider than the control?
166. 3E992 covers "technology", but its two rows that reference § 742.4(a)(5) and
    § 742.6(a)(10) apply to "'software' for equipment controlled by 3B001.c.1.a or
    c.1.c", as do those of 3D992. Read literally, they cover nothing in 3E992. The
    model gives no suggestion for it. Is "technology" meant?
167. 9A604 applies NS Column 1 and RS Column 1 to the "entire entry", and also applies
    § 742.6(a)(7) (China, Russia or Venezuela) to 9A604.y. The other "600 series"
    entries that are read and have a .y paragraph exclude it from the first two. Read
    literally: .y has NS1, RS1 and the § 742.6(a)(7) requirement, and the answer is
    flagged. The rule at 91 FR 84322 (December 21, 2026) excludes .y from June 1, 2027;
    the generator fails for a snapshot of that date or later until this is read again.
    Decided with the maintainer. Against: the preamble (91 FR 84339) says that the rule
    "corrects an inadvertent omission", so BIS did not intend NS1 and RS1 for .y. Until
    then the literal reading **may overstate** the requirements for .y.
168. 0A617's UN row says "See § 764.1(b) for UN controls"; every other one says
    § 746.1. Probably a typo. It counts as a reference to another provision either way.
169. A UN row ("See § 746.1(b) for UN controls") counts as referring to another
    provision. So GP 1 is *not modelled*, not *does not apply*, for a "600 series" item
    with no other requirement. Decided with the maintainer.
170. Some entries point to Part 744 outside their table: a note on § 744.17
    (microprocessors), or "Related Controls" that say § 744.9 imposes a requirement or
    that additional controls apply under §§ 744.11 and 744.23 (3B993, for example).
    This counts as a reference to another provision, for every paragraph, although
    § 738.4(a)(2)(ii)(B) speaks only of the "License Requirement section" and the text
    may be about some items only. The cautious reading.
171. 3A232's "Reason for Control" line names RS, and its table has an NP row and no RS
    row. The model refuses the entry. Which is right?

## Contributing

Contributions are welcome, with or without an AI agent. `CLAUDE.md` holds the
rules for both: claim a slice in its GitHub issue first, quote the regulation
verbatim, keep `sync.toml` current, and open a pull request. The maintainer
reviews and merges contributors' pull requests. A merged pull request is not
a review of the legal reading; that is tracked in `reviewed_by`.

## License

Apache License 2.0; see `LICENSE` and `NOTICE`. The quoted regulation text
and the eCFR snapshots under `source/` are U.S. Government works in the public
domain and are not covered by the license.

`python3 tools/sync_check.py check` fails if the disclaimer sentence "This
project is not legal advice." is missing from `README.md` or `NOTICE`.
