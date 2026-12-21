#!/usr/bin/env python3
"""Generate ear/part_740/supp1_740_country_groups.catala_en from a pinned eCFR
snapshot of Supplement No. 1 to Part 740 (Country Groups).

Usage: python3 tools/gen_country_groups.py source/ecfr/<date>/part740_supp1.xml <date> \
         [source/ecfr/<date>/part738_supp1.xml]

The Country Group A, D and E tables are generated, and so is the Country
Group B list (a two-column list of names, not a table), for §§ 740.3 and
740.4. Its spellings that differ from the Country Chart's are mapped through
B_ALIASES; the generator fails if a Group B name matches no constructor.

Footnote 4 to the Country Group A table says the designations for Ukraine
"also apply to the Crimea region of Ukraine" for this supplement and any EAR
provision that references the Country Groups. The generator applies it: the
Crimea constructor takes every group Ukraine is in (CRIMEA_FOOTNOTE). It fails
if that footnote is no longer in the snapshot.

The Country enumeration also takes every row of the Commerce Country Chart
(Supplement No. 1 to Part 738), when that snapshot is given, so that the chart
can be looked up for any destination it lists. Names are matched through
`ident`, which maps the two tables' spellings of the same country to one
constructor (CHART_ALIASES).

EXTRA_DESTINATIONS lists destinations that a provision names but that are in
no generated table, such as the temporarily occupied Crimea region of Ukraine
(§ 734.9(f)). They are added to the Country enumeration, in no group. Add one
only when a modelled provision names it.
"""
import copy
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

OUT = "ear/part_740/supp1_740_country_groups.catala_en"

# (constructor, description, provision that names it)
EXTRA_DESTINATIONS = [
    ("CrimeaRegionOfUkraine",
     "Temporarily occupied Crimea region of Ukraine", "§ 734.9(f)"),
    ("DnrRegionOfUkraine",
     "So-called Donetsk People's Republic (DNR) region of Ukraine", "§ 740.2(a)(6)"),
    ("LnrRegionOfUkraine",
     "So-called Luhansk People's Republic (LNR) region of Ukraine", "§ 740.2(a)(6)"),
    ("HongKong", "Hong Kong",
     "§ 740.2(a)(12), (a)(13), (a)(19), (a)(20)"),
]

# Footnote 4 to the Country Group A table (see the module docstring).
CRIMEA_FOOTNOTE = ("the designations for Ukraine also apply to the Crimea "
                   "region of Ukraine")
CRIMEA = "CrimeaRegionOfUkraine"

# Rows of the tables that are never a destination: an export is from the
# United States, so it gets no constructor (the A table lists it as a member
# of the regimes).
NOT_DESTINATIONS = {"United States"}


def text(e):
    return " ".join("".join(e.itertext()).split())


def text_without_sup(e):
    """Text of an element with its <sup> footnote markers removed."""
    e = copy.deepcopy(e)
    for parent in e.iter():
        for child in list(parent):
            if child.tag == "sup":
                tail = child.tail
                parent.remove(child)
                if tail:  # keep text that followed the marker
                    parent.text = (parent.text or "") + tail
    return text(e)


# Chart spellings that differ from the Country Group tables' spelling.
CHART_ALIASES = {
    "Congo (Democratic Republic of the)": "Congo (Democratic Republic of)",
}


def ident(name):
    """Turn a table country name into a Catala constructor name."""
    name = CHART_ALIASES.get(name, name)
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    special = {
        "China (PRC)": "China",
        "Korea, North": "NorthKorea",
        "Korea, South": "SouthKorea",
        "Congo (Republic of the)": "CongoRepublic",
        "Congo (Democratic Republic of)": "CongoDemocraticRepublic",
        "South Sudan, Republic of": "SouthSudan",
    }
    if name in special:
        return special[name]
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z]+", name) if w)


# Country Group B spellings that differ from the other tables' and the
# Country Chart's spelling of the same country. "Cote d'lvoire" (with a
# lower-case L) is the list's own typo; "Seycheles" is the chart's.
B_ALIASES = {
    "The Bahamas": "Bahamas, The",
    "Bosnia & Herzegovina": "Bosnia and Herzegovina",
    "Cote d'lvoire": "Cote d'Ivoire",
    "Micronesia, Federated States of": "Micronesia (Federated State of)",
    "Saint Kitts & Nevis": "St. Kitts and Nevis",
    "Saint Lucia": "St. Lucia",
    "Saint Vincent and the Grenadines": "St. Vincent and the Grenadines",
    "Sao Tome & Principe": "Sao Tome and Principe",
    "Seychelles": "Seycheles",
    "Trinidad & Tobago": "Trinidad and Tobago",
}


def group_b(root):
    """Names in the Country Group B list, mapped through B_ALIASES."""
    names, in_b = [], False
    for e in root.iter():
        if e.tag == "HD1":
            in_b = text(e).startswith("Country Group B")
        elif in_b and e.tag == "LI":
            name = text(e)
            names.append(B_ALIASES.get(name, name))
    if not names:
        sys.exit("Country Group B list not found")
    return names


def group_code(header):
    m = re.search(r"\[([ADE]):\s*(\d)\]", header)
    return f"{m.group(1)}{m.group(2)}" if m else None


def chart_table(path):
    """The Commerce Country Chart table in a Part 738 snapshot."""
    root = ET.parse(path).getroot()
    app = next(d for d in root.iter() if d.get("TYPE") == "APPENDIX"
               and d.get("N", "").startswith("Supplement No. 1 to Part 738"))
    return next(app.iter("TABLE"))


def chart_countries(path):
    return [text_without_sup(tr.find("TD"))
            for tr in chart_table(path).find("TBODY").findall("TR")]


def main(path, date, chart_path=None):
    root = ET.parse(path).getroot()
    members = {}  # group code -> list of country names
    countries = []  # rows of the D and E tables, in order
    a_rows = []     # rows of the A table not in the D or E tables
    notes = []
    tables = []
    for table in root.iter("TABLE"):
        headers = [text(th) for th in table.iter("TH")]
        codes = [group_code(h) for h in headers[1:]]
        if not codes or not all(codes):
            continue  # Country Group B table: not generated yet
        tables.append((codes, table))
    # D and E first, so the Country enumeration keeps its order; then A.
    tables.sort(key=lambda ct: ct[0][0].startswith("A"))
    for codes, table in tables:
        is_a = codes[0].startswith("A")
        for c in codes:
            members.setdefault(c, [])
        for tr in table.find("TBODY").iter("TR"):
            cells = [text(td) for td in tr.findall("TD")]
            name = text_without_sup(tr.find("TD"))
            if name in NOT_DESTINATIONS:
                continue
            if is_a:
                if name not in countries and name not in a_rows:
                    a_rows.append(name)
            elif name not in countries:
                countries.append(name)
            for code, mark in zip(codes, cells[1:]):
                if mark.strip().upper() == "X":
                    members[code].append(name)
        foot = table.find("TFOOT")
        if foot is not None:
            notes.append(text(foot))
    members["B"] = [n for n in group_b(root) if n not in NOT_DESTINATIONS]
    if not any(CRIMEA_FOOTNOTE in n for n in notes):
        sys.exit("footnote 4 to Country Group A (Crimea takes Ukraine's "
                 "designations) not found: check CRIMEA_FOOTNOTE")
    crimea_groups = sorted(g for g, ns in members.items() if "Ukraine" in ns)

    groups = sorted(members)
    L = []
    w = L.append
    w("# Supplement No. 1 to Part 740 — Country Groups (A, B, D and E; C is reserved)\n")
    w("> Module Supp1_740_country_groups\n")
    w(f"GENERATED by `tools/gen_country_groups.py` from the eCFR snapshot of {date}.")
    w("Do not edit by hand: change the generator or the snapshot and regenerate.\n")
    w("Footnotes to the source tables, quoted:\n")
    for n in notes:
        w(f"{n}\n")
    w("Footnote 4 to the A table, which covers the whole supplement, is applied:")
    w("the Crimea region of Ukraine is put")
    w("in every group Ukraine is in"
      + (f" ({', '.join(g[0] + (':' + g[1:] if g[1:] else '') for g in crimea_groups)})." if crimea_groups
         else " (none)."))
    w("")
    w("```catala-metadata")
    w("declaration enumeration Country:")
    for name in countries:
        w(f"  -- {ident(name)}  # {name}")
    known = {ident(n) for n in countries}
    if chart_path:
        extra = [n for n in chart_countries(chart_path) if ident(n) not in known]
        w("  ## In the Commerce Country Chart (Supp. 1 to Part 738) but in no")
        w("  ## generated Country Group table.")
        for name in extra:
            w(f"  -- {ident(name)}  # {name}")
        known |= {ident(n) for n in extra}
    a_only = [n for n in a_rows if ident(n) not in known]
    if a_only:
        w("  ## In the Country Group A table only.")
        for name in a_only:
            w(f"  -- {ident(name)}  # {name}")
    w("  ## Not in Supp. 1 to Part 740; named by a provision. In no group.")
    for cons, desc, cite in EXTRA_DESTINATIONS:
        w(f"  -- {cons}  # {desc} ({cite})")
    w("  ## Any destination not named above. § 738.3(b): a territory,")
    w("  ## possession, dependency or department of a listed country takes")
    w("  ## that country's row; enter the country, not OtherCountry.")
    w("  -- OtherCountry")
    unknown = [n for n in members["B"] if ident(n) not in known]
    if unknown:
        sys.exit(f"Country Group B names with no constructor: {unknown}; "
                 "add them to B_ALIASES")
    w("")
    w("declaration enumeration CountryGroup:")
    for g in groups:
        w(f"  -- {g}")
    w("")
    for g in groups:
        w(f"declaration in_{g.lower()} content boolean")
        w("  depends on c content Country")
        w("  equals")
        w("    match c with pattern")
        for name in members[g]:
            w(f"    -- {ident(name)}: true")
        if g in crimea_groups:
            w(f"    -- {CRIMEA}: true  # footnote 4 to the A table")
        w("    -- anything: false")
        w("")
    w("declaration in_country_group content boolean")
    w("  depends on c content Country, g content CountryGroup")
    w("  equals")
    w("    match g with pattern")
    for g in groups:
        w(f"    -- {g}: in_{g.lower()} of c")
    w("```")
    with open(OUT, "w") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {OUT}: {len(countries)} countries, groups {groups}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
