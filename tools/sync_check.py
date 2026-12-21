#!/usr/bin/env python3
"""Check that the regulation text quoted in the Catala files, the code under it,
and the eCFR are still in step.

Usage:
  python3 tools/sync_check.py hashes FILE.catala_en   # print quote and code hashes
  python3 tools/sync_check.py check                   # offline checks
  python3 tools/sync_check.py check --online          # also compare with eCFR today

Conventions this relies on:
  * Each quoted paragraph sits under a heading "#### § <cite>" and is the
    first paragraph after that heading. Commentary may follow it.
  * The code under a quote is every fenced code block after its heading and
    before the next heading of any level. Code under any other heading is the
    file's "unquoted" code (types, shared scopes, helpers).
  * Each Part directory has a sync.toml manifest (see PLAN.md for its fields).

What is hashed, and the state a change shows up as:
  quote under a § heading          text_hash      quote_edited
  code under a § heading           code_hash      code_changed
  a file's unquoted code           [[code]]       unquoted_code_changed
  a generated file, whole          output_hash    output_changed
  a generated file's source XML    source_hash    source_replaced
Code is compared with whitespace collapsed, so reflowing it is not a change;
editing a comment inside a code block is.

States reported per paragraph:
  in_sync            nothing to do
  quote_edited       the quote in the .catala_en file no longer matches text_hash
  not_in_snapshot    the quote is not found word for word in the pinned snapshot
  code_unreviewed    the code was last reviewed against a different text_hash
  code_changed       the code under the quote differs from code_hash, the
                     code as last reviewed (or code_hash is missing)
  unquoted_code_changed  a file's code outside any quote differs from its
                     [[code]] entry
  unquoted_code_untracked  a hand-written file has code outside any quote
                     and no [[code]] entry
  output_changed     a generated file differs from its output_hash
  law_changed        (--online) the quote is no longer in the current eCFR text
  amended_since      (--online) eCFR records an amendment after ecfr_amended;
                     the quote may still match, but the section needs a look
  dependency_changed something this entry depends_on, directly or through
                     other entries, is not in sync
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


ANY_HEADING = re.compile(r"^#{1,6} ")
FENCE_OPEN = re.compile(r"^```\S")


def parse(path):
    """Split a Catala file into quotes and code.

    Returns (quotes, code, unquoted):
      quotes    cite -> first paragraph under each '#### § cite' heading
      code      cite -> the code under that heading, as one string
      unquoted  the code under no '#### §' heading, as one string
    Lines inside a code fence are code, even if they start with '#'.
    """
    quotes, code, unquoted = {}, {}, []
    owner = None  # cite whose section we are in, or None
    want_quote, buf = False, []
    in_fence = False
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    for line in lines:
        if in_fence:
            if line.strip() == "```":
                in_fence = False
            else:
                (code[owner] if owner else unquoted).append(line)
            continue
        if FENCE_OPEN.match(line):
            in_fence = True
            if want_quote and buf:
                quotes[owner] = "".join(buf)
            want_quote, buf = False, []
            continue
        if ANY_HEADING.match(line):
            if want_quote and buf:
                quotes[owner] = "".join(buf)
            m = HEADING.match(line)
            owner = m.group(1) if m else None
            if owner is not None:
                code[owner] = []
            want_quote, buf = owner is not None, []
            continue
        if want_quote:
            if line.strip():
                buf.append(line)
            elif buf:
                quotes[owner] = "".join(buf)
                want_quote, buf = False, []
    if want_quote and buf:
        quotes[owner] = "".join(buf)
    return quotes, {c: "".join(v) for c, v in code.items()}, "".join(unquoted)


def quotes(path):
    """Map cite -> first paragraph under each '#### § cite' heading."""
    return parse(path)[0]


def file_hash(path):
    with open(path, "rb") as f:
        return "sha256:" + hashlib.sha256(f.read()).hexdigest()[:16]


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
        parsed = {}

        def parsed_file(name):
            if name not in parsed:
                parsed[name] = parse(os.path.join(base, name))
            return parsed[name]

        for p in m.get("paragraph", []):
            sid = p.get("source", sources[0]["id"])
            fq, fc, _ = parsed_file(p["file"])
            q = fq.get(p["cite"])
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
            if q is not None and digest(fc.get(p["cite"], "")) != p.get("code_hash"):
                st.append("code_changed")
            states[p["cite"]] = st
            entries.append(p)
        for c in m.get("code", []):
            key = "code:" + c["file"]
            st = []
            if digest(parsed_file(c["file"])[2]) != c.get("code_hash"):
                st.append("unquoted_code_changed")
            states[key] = st
            entries.append({**c, "id": key})
        # A hand-written file with code under no quote must have a [[code]]
        # entry, so that code cannot change unnoticed.
        tracked = {c["file"] for c in m.get("code", [])}
        generated = {g["file"] for g in m.get("generated", [])}
        for path in sorted(glob.glob(os.path.join(base, "*.catala_en"))):
            name = os.path.basename(path)
            if name in tracked or name in generated:
                continue
            if parsed_file(name)[2].strip():
                states["code:" + name] = ["unquoted_code_untracked"]
        for g in m.get("generated", []):
            st = []
            h = "sha256:" + hashlib.sha256(open(g["source_file"], "rb").read()).hexdigest()[:16]
            if h != g["source_hash"]:
                st.append("source_replaced")
            if file_hash(os.path.join(base, g["file"])) != g.get("output_hash"):
                st.append("output_changed")
            if online:
                latest = latest_version(g["part"], appendix=g["appendix"])
                if latest and latest > g["ecfr_amended"]:
                    st.append("amended_since")
            states[g["id"]] = st
            entries.append(g)
    propagate(entries, states)
    for key, st in states.items():
        label = ", ".join(st) if st else "in_sync"
        print(f"{key:28} {label}")
        problems += bool(st)
    problems += check_disclaimer()
    return 1 if problems else 0


def propagate(entries, states):
    """Mark every entry that depends on an out-of-sync entry, directly or
    through a chain of depends_on, as dependency_changed."""
    deps = {e.get("cite", e.get("id")): e.get("depends_on", []) for e in entries}
    changed = True
    while changed:
        changed = False
        for key, ds in deps.items():
            if "dependency_changed" in states[key]:
                continue
            if any(states.get(d) for d in ds):
                states[key].append("dependency_changed")
                changed = True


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
        qs, code, unquoted = parse(sys.argv[2])
        print(f"{'cite':32} {'text_hash':24} code_hash")
        for cite, q in qs.items():
            print(f"{cite:32} {digest(q):24} {digest(code.get(cite, ''))}")
        print(f"{'(unquoted code)':32} {'':24} {digest(unquoted)}")
        print(f"{'(whole file)':32} {'':24} {file_hash(sys.argv[2])}")
        return 0
    if len(sys.argv) >= 2 and sys.argv[1] == "check":
        return check("--online" in sys.argv)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
