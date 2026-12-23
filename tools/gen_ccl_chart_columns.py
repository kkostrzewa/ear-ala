#!/usr/bin/env python3
"""Generate ear/part_774/supp1_774_chart_columns.catala_en: the Commerce Country
Chart columns that each entry of the Commerce Control List names, by paragraph,
and whether the entry refers to another provision for a license requirement.

Usage: python3 tools/gen_ccl_chart_columns.py source/ecfr/<date>/part774_supp1.xml <date>
       python3 tools/gen_ccl_chart_columns.py notes source/ecfr/<date>/part774_supp1.xml <date>

An entry is read only if everything in its "License Requirements" section has a
form known here: one table, whose rows apply to the entire entry (with or
without exceptions) or to a plain list of the entry's own paragraphs, and whose
controls are a chart column or one of the fixed sentences in CONTROLS; and a
"Reason for Control" line that names the same reasons as the table. Any other
entry is refused as a whole, with every reason found, and the module lists it.

A note in that section also refuses the entry, whatever it says, unless the
maintainer approved that note as changing no license requirement, by its hash
(APPROVED_NOTES). The second form of the command writes the notes that could be
approved, with their text, to standard output.
"""
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gen_ccl_entries as g  # noqa: E402
import sync_check as sc  # noqa: E402
from gen_ccl_section_references import PATH, catala_list, eccn_literal  # noqa: E402

OUT = "ear/part_774/supp1_774_chart_columns.catala_en"

# Notes that the maintainer approved as changing no license requirement: hash of
# the note -> who approved it, and when. Only the maintainer's own decision goes
# here. A note whose text changes has a new hash, so its entries are refused again.
APPROVED_NOTES = {
    # Reporting under § 743.1 (Wassenaar), in three wordings
    "sha256:d5cb1f02bb88c5b5": "Kevin, 2026-12-23",
    "sha256:fe8fa435e064d749": "Kevin, 2026-12-23",
    "sha256:e9cfa6a76d022b76": "Kevin, 2026-12-23",
    # Reporting of deemed exports and reexports under § 743.8, in three wordings
    "sha256:17f53958d24f6d1f": "Kevin, 2026-12-23",
    "sha256:331e56c3848559d4": "Kevin, 2026-12-23",
    "sha256:818027cb896620d1": "Kevin, 2026-12-23",
}

COLUMNS = {"CB1", "CB2", "CB3", "NP1", "NP2", "NS1", "NS2", "MT1", "RS1", "RS2",
           "FC1", "CC1", "CC2", "CC3", "AT1", "AT2"}
RUSSIA = "foreign policy"   # what the "Reason for Control" line calls the row
RUSSIA_ROW = r"Russian industry sector sanctions? appl(?:y|ies) to "

# 9A604.y, decided with the maintainer on 2026-12-23: read literally (NS and RS
# Column 1 apply to the "entire entry", .y included), with a flag, until the rule
# of 91 FR 84322 takes effect. generate() fails on that date, or if the rows change.
LITERAL_9A604_Y_UNTIL = "2027-06-01"
ROWS_9A604 = [("NS", [""], []), ("RS", [""], []), ("RS", ["y"], [])]

MACAU_D5 = ("To or within Macau or a destination specified in Country Group D:5 of "
            "supplement no. 1 to part 740 of the EAR.")
A_LICENSE = r"A license is required for items controlled by "
NOT_DESIGNED = (r"The Commerce Country Chart is not designed to determine (?:RS|AT) "
                r"licens(?:e|ing) requirements for this entry\. ")
CITE = r"742\.\d+(?:\(\w+\))+"
# The control cells that name no column. The second member says whether the cell
# itself states a requirement (for which destinations a license is required), so
# that neither a column nor a reference alone gives the whole of it.
CONTROLS = [(re.compile(p), states) for p, states in [
    (r"See § 746\.1(?:\(b\))?(?: of the EAR)? for UN controls\.?", False),
    # 0A617. Probably § 746.1(b) is meant; a reference either way (README question 168).
    (r"See § 764\.1\(b\) for UN controls", False),
    (r"See § 746\.8 for specific license requirements and license review policy\.", False),
    (r"Refer to § 742\.15 of the EAR\.", False),
    (r"See § 742\.14 of the EAR for additional information\.", False),
    (r"See § 742\.6\(a\)\(11\) of the EAR\.", False),
    (r"China, Russia, or Venezuela \(see § 742\.6\(a\)\(7\)\)\.?", True),
    (rf"Worldwide control\. See § {CITE} and \(b\)\(\d+\) of the EAR\.", True),
    (rf"{re.escape(MACAU_D5)} See § {CITE} of the EAR\.", True),
    (rf"To or within any destination specified in § {CITE} of the EAR\.", True),
    (r"To or within the United Arab Emirates or destinations specified in Country Groups "
     r"D:1, D:4, and D:5 of supplement no\. 1 to part 740 of the EAR, excluding any "
     r"destination also specified in Country Groups A:5 or A:6\.", True),
    (A_LICENSE + r"this entry for export or reexport to (Iraq|Pakistan|Iraq or Pakistan) "
     r"(?:or|and) transfer within \1 for regional stability reasons\. " + NOT_DESIGNED +
     r"See §§? (?:742\.6 and 746\.3|742\.6\(a\)\(12\)) of the EAR for additional information\.",
     True),
    (A_LICENSE + r"this entry to North Korea for anti-terrorism reasons\. " + NOT_DESIGNED +
     r"See § 742\.19 of the EAR for additional information\.", True),
    (r"A license is required for export or reexport of these items to North Korea for "
     r"anti-terrorism reasons", True),
    (r"A license is required for ALL destinations, except Canada, regardless of end use\. "
     r"Accordingly, a column specific to this control does not appear on the Commerce "
     r"Country Chart\. \(See part 742 of the EAR for additional information\)", True),
]]
# Cells that repeat their row's scope: read only if the two agree.
OWN_SCOPE = [
    (re.compile(A_LICENSE + r"paragraph \.(?P<only>\w) of this entry to North Korea for "
                r"anti-terrorism reasons\. " + NOT_DESIGNED +
                r"See § 742\.19 of the EAR for additional information\."), True),
    (re.compile(A_LICENSE + r"this entry, other than \w{5}\.(?P<but>[\w.]+), for export or "
                r"reexport to Pakistan or transfer within Pakistan for regional stability "
                r"reasons\. " + NOT_DESIGNED +
                r"See § 742\.6\(a\)\(12\) of the EAR for additional information\."), True),
]
# 0A919: a column and a reference in one cell.
COLUMN_AND_REFERENCE = re.compile(
    r"(RS) Column (1), See § 742\.6\(a\)\(3\) for license requirements\.")

# The one note that is read: it refers to another provision for a requirement.
MICROPROCESSORS = re.compile(
    r"(?:License Requirements(?: Note)?:\s)?See § 744\.17 of the EAR for additional license "
    r"requirements for microprocessors having a processing speed of 5 GFLOPS or more and an "
    r"arithmetic logic unit with an access width of 32 bit or more, including those "
    r"incorporating “information security” functionality, and associated “software” and "
    r"“technology” for the “production” or “development” of such microprocessors\.")
# And the two sentences read outside the section, under "Related Controls".
PART_744 = re.compile(
    r"Section 744\.9 (?:of the EAR )?imposes (?:a )?license requirements? on |"
    r"For additional controls that apply to this ECCN, see also § 744\.")

# A note with such words states or changes a requirement, and is never offered for
# approval. The list only sorts the refusals: it does not make a note readable.
REQUIREMENT = re.compile(
    r"licen[sc]es? (?:is|are) (?:not )?required|Commerce Country Chart|require authorization|"
    r"[Aa]dditional license requirements|\b[A-Z]{2} applies to|not eligible|\bNLR\b|"
    r"^Controls?(?:\(s\))?:|subject to RS1 controls")
# Words that bear on a requirement, looked for in the rest of the entry.
ELSEWHERE = re.compile(
    r"licen[sc]es? (?:is|are) (?:not )?required|license requirement|no license|\bNLR\b|"
    r"\b(?:NS|RS|MT|NP|CB|CC|AT|UN|FC|EI|SL|SI|CW) controls? do(?:es)? not apply", re.I)

END = re.compile(r"List Based License Exceptions|License Exceptions$|List of Items Controlled|"
                 r"Special Conditions for STA|(?:LVS|GBS|TSR): ")


class NotReadable(Exception):
    pass


def paragraphs(entry):
    """The paragraphs that the entry's list of items sets out, such as "c.1.a"."""
    out, items = set(), False
    for b in entry["blocks"]:
        if "text" not in b:
            continue
        text = g.plain(b["text"])
        if text.startswith("Items:"):
            items, text = True, text[len("Items:"):].strip()
        # Some labels lack their last dot: "z.1.b Commodities ..." in 5A002.
        m = re.match(rf"({PATH})(?:\.|(?<=\.\w)|(?<=\.\d\d))(?:\s|$)", text)
        if items and m:
            steps = m[1].split(".")
            out |= {".".join(steps[:i]) for i in range(1, len(steps) + 1)}
    return out


def path_list(text, eccn, listed):
    """The paragraphs of "1A001.a.1 to a.3, .b, and c": the entry's own ones only."""
    m = re.fullmatch(r"paragraphs? (.+?)(?: of this entry)?", text)
    named = bool(m)
    text = m[1] if m else re.sub(r" only$", "", text)
    out = []
    for i, part in enumerate(re.split(r", and |, or |, | and ", text)):
        ends = []
        for end in re.split(r" to | through ", part):
            q = re.fullmatch(rf"({eccn})?(\.)?({PATH})", end)
            if not q or q[1] and not q[2] or i == 0 and not ends and not (named or q[2]):
                raise NotReadable(f"not a plain list of the entry's paragraphs: “{text}”")
            ends.append(q[3])
        if len(ends) == 2:
            (*a, x), (*b, y) = (e.split(".") for e in ends)
            if a != b or x.isdigit() != y.isdigit():
                raise NotReadable(f"a range that cannot be counted: “{part}”")
            steps = (range(int(x), int(y) + 1) if x.isdigit()
                     else map(chr, range(ord(x), ord(y) + 1)))
            ends = [".".join([*a, str(s)]) for s in steps]
            if len(ends) < 2:
                raise NotReadable(f"a range that cannot be counted: “{part}”")
        elif len(ends) > 2:
            raise NotReadable(f"a range that cannot be counted: “{part}”")
        for p in ends:
            if p not in listed:
                raise NotReadable(f"“{text}” names .{p}, which the entry does not list")
            # ".b.4" after ".a.1" could be .b.4 or .a.b.4: only one may exist.
            parent = out[-1].split(".")[:-1] if out else []
            if any(".".join(parent[:n] + [p]) in listed for n in range(1, len(parent) + 1)):
                raise NotReadable(f"“{text}”: .{p} could be two paragraphs")
            out.append(p)
    return out


def scope(cell, eccn, listed):
    """(reason, paths covered, paths excepted); [""] is the entire entry."""
    m = re.fullmatch(rf"(?:([A-Z]{{2}}) applies to |{RUSSIA_ROW})(.+?)\.?", cell)
    if not m:
        raise NotReadable(f"a row that is not “… applies to …”: “{cell}”")
    whole = re.fullmatch(r"(?:the )?entire entry(?:,? except (?:for )?(.+))?", m[2])
    if whole:
        return m[1] or RUSSIA, [""], path_list(whole[1], eccn, listed) if whole[1] else []
    if m[2] == eccn:   # 4A090: "RS applies to 4A090"
        return m[1] or RUSSIA, [""], []
    plain = re.sub(rf"^items controlled by (?={eccn}\.)", "", m[2])
    return m[1] or RUSSIA, path_list(plain, eccn, listed), []


def cites(text):
    """(refers to any provision, refers to one other than §§ 742.4(a) and 742.6(a)).
    Paragraph (b) of the two sections is the licensing policy for the same requirement."""
    found = re.findall(r"\b7\d\d\.\d+(?:\(\w+\))*", text)
    part = "See part 742" in text
    return bool(found) or part, part or any(
        not re.fullmatch(r"742\.[46](?:\([ab]\)(?:\(\w+\))*)?", c) for c in found)


def control(cell, reason, covers, but):
    """{"columns", "refers", "beyond", "states"} for a control cell."""
    m = (re.fullmatch(r"([A-Z]{2}) [Cc]olumn (\d)\.?", cell)
         or COLUMN_AND_REFERENCE.fullmatch(cell))
    refers, beyond = cites(cell)
    if m:
        if m[1] != reason or m[1] + m[2] not in COLUMNS:
            raise NotReadable(f"an {reason} row with the control “{cell}”")
        return {"columns": [m[1] + m[2]], "refers": refers, "beyond": beyond, "states": False}
    for pattern, states in CONTROLS:
        if pattern.fullmatch(cell):
            return {"columns": [], "refers": refers, "beyond": beyond, "states": states}
    for pattern, states in OWN_SCOPE:
        m = pattern.fullmatch(cell)
        if m:
            own = m.groupdict()
            if own.get("only", covers[0]) != ",".join(covers) or \
                    own.get("but", "") != ",".join(but):
                raise NotReadable(f"the control and the scope of a row differ: “{cell}”")
            return {"columns": [], "refers": refers, "beyond": beyond, "states": states}
    raise NotReadable(f"a control of no known form: “{cell}”")


def note_hash(text):
    return sc.digest(text)


def read_entry(eccn, entry):
    """{"rows", "listed", "section"} or {"refused": [reasons], "notes": [texts]}."""
    why, notes, tables, reasons = [], [], [], []
    refers_744 = False
    blocks = list(entry["blocks"])
    end = next((i for i, b in enumerate(blocks)
                if "text" in b and END.match(g.plain(b["text"]))), len(blocks))
    label = None
    for b in blocks[:end]:
        if "table" in b:
            tables.append(b["table"])
            continue
        text = "\n".join(g.block_texts(b)).strip()
        if text in ("", "License Requirements"):
            continue
        if text == "Reporting Requirements":   # the heading of the next line
            label = text
            continue
        if re.match(r"Reasons? for Control:", text):
            reasons.append(text.split(":", 1)[1].strip())
            continue
        if label:
            text, label = f"{label}\n{text}", None
        if MICROPROCESSORS.fullmatch(text):
            refers_744 = True
            continue
        notes.append(text)
    if label:
        notes.append(label)
    for b in [{"text": entry["heading"]}, *blocks[end:]]:
        text = "\n".join(g.block_texts(b))
        if "note" in b and re.match(r"License Requirements? Note", text):
            notes.append(text)
            continue
        refers_744 |= bool(PART_744.search(text))
        m = ELSEWHERE.search(PART_744.sub("", text))
        if m:
            words = text[max(0, m.start() - 60):m.end() + 60].replace("\n", " ")
            why.append(f"words on license requirements outside the section: “…{words}…”")
    if entry.get("editorial_notes"):
        why.append("an editorial note says that the text may be out of date")

    listed, rows = paragraphs(entry), []
    if not tables:
        why.append("no table of license requirements")
    elif len(tables) > 1 or set(tables[0]) != {"head", "body"} or \
            [len(h) for h in tables[0]["head"]] != [2] or \
            g.plain(tables[0]["head"][0][0]) != "Control(s)" or \
            not g.plain(tables[0]["head"][0][1]).lower().startswith("country chart"):
        why.append("a table of license requirements of another form")
    else:
        for r in tables[0]["body"]:
            try:
                reason, covers, but = scope(g.plain(r[0]), eccn, listed)
                rows.append({"reason": reason, "covers": covers, "but": but,
                             **control(g.plain(r[1]), reason, covers, but)})
            except NotReadable as e:
                why.append(str(e))
        # Compared only if every row was read: else the reasons of some are not known.
        if len(rows) == len(tables[0]["body"]):
            line = [r.strip().lower() if r.strip().lower() == RUSSIA else r.strip()
                    for r in reasons[0].split(",")] if len(reasons) == 1 else None
            if line is None or set(line) != {r["reason"] for r in rows}:
                why.append(f"the “Reason for Control” line ({'; '.join(reasons) or 'none'}) does "
                           "not name the same reasons as the table "
                           f"({', '.join(dict.fromkeys(r['reason'] for r in rows))})")
    pending = []
    for n in notes:
        if note_hash(n) in APPROVED_NOTES:
            continue
        if REQUIREMENT.search(n):
            why.append(f"a note that states or changes a requirement: “{short(n)}”")
        else:
            pending.append(n)
    if why or pending:
        return {"refused": why, "notes": pending}
    return {"rows": rows, "listed": listed, "refers_744": refers_744}


def short(text, n=150):
    text = " ".join(text.split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " …"


def read(entries):
    return {eccn: read_entry(eccn, e) for eccn, e in entries.items()}


def partial(e):
    return any(r["covers"] != [""] or r["but"] for r in e["rows"])


def steps(path):
    return "[ " + "; ".join(f"n of {p}" if p.isdigit() else f"l of {ord(p) - 96}"
                            for p in path.split(".")) + " ]" if path else "[]"


def order(path):
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in path.split(".")]


def b(x):
    return "true" if x else "false"


def row_literal(r):
    paths = lambda ps: "[" + "; ".join(steps(p) for p in ps) + "]"  # noqa: E731
    whole = r["covers"] == [""] and not r["but"]
    if whole and r["columns"] and not r["refers"]:
        return f"whole of C.Column.{r['columns'][0]}"
    cols = "[" + "; ".join(f"C.Column.{c}" for c in r["columns"]) + "]"
    return (f"row of {cols}, {b(r['refers'])}, {b(r['beyond'])}, {b(r['states'])}, "
            f"{paths(r['covers'])}, {paths(r['but'])}")


def entry_literal(eccn, e):
    listed = ("[" + "; ".join(steps(p) for p in sorted(e["listed"], key=order)) + "]"
              if partial(e) else "[]")
    rows = ";\n      ".join(row_literal(r) for r in e["rows"])
    return (f"Entry {{ -- eccn: {eccn_literal(eccn)} -- refers_to_part_744: {b(e['refers_744'])}\n"
            f"      -- by_paragraph: {b(partial(e))} -- paragraphs: {listed}\n"
            f"      -- rows: [\n      {rows} ] }}")


def group(eccn):
    return int(eccn[0]), eccn[1]


HEAD = """# Supplement No. 1 to Part 774: Country Chart columns of each entry

> Module Supp1_774_chart_columns

> Using Ear_types as T

> Using Supp1_738_country_chart as C

> Using List_en

GENERATED by `tools/gen_ccl_chart_columns.py` from the eCFR snapshot of {date}.
Do not edit by hand: change the generator or the snapshot and regenerate.
This project is not legal advice.

`requirements` gives, for a classification, the Country Chart columns that its entry
names for that paragraph, and whether the entry refers to another provision for a
license requirement. The answers are suggestions for inputs of `S738_4`, `S740_4` and
`S736_2`; no scope uses them. **None of them means "no license required".** A
`NotReadable`, `NoRow`, `ParagraphNotListed`, `DeeperParagraphNeeded` or `NoEntry`
answer gives no suggestion at all.

{read} entries are read and {refused} are refused, out of {total}.

"""

TYPES = """```catala-metadata
declaration structure Requirements:
  ## The columns the entry names for the paragraph. An empty list is not "no
  ## license required": see the three fields below.
  data columns content list of C.Column
  ## For S738_4 and S740_4: the entry refers to another provision of the EAR.
  data refers_to_other_provision content boolean
  ## For ChartFacts in S736_2: it refers to one other than §§ 742.4(a) and 742.6(a).
  data refers_beyond_742_4_a_and_742_6_a content boolean
  ## A row states a requirement in words, for named destinations or all of them.
  ## No column shows it, and it may cite no provision (3A090, for example): show the text.
  data states_requirement_in_words content boolean
  ## The answer rests on the literal reading of 9A604.y (README question 167).
  data literal_reading_of_9a604_y content boolean

declaration enumeration Answer:
  -- Read content Requirements
  ## The table has no row for this paragraph (1B233.a). The entry states no
  ## requirement for it there: it may be under another entry or agency. Read the entry.
  -- NoRow
  ## Rows differ within this paragraph (3B001.c). Ask for a deeper one.
  -- DeeperParagraphNeeded
  ## The entry's rows differ by paragraph, and it lists no such paragraph.
  -- ParagraphNotListed
  ## The entry was refused. The list below says why. Read the entry.
  -- NotReadable
  ## EAR99, or an ECCN that has no entry on the list.
  -- NoEntry

declaration structure Row:
  data columns content list of C.Column
  data refers content boolean
  data beyond content boolean
  data states content boolean
  data covers content list of (list of T.ParagraphStep)
  data except_for content list of (list of T.ParagraphStep)

declaration structure Entry:
  data eccn content T.Eccn
  ## The entry points to § 744.9, 744.11, 744.17 or 744.23 for a requirement, outside
  ## its table. It counts for every paragraph, though it may be about some items only.
  data refers_to_part_744 content boolean
  data by_paragraph content boolean
  ## The paragraphs the entry lists, where its rows differ by paragraph.
  data paragraphs content list of (list of T.ParagraphStep)
  data rows content list of Row

declaration l content T.ParagraphStep
  depends on i content integer
  equals T.ParagraphStep.Letter content i

declaration n content T.ParagraphStep
  depends on i content integer
  equals T.ParagraphStep.Numeral content i

declaration row content Row
  depends on columns content list of C.Column,
    refers content boolean, beyond content boolean, states content boolean,
    covers content list of (list of T.ParagraphStep),
    except_for content list of (list of T.ParagraphStep)
  equals Row {
    -- columns: columns -- refers: refers -- beyond: beyond -- states: states
    -- covers: covers -- except_for: except_for }

## "... applies to entire entry", with a chart column.
declaration whole content Row
  depends on c content C.Column
  equals row of [ c ], false, false, false, [ [] ], []

declaration covered content boolean
  depends on r content Row, p content list of T.ParagraphStep
  equals
    (exists x among r.covers such that T.path_starts_with of p, x) and
    not (exists x among r.except_for such that T.path_starts_with of p, x)

## The row covers part of what is under this paragraph, and not the rest.
declaration splits content boolean
  depends on r content Row, p content list of T.ParagraphStep
  equals
    if covered of r, p
    then exists x among r.except_for such that T.path_starts_with of x, p
    else (exists x among r.covers such that
            T.path_starts_with of x, p and
            not (exists y among r.except_for such that T.path_starts_with of x, y))

declaration same_entry content boolean
  depends on a content T.Eccn, b content T.Eccn
  equals
    a.category = b.category and
    a.product_group = b.product_group and
    a.entry_number = b.entry_number
```

## Entries refused

For these the answer is `NotReadable`. A note marked with a hash is refused only until
the maintainer approves it, by that hash, as changing no license requirement.

"""


def render(result, date):
    read_, refused = ({e: r for e, r in result.items() if ("rows" in r) == k}
                      for k in (True, False))
    L = [HEAD.format(date=date, read=len(read_), refused=len(refused), total=len(result)), TYPES]
    for eccn, r in refused.items():
        why = r["refused"] + [f"a note that is not approved ({note_hash(n)}): “{short(n, 90)}”"
                              for n in r["notes"]]
        L.append(f"* {eccn}: " + "; ".join(dict.fromkeys(why)) + "\n")
    L.append("\n```catala-metadata\ndeclaration refused content list of T.Eccn\n  equals "
             + catala_list([eccn_literal(e) for e in refused]) + "\n```\n\n## Entries read\n")
    groups = {}
    for e in read_:
        groups.setdefault(group(e), []).append(e)
    names = []
    for (cat, grp), eccns in sorted(groups.items()):
        names.append((cat, grp, f"entries_{cat}{grp.lower()}"))
        L.append(f"\n```catala-metadata\ndeclaration {names[-1][2]} content list of Entry\n"
                 "  equals [\n    "
                 + ";\n    ".join(entry_literal(e, read_[e]) for e in eccns) + " ]\n```\n")
    L.append("\n## The answer\n\n```catala-metadata\n"
             "declaration entries content list of Entry\n  depends on e content T.Eccn\n  equals\n")
    for i, (cat, grp, name) in enumerate(names):
        L.append(f"    {'else ' if i else ''}if e.category = {cat} and e.product_group = "
                 f"T.ProductGroup.{grp} then {name}\n")
    L.append("    else []\n" + ANSWER + "```\n")
    return "".join(L)


ANSWER = """
declaration of_entry content Answer
  depends on x content Entry, p content list of T.ParagraphStep
  equals
    let rows equals list of r among x.rows such that covered of r, p in
    if exists r among x.rows such that splits of r, p
    then Answer.DeeperParagraphNeeded
    else if x.by_paragraph and number of p > 0 and
            not (exists q among x.paragraphs such that q = p)
    then Answer.ParagraphNotListed
    else if number of rows = 0 then Answer.NoRow
    else Answer.Read content Requirements {
      -- columns: combine all r among rows in acc initially [] with acc ++ r.columns
      -- refers_to_other_provision:
          x.refers_to_part_744 or (exists r among rows such that r.refers)
      -- refers_beyond_742_4_a_and_742_6_a:
          x.refers_to_part_744 or (exists r among rows such that r.beyond)
      -- states_requirement_in_words: exists r among rows such that r.states
      -- literal_reading_of_9a604_y:
          same_entry of x.eccn, (T.entry of 9, T.ProductGroup.A, 604) and
          T.path_starts_with of p, [ l of 25 ]
    }

declaration requirements content Answer
  depends on c content T.Classification
  equals
    match c with pattern
    -- Ear99: Answer.NoEntry
    -- Ccl content e:
      if exists r among refused such that same_entry of r, e then Answer.NotReadable
      else
        (match (List_en.first_element of
                  (list of x among (entries of e) such that same_entry of x.eccn, e))
         with pattern
         -- Absent: Answer.NoEntry
         -- Present content x: of_entry of x, e.paragraph)
"""


def generate(xml_bytes, date):
    d = g.build(xml_bytes, date)
    for o in d["other_text"]:
        for block in o["blocks"]:
            text = "\n".join(g.block_texts(block))
            if ELSEWHERE.search(text):
                raise ValueError(f"words on license requirements under no entry, before "
                                 f"{o['before']}: {short(text)}")
    result = read(d["entries"])
    if date >= LITERAL_9A604_Y_UNTIL:
        raise ValueError("91 FR 84322 is in effect: read 9A604.y again, and remove its flag")
    rows = [(r["reason"], r["covers"], r["but"]) for r in result["9A604"].get("rows", [])
            if r["reason"] in ("NS", "RS")]
    if rows != ROWS_9A604:
        raise ValueError(f"9A604 has changed: read .y again, and update its flag: {rows}")
    return result, render(result, date)


def candidates(result):
    """The notes that could be approved: text -> {"unlocks": entries read once the
    note, and the other notes of the entry, are approved; "still_refused": others}."""
    out = {}
    for eccn, r in result.items():
        for n in dict.fromkeys(r.get("notes", [])):
            c = out.setdefault(note_hash(n), {"text": n, "unlocks": [], "still_refused": []})
            c["still_refused" if r["refused"] else "unlocks"].append(eccn)
    return out


def main(argv):
    notes = argv[0] == "notes"
    path, date = argv[-2:]
    with open(path, "rb") as f:
        try:
            result, text = generate(f.read(), date)
        except ValueError as e:
            sys.exit(f"{path}: {e}")
    if notes:
        for h, c in sorted(candidates(result).items(), key=lambda x: -len(x[1]["unlocks"])):
            print(f"{h}\n  unlocks: {', '.join(c['unlocks']) or 'none'}")
            print(f"  still refused: {', '.join(c['still_refused']) or 'none'}")
            print("  " + c["text"].replace("\n", "\n  ") + "\n")
        return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    count = sum("rows" in r for r in result.values())
    waiting = sum("notes" in r and not r["refused"] for r in result.values())
    print(f"{OUT}: {count} entries read, {len(result) - count} refused, "
          f"{waiting} of them only for a note not yet approved")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or len(sys.argv) == 4 and sys.argv[1] != "notes":
        sys.exit(__doc__)
    main(sys.argv[1:])
