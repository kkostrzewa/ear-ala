#!/usr/bin/env python3
"""Generate ear/part_774/supp1_774_section_references.catala_en: which entries
of the Commerce Control List, and which of their paragraphs, have a license
requirement that references § 742.4(a)(5), § 742.6(a)(10) or § 742.6(a)(15).

Usage: python3 tools/gen_ccl_section_references.py source/ecfr/<date>/part774_supp1.xml <date>

It reads a row of an entry's license requirements table only if both cells have
a form it knows: the scope is the entire entry or a plain list of the entry's
own paragraphs, and the control is the fixed sentence that cites the section.
Any other row that cites the section makes the whole entry "not readable" for
that section. An entry counts as not citing a section only if no wording in its
text could be a reference to it. The generator fails, rather than guess, if a
reference stands outside the tables or under no entry.
"""
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gen_ccl_entries as g  # noqa: E402

OUT = "ear/part_774/supp1_774_section_references.catala_en"
# Section -> (reason for control, what the control cell says, function name).
SECTIONS = {
    "742.4(a)(5)": ("NS", "Worldwide control. See § 742.4(a)(5) and (b)(10) of the EAR.",
                    "cites_742_4_a_5"),
    "742.6(a)(10)": ("RS", "Worldwide control. See § 742.6(a)(10) and (b)(11) of the EAR.",
                     "cites_742_6_a_10"),
    "742.6(a)(15)": ("RS", "Worldwide control. See § 742.6(a)(15) and (b)(16) of the EAR.",
                     "cites_742_6_a_15"),
}
# Entries that the deemed export exclusions of §§ 742.4(a)(5)(ii)(B) and
# 742.6(a)(10)(ii)(B) name, although the entry cites neither (README question
# 165). tools/test_gen_ccl_section_references.py compares this with the text
# of the two sections.
NAMED_BUT_NOT_CITING = ["3E001"]
NAMING_SECTIONS = ("742.4(a)(5)", "742.6(a)(10)")
PATH = r"[a-z](?:\.(?:[0-9]+|[a-z]))*"


class NotReadable(Exception):
    pass


def could_reference(text, section):
    """Whether any wording in the text could be a reference to the section, in
    whatever form: "§ 742.6 (a)(10)", "§§ 742.6(a)(7) and (10)", or a range."""
    sec, par = re.fullmatch(r"(742\.\d)\(a\)(\(\d+\))", section).groups()
    for m in re.finditer(re.escape(sec) + r"(?!\d)((?:\(\w+\)|[\s,;§]|and|or|to|through|-|–)*)",
                         text):
        run = re.sub(r"\s", "", m[1])
        # Paragraph (b) is the license review policy, not a requirement.
        run = re.sub(r"\(b\)(\(\w+\))*", "", run)
        if par in run or re.search(r"\)(to|through|-|–)\(", run):
            return True
    return False


def scope(cell, reason, eccn, text):
    """[""] for the entire entry, or the list of its paragraphs."""
    m = re.fullmatch(rf"{reason} applies to (.+)", cell)
    if not m:
        raise NotReadable(cell)
    if re.fullmatch(r"(the )?entire entry", m[1]):
        return [""]
    parts = re.split(r", and |, | and ", m[1])
    out = []
    for i, p in enumerate(parts):
        q = re.fullmatch(rf"({eccn})?\.({PATH})", p)
        if not q or (i == 0 and not q[1]):
            raise NotReadable(cell)
        # The paragraph must be one the entry lists.
        if not re.search(rf"(?m)^(?:Items: )?{re.escape(q[2])}\. ", text):
            raise NotReadable(f"{cell}: no paragraph .{q[2]} in the entry")
        out.append(q[2])
    return out


def read(entries):
    """Section -> {"read": {ECCN: paths}, "not_readable": {ECCN: [scope cells]}}."""
    out = {s: {"read": {}, "not_readable": {}} for s in SECTIONS}
    for eccn, entry in entries.items():
        heading = g.plain(entry["heading"])
        rows, lines = [], [heading]
        for b in entry["blocks"]:
            if "table" in b:
                rows += [[g.plain(c) for c in r] for r in b["table"]["body"]]
                lines += [g.plain(c) for r in b["table"]["head"] + b["table"].get("foot", [])
                          for c in r]
            else:
                lines += g.block_texts(b)
        text = "\n".join(lines)
        for section, (reason, control, _) in SECTIONS.items():
            if could_reference(text, section):
                raise ValueError(f"{eccn} refers to § {section} outside its tables")
            citing = [r for r in rows if could_reference(" ".join(r), section)]
            if not citing:
                continue
            try:
                paths = []
                for r in citing:
                    if len(r) != 2 or r[1] != control:
                        raise NotReadable(" | ".join(r))
                    paths += scope(r[0], reason, eccn, text)
                out[section]["read"][eccn] = paths
            except NotReadable:
                out[section]["not_readable"][eccn] = [r[0] for r in citing]
    return out


def eccn_literal(eccn, path=""):
    head = f"{int(eccn[0])}, T.ProductGroup.{eccn[1]}, {int(eccn[2:])}"
    if not path:
        return f"T.entry of {head}"
    steps = "; ".join(f"T.ParagraphStep.Numeral content {p}" if p.isdigit()
                      else f"T.ParagraphStep.Letter content {ord(p) - 96}"
                      for p in path.split("."))
    return f"(T.entry of {head}) but replace {{ -- paragraph: [ {steps} ] }}"


def catala_list(items):
    return "[" + ";".join(f"\n    {i}" for i in items) + " ]" if items else "[]"


def render(entries, refs, date):
    numbers = {}
    for e in entries:
        numbers.setdefault((int(e[0]), e[1]), []).append(int(e[2:]))
    L = []
    w = L.append
    w("# Supplement No. 1 to Part 774: entries that reference §§ 742.4(a)(5), 742.6(a)(10) and 742.6(a)(15)\n")
    w("> Module Supp1_774_section_references\n")
    w("> Using Ear_types as T\n")
    w(f"GENERATED by `tools/gen_ccl_section_references.py` from the eCFR snapshot of {date}.")
    w("Do not edit by hand: change the generator or the snapshot and regenerate.\n")
    w("Each function says whether a classification's entry has a license requirement")
    w("that references the section, for that paragraph. The answers are suggestions for")
    w("the inputs of §§ 742.4(a) and 742.6(a); no scope uses them. None of them means")
    w('"no license required": they are about one reference in the entry\'s text.\n')
    w("```catala-metadata")
    w("""declaration enumeration Answer:
  ## A row that covers the whole paragraph references the section.
  -- Cited
  ## Nothing in the entry's text references the section.
  -- NotCited
  ## The entry references the section, but only for other paragraphs.
  -- NotCitedForParagraph
  ## The entry references the section for part of this paragraph only.
  -- DeeperParagraphNeeded
  ## The entry references the section, for a scope the generator cannot read,
  ## such as "software" for the items of another entry. Read the entry.
  -- NotReadable
  ## EAR99, or an ECCN that has no entry on the list.
  -- NoEntry
""")
    w("declaration has_entry content boolean")
    w("  depends on e content T.Eccn")
    w("  equals")
    for i, ((cat, group), ns) in enumerate(sorted(numbers.items())):
        w(f"    {'if' if i == 0 else 'else if'} e.category = {cat} and "
          f"e.product_group = T.ProductGroup.{group} then")
        text = "; ".join(map(str, ns))
        w("      [ " + text + " ] contains e.entry_number")
    w("    else false\n")
    w("""declaration same_entry content boolean
  depends on a content T.Eccn, b content T.Eccn
  equals
    a.category = b.category and
    a.product_group = b.product_group and
    a.entry_number = b.entry_number

declaration answer content Answer
  depends on c content T.Classification,
    covered content list of T.Eccn,
    not_readable content list of T.Eccn
  equals
    match c with pattern
    -- Ear99: Answer.NoEntry
    -- Ccl content e:
      if not (has_entry of e) then Answer.NoEntry
      else if T.matches_any of c, not_readable then Answer.NotReadable
      else if T.matches_any of c, covered then Answer.Cited
      else if exists s among covered such that
        T.matches of (T.Classification.Ccl content s), e
      then Answer.DeeperParagraphNeeded
      else if exists s among covered such that same_entry of s, e
      then Answer.NotCitedForParagraph
      else Answer.NotCited
""")
    for section, (_, _, name) in SECTIONS.items():
        r = refs[section]
        covered = [eccn_literal(e, p) for e, ps in r["read"].items() for p in ps]
        w(f"declaration {name}_covered content list of T.Eccn")
        w("  equals " + catala_list(covered) + "\n")
        w(f"declaration {name}_not_readable content list of T.Eccn")
        w("  equals " + catala_list([eccn_literal(e) for e in r["not_readable"]]) + "\n")
        w(f"## § {section}")
        w(f"declaration {name} content Answer")
        w("  depends on c content T.Classification")
        w(f"  equals answer of c, {name}_covered, {name}_not_readable\n")
    w("## The deemed export exclusions of §§ 742.4(a)(5)(ii)(B) and 742.6(a)(10)(ii)(B)")
    w("## name this entry, as if the two sections reached it, but the entry references")
    w("## neither. Its answer is NotCited: warn the user.")
    w("declaration named_by_742_4_a_5_and_742_6_a_10_but_not_citing content boolean")
    w("  depends on c content T.Classification")
    w("  equals T.matches_any of c, "
      + catala_list([eccn_literal(e) for e in NAMED_BUT_NOT_CITING]))
    w("```")
    return "\n".join(L) + "\n"


def generate(xml_bytes, date):
    d = g.build(xml_bytes, date)
    for o in d["other_text"]:
        text = "\n".join(t for b in o["blocks"] for t in g.block_texts(b))
        if any(could_reference(text, s) for s in SECTIONS):
            raise ValueError(f"a reference under no entry, before {o['before']}")
    refs = read(d["entries"])
    for e in NAMED_BUT_NOT_CITING:
        if any(e in refs[s][k] for s in NAMING_SECTIONS for k in refs[s]):
            raise ValueError(f"{e} now cites a section: update NAMED_BUT_NOT_CITING")
    return refs, render(d["entries"], refs, date)


def main(path, date):
    with open(path, "rb") as f:
        try:
            refs, text = generate(f.read(), date)
        except ValueError as e:
            sys.exit(f"{path}: {e}")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    for s, r in refs.items():
        print(f"§ {s}: {len(r['read'])} entries read")
        for e, ps in r["read"].items():
            if ps != [""]:
                print(f"  {e}: only .{', .'.join(ps)}")
        for e, cells in r["not_readable"].items():
            print(f"  not readable: {e}: {'; '.join(cells)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
