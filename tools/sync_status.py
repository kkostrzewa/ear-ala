#!/usr/bin/env python3
"""Write the sync status file: how much of the EAR the model implements, and
whether its quotes still match the eCFR. ear-ala-web displays it.

Usage:
  python3 tools/sync_status.py status --output FILE [--previous FILE]
  python3 tools/sync_status.py words        # after moving to a new snapshot

`status` writes FILE in every case. Exit status: 0 the check gave a result (in
sync or drifted), 3 the eCFR API failed, 1 anything else went wrong; after 1 or
3 the state is "unknown" and the last successful check is carried over from
--previous. The fields are explained in README.md, "Sync status file".

`words` counts the words of every section in Parts 730 to 774 as of the pinned
date and writes them next to the snapshot, so coverage needs no network.

This differs from `sync_check.py check --online`, which is left as it is:
  * a section amended without changing any quote is listed, but is not drift;
  * a generated table is compared with today's text, not only by date;
  * a removed section is drift, not an API failure.
"""
import argparse
import contextlib
import datetime
import glob
import io
import json
import os
import re
import subprocess
import sys
import tomllib
import traceback
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_check as sc  # noqa: E402

SCHEMA_VERSION = 1
PARTS = range(730, 775)
SCOPE_NOTE = (
    "Covers only the text the model quotes, not the Commerce Control List "
    "(Part 774). A new section or paragraph that the model does not quote is "
    "not detected as drift. No person has reviewed the code against the "
    "regulation. " + sc.DISCLAIMER)


def pinned_date():
    with open("VERSION.md", encoding="utf-8") as f:
        m = re.search(r"as\s+of\s+(\d{4}-\d{2}-\d{2})", f.read())
    if not m:
        raise ValueError("no 'as of YYYY-MM-DD' in VERSION.md")
    return m.group(1)


def words_file(date):
    return f"source/ecfr/{date}/section_words.json"


# ---------------------------------------------------------------- coverage

def section_words(xml_bytes):
    """Part -> words in its sections (<DIV8>), headings and source notes
    included. Supplements (<DIV9>) are not counted."""
    out = {}
    for part in ET.fromstring(xml_bytes).iter("DIV5"):
        n = part.get("N", "")
        if n.isdigit() and int(n) in PARTS:
            out[n] = sum(len("".join(s.itertext()).split())
                         for s in part.iter("DIV8"))
    return out


def manifests():
    """Yields (directory, manifest, sources by id, default source id)."""
    for path in sorted(glob.glob("ear/**/sync.toml", recursive=True)):
        with open(path, "rb") as f:
            m = tomllib.load(f)
        srcs = m["source"] if isinstance(m["source"], list) else [m["source"]]
        yield os.path.dirname(path), m, {s["id"]: s for s in srcs}, srcs[0]["id"]


def quoted_paragraphs():
    """Yields (paragraph entry, its source, its quote)."""
    for base, m, srcs, default in manifests():
        parsed = {}
        for p in m.get("paragraph", []):
            if p["file"] not in parsed:
                parsed[p["file"]] = sc.quotes(os.path.join(base, p["file"]))
            yield p, srcs[p.get("source", default)], parsed[p["file"]][p["cite"]]


def coverage(date):
    """(implemented %, quoted %) of section text. Quotes from supplements are
    left out, as the total is."""
    with open(words_file(date), encoding="utf-8") as f:
        total = sum(json.load(f)["parts"].values())
    implemented = quoted = 0
    for p, src, quote in quoted_paragraphs():
        if src.get("section"):
            n = len(quote.split())
            quoted += n
            implemented += n if p["status"] == "implemented" else 0
    return (round(100 * implemented / total, 1), round(100 * quoted / total, 1))


# ------------------------------------------------------------------- drift

def latest_version(src, today):
    """The latest version eCFR lists for a section or appendix up to `today`,
    as (date, removed), or (None, True) if it lists none."""
    q = {"part": src["part"]}
    if src.get("section"):
        q["section"] = src["section"]
    ident = src.get("section") or src["appendix"]
    url = f"{sc.ECFR}/versions/title-15.json?{urllib.parse.urlencode(q)}"
    try:
        vs = [v for v in sc.fetch_json(url)["content_versions"]
              if v["identifier"] == ident and v["date"] <= today]
        if not vs:
            return None, True
        last = max(v["date"] for v in vs)
        return last, all(v.get("removed") for v in vs if v["date"] == last)
    except (KeyError, TypeError, AttributeError) as e:
        raise sc.EcfrError(f"unexpected answer from {url}: {e!r}") from e


def appendix_text(xml_bytes, appendix):
    """The text of one supplement, without its source note (<CITA>), which
    changes with every amendment."""
    root = ET.fromstring(xml_bytes)
    div = next((d for d in root.iter("DIV9") if d.get("N") == appendix), None)
    if div is None:
        raise ValueError(f"no {appendix} in the XML")
    for parent in list(div.iter()):
        for child in list(parent):
            if child.tag == "CITA":
                parent.remove(child)
    return sc.normalize(" ".join(div.itertext()))


def current_appendix(today, src):
    q = urllib.parse.urlencode({"part": src["part"], "appendix": src["appendix"]})
    url = f"{sc.ECFR}/full/{today}/title-15.xml?{q}"
    try:
        return appendix_text(sc.fetch(url), src["appendix"])
    except (ET.ParseError, ValueError) as e:
        raise sc.EcfrError(f"unusable XML from {url}: {e}") from e


def drift(today):
    """Compare every quote and generated table with eCFR as of `today`."""
    paras, tables, amended, dates = [], [], [], []

    def note_change(src, latest):
        # A date no later than the version we pinned cannot be when the text
        # moved away from our quote, so it gives no number of days.
        if latest and latest > src["ecfr_amended"]:
            dates.append(latest)

    by_source = {}
    for p, src, quote in quoted_paragraphs():
        key = (src["part"], src.get("section") or src["appendix"])
        by_source.setdefault(key, (src, []))[1].append((p["cite"], quote))
    for (_, name), (src, quotes) in by_source.items():
        latest, removed = latest_version(src, today)
        if removed:
            changed = [cite for cite, _ in quotes]
        else:
            now = sc.current_paragraphs(today, src["part"], src.get("section"),
                                        src.get("appendix"))
            changed = [c for c, q in quotes if sc.normalize(q) not in now]
        if changed:
            paras += changed
            note_change(src, latest)
        elif latest > src["ecfr_amended"]:
            amended.append(name)

    seen = set()
    for _, m, _, _ in manifests():
        for g in m.get("generated", []):
            if g["appendix"] in seen:
                continue
            seen.add(g["appendix"])
            latest, removed = latest_version(g, today)
            if not removed:
                with open(g["source_file"], "rb") as f:
                    pinned = appendix_text(f.read(), g["appendix"])
            if removed or current_appendix(today, g) != pinned:
                tables.append(g["appendix"])
                note_change(g, latest)
            elif latest > g["ecfr_amended"] and g["appendix"] not in amended:
                amended.append(g["appendix"])
    amended = [a for a in amended if a not in tables]

    day = datetime.date.fromisoformat
    return {
        "state": "drifted" if paras or tables else "in_sync",
        "ecfr_date_checked": today,
        "days_out_of_date":
            max((day(today) - day(d)).days for d in dates) if dates else None,
        "changed_paragraphs": paras,
        "changed_tables": tables,
        "amended_without_quote_change": amended,
    }


# ------------------------------------------------------------- status file

RESULT = ("state", "ecfr_date_checked", "days_out_of_date",
          "changed_paragraphs", "changed_tables",
          "amended_without_quote_change", "pinned_date", "model_commit")


def last_result(previous):
    """The last successful result a status file knows of, or None."""
    if previous.get("state") in ("in_sync", "drifted"):
        return {k: previous.get(k) for k in RESULT}
    return previous.get("last_successful_result")


def read_previous(path):
    """An unreadable or absent file means that no earlier check is known."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def offline_check():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = sc.check(False)
    if rc:
        bad = [x for x in out.getvalue().splitlines() if not x.endswith("in_sync")]
        raise ValueError("the offline sync check fails:\n" + "\n".join(bad))


def status(previous, run_date, commit, commit_date):
    """Returns (the status, exit status)."""
    d = {
        "schema_version": SCHEMA_VERSION,
        "state": "unknown",
        "implemented_percent": None,
        "quoted_percent": None,
        "pinned_date": None,
        "ecfr_date_checked": None,
        "last_successful_check": previous.get("last_successful_check"),
        "days_out_of_date": None,
        "changed_paragraphs": [],
        "changed_tables": [],
        "amended_without_quote_change": [],
        "last_successful_result": last_result(previous),
        "model_commit": commit,
        "model_commit_date": commit_date,
        "scope_note": SCOPE_NOTE,
    }
    try:
        d["pinned_date"] = pinned_date()
        d["implemented_percent"], d["quoted_percent"] = coverage(d["pinned_date"])
        offline_check()
        d.update(drift(sc.current_date()))
    except sc.EcfrError as e:
        print(f"ERROR: eCFR API failure, no conclusion about the law: {e}",
              file=sys.stderr)
        return d, 3
    except Exception:  # whatever went wrong, never leave "in sync" standing
        traceback.print_exc()
        return d, 1
    d["last_successful_check"] = run_date
    d["last_successful_result"] = None
    return d, 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("--output", required=True)
    s.add_argument("--previous")
    sub.add_parser("words")
    a = ap.parse_args(argv)
    if a.cmd == "words":
        date = pinned_date()
        parts = section_words(sc.fetch(
            f"{sc.ECFR}/full/{date}/title-15.xml?subtitle=B&chapter=VII"))
        with open(words_file(date), "w", encoding="utf-8") as f:
            json.dump({"date": date, "parts": parts}, f, indent=1)
            f.write("\n")
        print(f"{words_file(date)}: {sum(parts.values())} words")
        return 0
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    d, rc = status(read_previous(a.previous), today, git("rev-parse", "HEAD"),
                   git("log", "-1", "--format=%cs"))
    with open(a.output, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(d, indent=1, ensure_ascii=False))
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
