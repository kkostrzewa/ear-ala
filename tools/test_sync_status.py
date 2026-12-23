#!/usr/bin/env python3
"""Tests for tools/sync_status.py. Run: python3 -m unittest tools/test_sync_status.py

Each test builds a tiny repository in a temporary directory: one Part with one
quoted section, one quoted supplement and one generated table. eCFR's answers
come from a fake; nothing goes to the network.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sync_check as sc  # noqa: E402
import sync_status as ss  # noqa: E402

PIN, TODAY, RUN = "2026-01-10", "2026-03-31", "2026-04-02"
SECTION = """<DIV8 N="734.1" TYPE="SECTION"><HEAD>§ 734.1 Test.</HEAD>
<P>(a) One two three.</P>
<P>(b) Four <I>five</I>.</P></DIV8>"""
SUPP = """<DIV9 N="Supplement No. 1 to Part 734" TYPE="APPENDIX"><HEAD>Supp</HEAD>
<P>Note text here.</P></DIV9>"""
TABLE = """<DIV9 N="Supplement No. 2 to Part 734" TYPE="APPENDIX"><HEAD>T</HEAD>
<TABLE><TBODY><TR><TD>Chad</TD><TD>X</TD></TR></TBODY></TABLE>
<CITA>[1 FR 1]</CITA></DIV9>"""
CATALA = """# T

#### § 734.1(a)

(a) One two three.

#### § 734.1(b)

(b) Four five.

#### § Supp. 1 note

Note text here.
"""


class StatusTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(tmp.name)
        os.makedirs("ear/part_734")
        os.makedirs(f"source/ecfr/{PIN}")
        self.write("VERSION.md", f"from the eCFR, as\nof {PIN}.")
        self.write(ss.words_file(PIN), json.dumps({"parts": {"734": 40, "736": 10}}))
        for name, xml in (("s", SECTION), ("a", SUPP), ("t", TABLE)):
            self.write(f"{name}.xml", xml)
        self.write("ear/part_734/t.catala_en", CATALA)
        self.write("ear/part_734/gen.catala_en", "generated\n")
        empty = sc.digest("")
        m = ""
        for i, where in (("s", 'section = "734.1"'),
                         ("a", 'appendix = "Supplement No. 1 to Part 734"')):
            m += (f'[[source]]\nid = "{i}"\npart = "734"\n{where}\n'
                  f'snapshot_file = "{i}.xml"\necfr_amended = "2025-05-05"\n')
        for cite, src, st, q in (("734.1(a)", "s", "implemented", "(a) One two three."),
                                 ("734.1(b)", "s", "input", "(b) Four five."),
                                 ("Supp. 1 note", "a", "implemented", "Note text here.")):
            h = sc.digest(q)
            m += (f'[[paragraph]]\ncite = "{cite}"\nsource = "{src}"\n'
                  f'file = "t.catala_en"\ntext_hash = "{h}"\nstatus = "{st}"\n'
                  f'code_reviewed_against = "{h}"\ncode_hash = "{empty}"\n')
        m += ('[[generated]]\nid = "g"\nfile = "gen.catala_en"\npart = "734"\n'
              'appendix = "Supplement No. 2 to Part 734"\nsource_file = "t.xml"\n'
              f'source_hash = "{sc.file_hash("t.xml")}"\n'
              f'output_hash = "{sc.file_hash("ear/part_734/gen.catala_en")}"\n'
              'ecfr_amended = "2025-05-05"\n')
        self.write("ear/part_734/sync.toml", m)
        # What the fake eCFR serves: identifier -> [(date, removed)], and text.
        # The versions of one identifier are issued in the order listed.
        self.versions = {"734.1": [("2025-05-05", False)],
                         "Supplement No. 1 to Part 734": [("2025-05-05", False)],
                         "Supplement No. 2 to Part 734": [("2025-05-05", False)]}
        self.text = {"734.1": SECTION, "Supplement No. 1 to Part 734": SUPP,
                     "Supplement No. 2 to Part 734": TABLE}
        self.down = False
        real = sc.fetch
        self.addCleanup(setattr, sc, "fetch", real)
        sc.fetch = self.fetch

    def write(self, path, text):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def fetch(self, url):
        if self.down:
            raise sc.EcfrError("HTTP 503")
        u = urllib.parse.urlparse(url)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path.endswith("titles.json"):
            return json.dumps({"titles": [{"number": 15, "up_to_date_as_of": TODAY}]})
        if "/versions/" in u.path:
            return json.dumps({"content_versions": [
                {"identifier": i, "date": d, "removed": r,
                 "issue_date": f"2026-03-{n:02}"}
                for i, vs in self.versions.items()
                for n, (d, r) in enumerate(vs, 1)
                if q.get("section", i) == i]})
        self.assertIn(f"/full/{TODAY}/", u.path)
        name = q.get("section") or q["appendix"]
        if name not in self.text:
            raise sc.EcfrError("HTTP 404")
        return self.text[name].encode()

    def run_status(self, previous=None):
        with contextlib.redirect_stderr(io.StringIO()):
            return ss.status(previous or {}, RUN, "c0ffee", "2026-04-01")

    def change_section(self, date="2026-03-01"):
        self.text["734.1"] = SECTION.replace("One two", "One or two")
        self.versions["734.1"].append((date, False))

    # ------------------------------------------------------------ in sync

    def test_in_sync(self):
        d, rc = self.run_status()
        self.assertEqual(rc, 0)
        self.assertEqual(d["state"], "in_sync")
        self.assertEqual(d["pinned_date"], PIN)
        self.assertEqual(d["ecfr_date_checked"], TODAY)
        self.assertEqual(d["last_successful_check"], RUN)
        self.assertIsNone(d["days_out_of_date"])
        self.assertIsNone(d["last_successful_result"])
        self.assertEqual((d["model_commit"], d["model_commit_date"]),
                         ("c0ffee", "2026-04-01"))

    def test_scope_note(self):
        note = self.run_status()[0]["scope_note"]
        for words in ("only the text the model quotes", "Supplement No. 1 to Part 774",
                      "does not use in its answers",
                      "No person has reviewed", "This project is not legal advice."):
            self.assertIn(words, note)

    def test_coverage_leaves_supplements_out(self):
        d, _ = self.run_status()
        self.assertEqual(d["implemented_percent"], 8.0)   # 4 of 50 words
        self.assertEqual(d["quoted_percent"], 14.0)       # 7 of 50 words

    def test_section_words(self):
        xml = (f'<D><DIV5 N="734" TYPE="PART">{SECTION}{SUPP}</DIV5>'
               f'<DIV5 N="700" TYPE="PART">{SECTION}</DIV5></D>')
        self.assertEqual(ss.section_words(xml.encode()), {"734": 10})

    def test_amended_without_quote_change_is_in_sync_but_listed(self):
        self.versions["734.1"].append(("2026-03-01", False))
        self.text["734.1"] = SECTION.replace("</DIV8>", "<P>(c) New.</P></DIV8>")
        self.versions["Supplement No. 2 to Part 734"].append(("2026-03-01", False))
        self.text["Supplement No. 2 to Part 734"] = TABLE.replace("1 FR 1", "2 FR 2")
        d, _ = self.run_status()
        self.assertEqual(d["state"], "in_sync")
        self.assertEqual(d["amended_without_quote_change"],
                         ["734.1", "Supplement No. 2 to Part 734"])

    def test_link_to_a_later_amendment_is_not_a_change(self):
        name = "Supplement No. 2 to Part 734"
        self.text[name] = TABLE.replace(
            "<TABLE>", '<XREF ID="1">Link to an amendment published.</XREF><TABLE>')
        self.versions[name].append(("2026-03-01", False))
        d, _ = self.run_status()
        self.assertEqual((d["state"], d["amended_without_quote_change"]),
                         ("in_sync", [name]))

    def test_future_amendment_is_ignored(self):
        self.versions["734.1"].append(("2026-04-15", False))
        d, _ = self.run_status()
        self.assertEqual(d["amended_without_quote_change"], [])

    # ------------------------------------------------------------ drifted

    def test_changed_quote(self):
        self.change_section()
        self.versions["734.1"].append(("2026-04-15", False))   # after TODAY
        d, rc = self.run_status()
        self.assertEqual((rc, d["state"]), (0, "drifted"))
        self.assertEqual(d["changed_paragraphs"], ["734.1(a)"])
        # From the amendment to the date checked, not from the pin (80 days).
        self.assertEqual(d["days_out_of_date"], 30)
        self.assertEqual(d["last_successful_check"], RUN)

    def test_days_are_the_largest_and_from_the_latest_amendment(self):
        self.change_section("2026-02-01")
        self.versions["734.1"].append(("2026-03-21", False))
        name = "Supplement No. 1 to Part 734"
        self.text[name] = SUPP.replace("Note", "New note")
        self.versions[name].append(("2026-03-11", False))
        d, _ = self.run_status()
        self.assertEqual(d["changed_paragraphs"], ["734.1(a)", "Supp. 1 note"])
        self.assertEqual(d["days_out_of_date"], 20)

    def test_change_with_no_new_amendment_gives_no_days(self):
        self.text["734.1"] = SECTION.replace("One two", "One or two")
        d, _ = self.run_status()
        self.assertEqual(d["state"], "drifted")
        self.assertIsNone(d["days_out_of_date"])

    def test_changed_table(self):
        name = "Supplement No. 2 to Part 734"
        self.text[name] = TABLE.replace("Chad", "Mali")
        self.versions[name].append(("2026-03-30", False))
        d, _ = self.run_status()
        self.assertEqual((d["state"], d["changed_tables"], d["changed_paragraphs"]),
                         ("drifted", [name], []))
        self.assertEqual(d["days_out_of_date"], 1)

    def test_removed_section_is_drift_not_a_failure(self):
        self.versions["734.1"].append(("2026-03-01", True))
        del self.text["734.1"]
        d, rc = self.run_status()
        self.assertEqual((rc, d["state"]), (0, "drifted"))
        self.assertEqual(d["changed_paragraphs"], ["734.1(a)", "734.1(b)"])
        self.assertEqual(d["days_out_of_date"], 30)

    def test_removed_on_the_date_of_the_version_before(self):
        self.versions["734.1"].append(("2025-05-05", True))   # as § 742.10
        del self.text["734.1"]
        d, rc = self.run_status()
        self.assertEqual((rc, d["state"]), (0, "drifted"))
        self.assertEqual(d["changed_paragraphs"], ["734.1(a)", "734.1(b)"])

    # ------------------------------------------------------------ unknown

    def test_ecfr_failure_keeps_the_last_successful_check(self):
        self.change_section()
        first, _ = self.run_status()
        first["last_successful_check"] = "2026-03-26"
        self.down = True
        d, rc = self.run_status(first)
        self.assertEqual((rc, d["state"]), (3, "unknown"))
        self.assertEqual(d["last_successful_check"], "2026-03-26")
        self.assertIsNone(d["ecfr_date_checked"])
        self.assertIsNone(d["days_out_of_date"])
        self.assertEqual(d["changed_paragraphs"], [])
        self.assertEqual(d["implemented_percent"], 8.0)
        self.assertEqual(d["last_successful_result"]["state"], "drifted")
        self.assertEqual(d["last_successful_result"]["changed_paragraphs"],
                         ["734.1(a)"])
        again, _ = self.run_status(d)     # a second failure loses nothing
        self.assertEqual(again["last_successful_check"], "2026-03-26")
        self.assertEqual(again["last_successful_result"], d["last_successful_result"])

    def test_failure_partway_is_unknown(self):
        del self.text["Supplement No. 2 to Part 734"]
        d, rc = self.run_status()
        self.assertEqual((rc, d["state"], d["last_successful_check"]),
                         (3, "unknown", None))

    def test_offline_check_failure_is_unknown(self):
        self.write("ear/part_734/t.catala_en", CATALA.replace("two", "2"))
        d, rc = self.run_status({"state": "in_sync", "last_successful_check": "2026-03-26"})
        self.assertEqual((rc, d["state"], d["last_successful_check"]),
                         (1, "unknown", "2026-03-26"))

    def test_unreadable_previous_file(self):
        self.write("p.json", "{oops")
        for p in ("p.json", "none.json", None):
            self.assertEqual(ss.read_previous(p), {})


class RepositoryTest(unittest.TestCase):
    def test_word_counts_match_the_pinned_date(self):
        """Run `sync_status.py words` after moving to a new snapshot."""
        old = os.getcwd()
        self.addCleanup(os.chdir, old)
        os.chdir(os.path.dirname(HERE))
        date = ss.pinned_date()
        with open(ss.words_file(date), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["date"], date)
        implemented, quoted = ss.coverage(date)
        self.assertTrue(0 < implemented < quoted < 100)


if __name__ == "__main__":
    unittest.main()
