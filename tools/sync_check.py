#!/usr/bin/env python3
"""Check that the regulation text quoted in the Catala files, the code under it,
and the eCFR are still in step.

Usage:
  python3 tools/sync_check.py hashes FILE.catala_en   # print the hash of each quote
  python3 tools/sync_check.py check                   # offline checks
  python3 tools/sync_check.py check --online          # also compare with eCFR today

Conventions this relies on:
  * Each quoted paragraph sits under a heading "#### § <cite>" and is the
    first paragraph after that heading. Commentary may follow it.
  * Each Part directory has a sync.toml manifest (see PLAN.md for its fields).

States reported per paragraph:
  in_sync            nothing to do
  quote_edited       the quote in the .catala_en file no longer matches text_hash
  not_in_snapshot    the quote is not found word for word in the pinned snapshot
  code_unreviewed    the code was last reviewed against a different text_hash
  law_changed        (--online) the quote is no longer in the current eCFR text
  amended_since      (--online) eCFR records an amendment after ecfr_amended;
                     the quote may still match, but the section needs a look
  dependency_changed something this paragraph depends_on is not in sync
"""
import glob
import hashlib
import json
import os
import re
import sys
import tomllib
import urllib.request
import xml.etree.ElementTree as ET

ECFR = "https://www.ecfr.gov/api/versioner/v1"
HEADING = re.compile(r"^#### § (.+?)\s*$")


def normalize(s):
    s = s.replace("\u2018", "'").replace("\u2019", "'").replace("`", "'")
    return " ".join(s.split())


def digest(s):
    return "sha256:" + hashlib.sha256(normalize(s).encode()).hexdigest()[:16]


def quotes(path):
    """Map cite -> first paragraph under each '#### § cite' heading."""
    out, cite, buf = {}, None, []
    for line in open(path, encoding="utf-8"):
        m = HEADING.match(line)
        if m:
            cite, buf = m.group(1), []
            continue
        if cite is None:
            continue
        if line.strip():
            buf.append(line)
        elif buf:
            out[cite] = "".join(buf)
            cite, buf = None, []
    if cite and buf:
        out[cite] = "".join(buf)
    return out


def paragraphs(xml_bytes):
    """Quotable units of a snapshot: each <P>, and each table footnote.

    A table footnote is a cell of a <TFOOT>, which begins with its number in
    <sup>. The quote leaves the number out (it is in the heading), so it is
    compared with the cell's text without its <sup> markers.
    """
    root = ET.fromstring(xml_bytes)
    out = {normalize("".join(p.itertext())) for p in root.iter("P")}
    for foot in root.iter("TFOOT"):
        for td in foot.iter("TD"):
            parts = [td.text or ""]
            for child in td:
                if child.tag != "sup":
                    parts.append("".join(child.itertext()))
                parts.append(child.tail or "")
            out.add(normalize("".join(parts)))
    return out


def fetch(url):
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            import gzip
            data = gzip.decompress(data)
    return data


def latest_version(part, section=None, appendix=None):
    q = f"part={part}" + (f"&section={section}" if section else "")
    d = json.loads(fetch(f"{ECFR}/versions/title-15.json?{q}"))["content_versions"]
    if appendix:
        d = [v for v in d if v.get("identifier") == appendix]
    return max(v["date"] for v in d) if d else None


def check(online):
    problems = 0
    states = {}
    manifests = sorted(glob.glob("ear/**/sync.toml", recursive=True))
    entries = []
    for mpath in manifests:
        base = os.path.dirname(mpath)
        m = tomllib.load(open(mpath, "rb"))
        # A Part may quote several sections: [[source]], one per section.
        # Each paragraph names its section in `source`; the first is the default.
        sources = m["source"] if isinstance(m["source"], list) else [m["source"]]
        snap_paras, current_paras = {}, {}
        for src in sources:
            snap_paras[src["id"]] = paragraphs(open(src["snapshot_file"], "rb").read())
            if online and "section" in src:
                latest = latest_version(src["part"], src.get("section"))
                if latest and latest > src["ecfr_amended"]:
                    states[src["id"]] = ["amended_since"]
                today = fetch(f"{ECFR}/full/{latest}/title-15.xml?part={src['part']}&section={src['section']}")
                current_paras[src["id"]] = paragraphs(today)
        for p in m.get("paragraph", []):
            sid = p.get("source", sources[0]["id"])
            q = quotes(os.path.join(base, p["file"])).get(p["cite"])
            st = []
            if q is None:
                st.append("quote_missing")
            else:
                if digest(q) != p["text_hash"]:
                    st.append("quote_edited")
                if normalize(q) not in snap_paras[sid]:
                    st.append("not_in_snapshot")
                if sid in current_paras and normalize(q) not in current_paras[sid]:
                    st.append("law_changed")
            if p.get("code_reviewed_against") != p["text_hash"] and p.get("status") == "implemented":
                st.append("code_unreviewed")
            states[p["cite"]] = st
            entries.append(p)
        for g in m.get("generated", []):
            st = []
            h = "sha256:" + hashlib.sha256(open(g["source_file"], "rb").read()).hexdigest()[:16]
            if h != g["source_hash"]:
                st.append("source_replaced")
            if online:
                latest = latest_version(g["part"], appendix=g["appendix"])
                if latest and latest > g["ecfr_amended"]:
                    st.append("amended_since")
            states[g["id"]] = st
            entries.append(g)
    for e in entries:
        key = e.get("cite", e.get("id"))
        for dep in e.get("depends_on", []):
            if states.get(dep):
                states[key].append("dependency_changed")
                break
    for key, st in states.items():
        label = ", ".join(st) if st else "in_sync"
        print(f"{key:28} {label}")
        problems += bool(st)
    problems += check_disclaimer()
    return 1 if problems else 0


# The project must always say that it is not legal advice. Do not remove this
# check or the sentence it looks for.
DISCLAIMER = "This project is not legal advice."
DISCLAIMER_FILES = ("README.md", "NOTICE")


def check_disclaimer():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    missing = 0
    for name in DISCLAIMER_FILES:
        try:
            with open(os.path.join(root, name), encoding="utf-8") as f:
                ok = DISCLAIMER in normalize(f.read().replace(">", " "))
        except FileNotFoundError:
            ok = False
        print(f"{'disclaimer ' + name:28} {'in_sync' if ok else 'missing'}")
        missing += not ok
    return missing


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "hashes":
        for cite, q in quotes(sys.argv[2]).items():
            print(f"{cite:28} {digest(q)}")
        return 0
    if len(sys.argv) >= 2 and sys.argv[1] == "check":
        return check("--online" in sys.argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
