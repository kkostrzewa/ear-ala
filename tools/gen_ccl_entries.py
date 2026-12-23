#!/usr/bin/env python3
"""Generate ear/part_774/supp1_774_entries.json, the text of every entry of the
Commerce Control List (Supplement No. 1 to Part 774), from a pinned eCFR
snapshot.

Usage: python3 tools/gen_ccl_entries.py source/ecfr/<date>/part774_supp1.xml <date>

It holds text only, and says nothing about what an entry requires. The fields
of the file are explained in README.md, "CCL entry text".

It fails, rather than drop or misplace text, on an element it does not know, on
a line set as an entry heading that is not one, and if the text written is not
the whole text of the supplement, in order. Three things are left out: the
source note, eCFR's links to later amendments, and typeface. Superscripts and
subscripts are kept, because 10 to the power of -4 must not read as "10-4".
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_check as sc  # noqa: E402
from sync_status import appendix_text  # noqa: E402

OUT = "ear/part_774/supp1_774_entries.json"
APPENDIX = "Supplement No. 1 to Part 774"
ECCN = re.compile(r"\d[A-E]\d{3}\b")
PLAIN = {"I", "B", "strong", "FR"}
# <E T="..."> by its typeface code.
E_PLAIN = {"01", "03", "04", "05", "8064"}
E_SUP, E_SUB = {"51", "53"}, {"52", "54"}
SUP, SUB, END = "\ue000", "\ue001", "\ue002"


def marked(el):
    """The text of an element, with markers around superscripts and subscripts."""
    out = [el.text or ""]
    for c in el:
        inner = marked(c)
        t = c.get("T")
        if c.tag in ("SU", "sup") or c.tag == "E" and t in E_SUP:
            inner = SUP + inner + END
        elif c.tag == "E" and t in E_SUB:
            inner = SUB + inner + END
        elif c.tag == "br":
            inner = " " + inner
        elif c.tag not in PLAIN and not (c.tag == "E" and t in E_PLAIN):
            raise ValueError(f"unknown element <{c.tag} {c.attrib}> in {el.tag}")
        out += [inner, c.tail or ""]
    return "".join(out)


def rich(el):
    """A string, or a list of strings, {"sup": ...} and {"sub": ...}."""
    s = " ".join(marked(el).split())
    if SUP not in s and SUB not in s:
        return s
    out = []
    for part in re.split(f"([{SUP}{SUB}][^{SUP}{SUB}{END}]*{END})", s):
        if part[:1] in (SUP, SUB):
            out.append({"sup" if part[0] == SUP else "sub": part[1:-1]})
        elif part:
            out.append(part)
    if any(m in r for r in out if isinstance(r, str) for m in (SUP, SUB, END)):
        raise ValueError(f"nested superscript or subscript: {s!r}")
    return out


def plain(r):
    """The text of what rich() returned."""
    return r if isinstance(r, str) else "".join(
        x if isinstance(x, str) else next(iter(x.values())) for x in r)


def only(el, *tags):
    bad = [c.tag for c in el if c.tag not in tags]
    if bad or any((s or "").strip() for s in [el.text, *(c.tail for c in el)]):
        raise ValueError(f"unexpected content in <{el.tag}>: {bad}")
    return list(el)


def table(div):
    (inner,) = only(div, "DIV")
    (tab,) = only(inner, "TABLE")
    out = {}
    for sec in only(tab, "CAPTION", "THEAD", "TBODY", "TFOOT"):
        if sec.tag == "CAPTION":
            key, value = "caption", [rich(p) for p in only(sec, "P")]
        else:
            key = {"THEAD": "head", "TBODY": "body", "TFOOT": "foot"}[sec.tag]
            rows = [only(tr, "TH", "TD") for tr in only(sec, "TR")]
            # Only a footnote may span columns: anywhere else, a cell would
            # end up under the wrong heading.
            if any(c.get("rowspan") or c.get("colspan") and key != "foot"
                   for r in rows for c in r):
                raise ValueError("a table cell spans rows or columns")
            value = [[rich(c) for c in r] for r in rows]
        if key in out:
            raise ValueError(f"two <{sec.tag}> in a table")
        out[key] = value
    # 6D201's rows have a third cell, empty, under a heading of two.
    width = len(out["head"][0])
    if any(len(r) < width or any(r[width:]) for r in out["head"] + out["body"]):
        raise ValueError(f"table rows of different lengths: {out['head']}")
    out["body"] = [r[:width] for r in out["body"]]
    return out


def block(el):
    if el.tag in ("P", "FP", "FP-1", "FP-2"):
        return {"text": rich(el)}
    if el.tag in ("HD1", "HD2", "HD3"):
        return {"heading": rich(el)}
    if el.tag in ("NOTE", "EDNOTE"):
        kids = only(el, "HED", "P", "FP", "FP-1", "PSPACE")
        if [k.tag for k in kids].count("HED") != 1 or kids[0].tag != "HED":
            raise ValueError("a note without one heading, first")
        return {"note": rich(kids[0]), "paragraphs": [rich(k) for k in kids[1:]]}
    if el.tag == "DIV":
        return {"table": table(el)}
    if el.tag == "img":
        only(el)
        return {"image": el.attrib["src"]}
    raise ValueError(f"unknown element <{el.tag}>")


def block_texts(b):
    for key, v in b.items():
        if key in ("text", "heading", "note"):
            yield plain(v)
        elif key == "paragraphs":
            yield from map(plain, v)
        elif key == "table":
            for part in v.values():
                for row in part:
                    yield from map(plain, row if part is not v.get("caption") else [row])


def build(xml_bytes, date):
    root = ET.fromstring(xml_bytes)
    if root.get("N") != APPENDIX:
        raise ValueError(f"not {APPENDIX}")
    entries, other, editorial, order = {}, [], [], []
    title, cur = None, None   # cur: the block list text goes to

    def outside():
        """Start, or go on with, a stretch of text that is under no entry."""
        nonlocal cur
        if not (other and cur is other[-1]["blocks"]):
            other.append({"before": None, "blocks": []})
            cur = other[-1]["blocks"]

    for el in root:
        if el.tag in ("CITA", "XREF"):
            continue
        if el.tag == "HEAD":
            title = rich(el)
            order.append(plain(title))
            continue
        b = block(el)
        order += block_texts(b)
        if el.tag == "EDNOTE":
            editorial.append(b)
            cur = None
            continue
        bold = el.find("B")
        start = ECCN.match("" if bold is None else sc.normalize("".join(bold.itertext())))
        if start and sc.normalize("".join(el.itertext())).startswith(start[0]):
            eccn = start[0]
            # 8D001's heading is set as <FP-1>, every other one as <FP-2>.
            if el.tag not in ("FP-1", "FP-2") or eccn in entries:
                raise ValueError(f"{eccn}: a second heading, or one set as <{el.tag}>")
            if other and other[-1]["before"] is None:
                other[-1]["before"] = eccn
            entries[eccn] = {"heading": b["text"], "blocks": []}
            cur = entries[eccn]["blocks"]
            continue
        # 2B910's "Reason for Control" line is set as a heading in the eCFR.
        if el.tag == "FP-2" and not plain(b["text"]).startswith("Reason for Control:"):
            if not plain(b["text"]).startswith("EAR99 "):
                raise ValueError(f"not an entry heading: {plain(b['text'])[:80]!r}")
            outside()
        elif el.tag == "HD1":
            outside()
        if cur is None:
            raise ValueError(f"text under no heading: {b}")
        cur.append(b)

    # An editorial note that names an entry is shown with it: eCFR says there,
    # for instance, that an amendment to the entry could not be incorporated.
    for n in editorial:
        for eccn in sorted(set(ECCN.findall(" ".join(block_texts(n))))):
            if eccn not in entries:
                raise ValueError(f"an editorial note names {eccn}, which has no entry")
            entries[eccn].setdefault("editorial_notes", []).append(n)

    squeeze = lambda s: "".join(sc.normalize(s).split())  # noqa: E731
    if squeeze(" ".join(order)) != squeeze(appendix_text(xml_bytes, APPENDIX)):
        raise ValueError("the text written is not the text of the supplement")
    return {"disclaimer": sc.DISCLAIMER, "source": f"eCFR, 15 CFR, {APPENDIX}",
            "ecfr_date": date, "title": title, "entries": entries,
            "other_text": other, "editorial_notes": editorial}


def dump(d):
    """JSON with one entry per line, so that a diff shows the entries changed."""
    j = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    parts = []
    for k, v in d.items():
        if k == "entries":
            v = "{\n" + ",\n".join(f"{j(e)}: {j(x)}" for e, x in v.items()) + "\n}"
        elif isinstance(v, list):
            v = "[\n" + ",\n".join(map(j, v)) + "\n]"
        else:
            v = j(v)
        parts.append(f"{j(k)}: {v}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main(path, date):
    with open(path, "rb") as f:
        try:
            d = build(f.read(), date)
        except ValueError as e:
            sys.exit(f"{path}: {e}")
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(dump(d))
    print(f"{OUT}: {len(d['entries'])} entries")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
