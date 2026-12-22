#!/usr/bin/env python3
"""Check that the regulation text quoted in the Catala files, the code under it,
and the eCFR are still in step.

Usage:
  python3 tools/sync_check.py hashes FILE.catala_en   # print quote and code hashes
  python3 tools/sync_check.py check                   # offline checks
  python3 tools/sync_check.py check --online          # also compare with eCFR today

Exit status: 0 all in sync, 1 something out of sync, 3 the eCFR API could
not be reached or gave an unusable answer (after retries), so nothing could
be concluded about the law. 2 is a usage error.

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
  not_in_ecfr        (--online) eCFR marks the section or appendix as removed,
                     or lists no version of it: it was removed or renumbered,
                     or the manifest names it wrongly. Also reported for each
                     paragraph quoted from it
  ecfr_amended_missing  (--online) a [[source]] has no ecfr_amended to
                     compare with
  no_online_check    (--online) a [[source]] names neither a section nor an
                     appendix, so it cannot be looked up
  dependency_changed something this entry depends_on, directly or through
                     other entries, is not in sync
"""
import glob
import hashlib
import json
import os
import re
import sys
import time
import tomllib
import urllib.error
import urllib.parse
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
    """Quotable units of a snapshot: each <P>, each <PSPACE> (the text of an
    <EXAMPLE>, without its <HED> heading), each table footnote, each
    <EXTRACT> block, and each table body.

    A table footnote is a cell of a <TFOOT>, which begins with its number in
    <sup>. The quote leaves the number out (it is in the heading), so it is
    compared with the cell's text without its <sup> markers.

    An <EXTRACT> (a list set off from the text, such as the CCL categories in
    § 738.2(a)) is one unit: the text of its lines in order. A table body is
    one unit: the text of every cell of its body rows (not header cells, not
    the footnotes), row by row. In the quote, each line or row may sit on a
    line of its own; whitespace is normalized away.
    """
    root = ET.fromstring(xml_bytes)
    out = {normalize("".join(p.itertext())) for p in root.iter("P")}
    out |= {normalize("".join(p.itertext())) for p in root.iter("PSPACE")}
    for ex in root.iter("EXTRACT"):
        out.add(normalize(" ".join("".join(c.itertext()) for c in ex)))
    for table in root.iter("TABLE"):
        bodies = list(table.iter("TBODY")) or [table]
        cells = [" ".join("".join(td.itertext()) for td in tr.findall("TD"))
                 for body in bodies for tr in body.iter("TR")
                 if tr not in {r for f in table.iter("TFOOT") for r in f.iter("TR")}]
        text = normalize(" ".join(c for c in cells if c.strip()))
        if text:
            out.add(text)
    for foot in root.iter("TFOOT"):
        for td in foot.iter("TD"):
            parts = [td.text or ""]
            for child in td:
                if child.tag != "sup":
                    parts.append("".join(child.itertext()))
                parts.append(child.tail or "")
            out.add(normalize("".join(parts)))
    return out


class EcfrError(Exception):
    """The eCFR API could not be reached, or its answer could not be used.
    Says nothing about whether the law changed."""


RETRIES = 4          # attempts per request
BACKOFF = 5          # seconds before the 2nd attempt; doubles each time
sleep = time.sleep   # replaced in tests


def _fetch_once(url):
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            import gzip
            data = gzip.decompress(data)
    return data


def fetch(url):
    """GET url, retrying network errors, 429 and 5xx. Raises EcfrError."""
    for attempt in range(1, RETRIES + 1):
        try:
            return _fetch_once(url)
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code} {e.reason}"
            if e.code != 429 and e.code < 500:
                raise EcfrError(f"{err} for {url}") from e
        except (urllib.error.URLError, OSError, EOFError) as e:
            # URLError, timeouts, resets, a truncated gzip stream
            err = f"{type(e).__name__}: {e}"
        if attempt < RETRIES:
            print(f"eCFR request failed ({err}); retry {attempt} of {RETRIES - 1}",
                  file=sys.stderr)
            sleep(BACKOFF * 2 ** (attempt - 1))
    raise EcfrError(f"{err} for {url}, after {RETRIES} attempts")


def fetch_json(url):
    try:
        return json.loads(fetch(url))
    except ValueError as e:
        raise EcfrError(f"unreadable JSON from {url}: {e}") from e


def versions(part, section=None, appendix=None):
    """The versions eCFR lists for one section or appendix."""
    q = {"part": part, **({"section": section} if section else {})}
    url = f"{ECFR}/versions/title-15.json?{urllib.parse.urlencode(q)}"
    try:
        return [{"date": v["date"], "issue_date": v.get("issue_date") or "",
                 "removed": bool(v.get("removed"))}
                for v in fetch_json(url)["content_versions"]
                if v["identifier"] == (section or appendix)]
    except (KeyError, TypeError, AttributeError) as e:
        raise EcfrError(f"unexpected answer from {url}: {e!r}") from e


def in_force(vs, today):
    """The version in force on `today`, as (date, removed), or (None, True) if
    there is none. eCFR keeps listing a removed section, with a last version
    marked removed, but answers 404 for its text. That version can have the
    same date as the one before it (§ 742.10), so the later issue decides. If
    that is a tie too, the section counts as not removed, and asking for its
    text settles it."""
    past = [v for v in vs if v["date"] <= today]
    if not past:
        return None, True
    last = max(past, key=lambda v: (v["date"], v["issue_date"], not v["removed"]))
    return last["date"], last["removed"]


def current_date():
    """The date up to which eCFR's Title 15 is current. Text is fetched as of
    this date: an amendment can be dated in the future, and eCFR refuses
    dates past this one."""
    url = f"{ECFR}/titles.json"
    try:
        return next(t["up_to_date_as_of"] for t in fetch_json(url)["titles"]
                    if t["number"] == 15)
    except (KeyError, TypeError, StopIteration) as e:
        raise EcfrError(f"unexpected answer from {url}: {e!r}") from e


def current_paragraphs(date, part, section=None, appendix=None):
    q = {"part": part, **({"section": section} if section else {}),
         **({"appendix": appendix} if appendix else {})}
    url = f"{ECFR}/full/{date}/title-15.xml?{urllib.parse.urlencode(q)}"
    try:
        return paragraphs(fetch(url))
    except ET.ParseError as e:
        raise EcfrError(f"unreadable XML from {url}: {e}") from e


def online_source(src, today, states):
    """Check one [[source]] against eCFR. Returns its current paragraphs, or
    None if they could not be looked up (the reason is in states)."""
    st = states.setdefault(src["id"], [])
    section, appendix = src.get("section"), src.get("appendix")
    if not section and not appendix:
        st.append("no_online_check")
        return None
    vs = versions(src["part"], section, appendix)
    if in_force(vs, today)[1]:
        st.append("not_in_ecfr")
        return None
    # Counts a version dated after `today` too: an early warning.
    latest = max(v["date"] for v in vs)
    if "ecfr_amended" not in src:
        st.append("ecfr_amended_missing")
    elif latest > src["ecfr_amended"]:
        st.append("amended_since")
    return current_paragraphs(today, src["part"], section, appendix)


def check(online):
    problems = 0
    states = {}
    manifests = sorted(glob.glob("ear/**/sync.toml", recursive=True))
    entries = []
    today = current_date() if online else None
    for mpath in manifests:
        base = os.path.dirname(mpath)
        m = tomllib.load(open(mpath, "rb"))
        # A Part may quote several sections: [[source]], one per section.
        # Each paragraph names its section in `source`; the first is the default.
        sources = m["source"] if isinstance(m["source"], list) else [m["source"]]
        snap_paras, current_paras = {}, {}
        for src in sources:
            snap_paras[src["id"]] = paragraphs(open(src["snapshot_file"], "rb").read())
            if online:
                cur = online_source(src, today, states)
                if cur is not None:
                    current_paras[src["id"]] = cur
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
            if "not_in_ecfr" in states.get(sid, []):
                st.append("not_in_ecfr")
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
                vs = versions(g["part"], appendix=g["appendix"])
                if in_force(vs, today)[1]:
                    st.append("not_in_ecfr")
                elif max(v["date"] for v in vs) > g["ecfr_amended"]:
                    st.append("amended_since")
            states[g["id"]] = st
            entries.append(g)
    propagate(entries, states)
    for key, st in states.items():
        label = ", ".join(st) if st else "in_sync"
        print(f"{key:28}  {label}")  # two spaces at least: keys can hold one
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
        print(f"{'disclaimer ' + name:28}  {'in_sync' if ok else 'missing'}")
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
        try:
            return check("--online" in sys.argv)
        except EcfrError as e:
            print(f"ERROR: eCFR API failure, no conclusion about the law: {e}",
                  file=sys.stderr)
            return 3
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
