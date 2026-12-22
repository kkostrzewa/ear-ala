#!/usr/bin/env python3
"""Tests for tools/sync_check.py. Run: python3 -m unittest tools/test_sync_check.py

Each test builds a tiny repository in a temporary directory (one Part, one
snapshot, one Catala file, one manifest), runs the check on it, and looks at
the state reported for each entry. The online tests answer the checker's eCFR
requests from a fake; nothing goes to the network. They test the checker, not
the model.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import textwrap
import unittest
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_check as sc  # noqa: E402

SNAPSHOT = """<DIV8 N="1.1" TYPE="SECTION"><HEAD>§ 1.1 Test.</HEAD>
<P>(a) First paragraph.</P>
<P>(b) Second paragraph.</P>
<TABLE><TFOOT><TR><TD><sup>3</sup> A footnote.</TD></TR></TFOOT></TABLE>
<EXTRACT><FP>1—One</FP><FP>2—Two</FP></EXTRACT>
<EXAMPLE><HED>Example to paragraph (a):</HED><PSPACE>An <I>example</I> text.</PSPACE></EXAMPLE>
<TABLE><THEAD><TR><TH>Digits</TH><TH>Reason</TH></TR></THEAD>
<TBODY><TR><TD>000-099</TD><TD>National Security (NS).</TD></TR>
<TR><TD>100-199</TD><TD>Missile Technology (MT).</TD></TR></TBODY>
<TFOOT><TR><TD><sup>4</sup> Another.</TD></TR></TFOOT></TABLE>
</DIV8>"""

CATALA = """# Test

## Types

```catala-metadata
declaration enumeration E:
  -- One
## not a heading: inside a fence
  -- Two
```

#### § 1.1(a)

(a) First paragraph.

Commentary, not code.

```catala
scope S:
  definition x equals 1
```

### A sub-heading ends the section

```catala-metadata
declaration helper content integer equals 2
```

#### § 1.1(b)

(b) Second paragraph.

#### § Note 3

A footnote.
"""


class Repo:
    """A throwaway repository laid out as sync_check.check() expects."""

    made = []

    def __init__(self):
        Repo.made.append(self)
        self.dir = tempfile.TemporaryDirectory()
        self.root = self.dir.name
        os.makedirs(os.path.join(self.root, "ear/part_1"))
        os.makedirs(os.path.join(self.root, "src"))
        for name in ("README.md", "NOTICE"):
            self.write(name, "This project is not legal advice.\n")
        self.write("src/snap.xml", SNAPSHOT)
        self.write("ear/part_1/s1_1.catala_en", CATALA)
        self.write("ear/part_1/gen.catala_en", "# Generated\n\n```catala-metadata\ndeclaration g content integer equals 3\n```\n")
        self.stamp()

    def path(self, rel):
        return os.path.join(self.root, rel)

    def write(self, rel, text):
        with open(self.path(rel), "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(self.path(rel), encoding="utf-8") as f:
            return f.read()

    def replace(self, rel, old, new):
        text = self.read(rel)
        assert old in text, old
        self.write(rel, text.replace(old, new))

    def stamp(self, deps_b=("1.1(a)",)):
        """Write a manifest that matches the files as they are now."""
        q, code, unquoted = sc.parse(self.path("ear/part_1/s1_1.catala_en"))

        def para(cite, deps=()):
            return textwrap.dedent(f"""\
                [[paragraph]]
                cite = "{cite}"
                file = "s1_1.catala_en"
                text_hash = "{sc.digest(q[cite])}"
                status = "implemented"
                code_reviewed_against = "{sc.digest(q[cite])}"
                code_hash = "{sc.digest(code.get(cite, ''))}"
                depends_on = {list(deps)!r}
                """).replace("'", '"')

        snap_hash = sc.file_hash(self.path("src/snap.xml"))
        out_hash = sc.file_hash(self.path("ear/part_1/gen.catala_en"))
        self.write("ear/part_1/sync.toml", "\n".join([
            '[[source]]\nid = "1.1"\npart = "1"\nsnapshot_file = "src/snap.xml"\n',
            para("1.1(a)"),
            para("1.1(b)", deps_b),
            para("Note 3", ("1.1(b)",)),
            f'[[code]]\nfile = "s1_1.catala_en"\ncode_hash = "{sc.digest(unquoted)}"\n',
            f'[[generated]]\nid = "gen"\nfile = "gen.catala_en"\npart = "1"\nappendix = "x"\n'
            f'source_file = "src/snap.xml"\nsource_hash = "{snap_hash}"\noutput_hash = "{out_hash}"\n'
            f'ecfr_amended = "2026-01-01"\n',
        ]))

    def states(self, online=False):
        """Run the check; return {entry: [states]} and the exit code."""
        cwd = os.getcwd()
        buf = io.StringIO()
        try:
            os.chdir(self.root)
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                rc = sc.check(online=online)
        finally:
            os.chdir(cwd)
        out = {}
        for line in buf.getvalue().splitlines():
            key, _, label = line.rpartition("  ")
            key = key.strip()
            if not key.startswith("disclaimer"):
                out[key] = [] if label.strip() == "in_sync" else label.strip().split(", ")
        return out, rc


def tearDownModule():
    for r in Repo.made:
        r.dir.cleanup()


class ParseTest(unittest.TestCase):
    def test_parse_splits_quotes_code_and_unquoted_code(self):
        r = Repo()
        q, code, unquoted = sc.parse(r.path("ear/part_1/s1_1.catala_en"))
        self.assertEqual(q["1.1(a)"].strip(), "(a) First paragraph.")
        self.assertEqual(q["Note 3"].strip(), "A footnote.")
        self.assertIn("definition x equals 1", code["1.1(a)"])
        self.assertNotIn("helper", code["1.1(a)"], "a sub-heading ends the section")
        self.assertEqual(code["1.1(b)"], "")
        self.assertIn("helper", unquoted)
        self.assertIn("-- Two", unquoted, "a '#' line inside a fence is code, not a heading")

    def test_table_footnotes_are_quotable(self):
        r = Repo()
        with open(r.path("src/snap.xml"), "rb") as f:
            paras = sc.paragraphs(f.read())
        self.assertIn("A footnote.", paras)

    def test_extracts_and_table_bodies_are_quotable(self):
        r = Repo()
        with open(r.path("src/snap.xml"), "rb") as f:
            paras = sc.paragraphs(f.read())
        self.assertIn("1—One 2—Two", paras)
        self.assertIn("000-099 National Security (NS). 100-199 Missile Technology (MT).", paras,
                      "body rows only: no header cells, no footnotes")
        self.assertNotIn("1—One", paras, "an extract is one unit, not one per line")

    def test_examples_are_quotable(self):
        r = Repo()
        with open(r.path("src/snap.xml"), "rb") as f:
            paras = sc.paragraphs(f.read())
        self.assertIn("An example text.", paras, "the example's text, without its heading")
        self.assertNotIn("Example to paragraph (a):", paras)


class CheckTest(unittest.TestCase):
    def test_fresh_manifest_is_in_sync(self):
        states, rc = Repo().states()
        self.assertTrue(all(not s for s in states.values()), states)
        self.assertEqual(rc, 0)

    def test_code_under_a_quote_changed(self):
        r = Repo()
        r.replace("ear/part_1/s1_1.catala_en", "definition x equals 1", "definition x equals 4")
        states, rc = r.states()
        self.assertEqual(states["1.1(a)"], ["code_changed"])
        self.assertEqual(rc, 1)

    def test_dependency_propagates_through_a_chain(self):
        # Note 3 depends on 1.1(b), which depends on 1.1(a).
        r = Repo()
        r.replace("ear/part_1/s1_1.catala_en", "definition x equals 1", "definition x equals 4")
        states, _ = r.states()
        self.assertEqual(states["1.1(b)"], ["dependency_changed"])
        self.assertEqual(states["Note 3"], ["dependency_changed"])

    def test_whitespace_only_change_is_not_a_change(self):
        r = Repo()
        r.replace("ear/part_1/s1_1.catala_en", "  definition x equals 1", "  definition x\n    equals 1")
        states, rc = r.states()
        self.assertEqual(rc, 0, states)

    def test_commentary_change_is_not_a_code_change(self):
        r = Repo()
        r.replace("ear/part_1/s1_1.catala_en", "Commentary, not code.", "Other commentary.")
        states, rc = r.states()
        self.assertEqual(rc, 0, states)

    def test_unquoted_code_changed(self):
        r = Repo()
        r.replace("ear/part_1/s1_1.catala_en", "equals 2", "equals 5")
        states, _ = r.states()
        self.assertEqual(states["code:s1_1.catala_en"], ["unquoted_code_changed"])

    def test_new_file_with_unquoted_code_is_untracked(self):
        r = Repo()
        r.write("ear/part_1/new.catala_en", "# New\n\n```catala-metadata\ndeclaration n content integer equals 0\n```\n")
        states, rc = r.states()
        self.assertEqual(states["code:new.catala_en"], ["unquoted_code_untracked"])
        self.assertEqual(rc, 1)

    def test_generated_output_changed(self):
        r = Repo()
        r.replace("ear/part_1/gen.catala_en", "equals 3", "equals 6")
        states, _ = r.states()
        self.assertEqual(states["gen"], ["output_changed"])

    def test_missing_code_hash_is_reported(self):
        r = Repo()
        r.replace("ear/part_1/sync.toml", 'code_hash = "' + sc.digest("") + '"\ndepends_on = ["1.1(a)"]',
                  'depends_on = ["1.1(a)"]')
        states, _ = r.states()
        self.assertIn("code_changed", states["1.1(b)"])

    def test_quote_edit_still_detected(self):
        r = Repo()
        r.replace("ear/part_1/s1_1.catala_en", "(a) First paragraph.", "(a) First  paragraph, edited.")
        states, _ = r.states()
        self.assertIn("quote_edited", states["1.1(a)"])
        self.assertIn("not_in_snapshot", states["1.1(a)"])


class FakeEcfr:
    """Stands in for sync_check._fetch_once. Answers by URL:
    titles.json, versions (latest date, or none), full text (current XML).
    `removed` lists the dates of versions marked removed, as (date, issue
    date). With `text` None, the full text answers 404.
    `fail` is a list of exceptions raised by the first calls, in order."""

    def __init__(self, latest="2026-01-01", text=SNAPSHOT, fail=(), removed=()):
        self.removed = removed
        self.latest, self.text, self.fail = latest, text, list(fail)
        self.urls = []

    def __call__(self, url):
        self.urls.append(url)
        if self.fail:
            raise self.fail.pop(0)
        if "/titles.json" in url:
            return json.dumps({"titles": [{"number": 15, "up_to_date_as_of": "2026-12-17"}]}).encode()
        if "/versions/" in url:
            v = [] if self.latest is None else [
                {"date": self.latest, "issue_date": self.latest, "removed": False,
                 "identifier": "Supplement No. 1 to Part 1"},
                *({"date": d, "issue_date": i, "removed": True,
                   "identifier": "Supplement No. 1 to Part 1"} for d, i in self.removed),
                {"date": "2030-01-01", "identifier": "1.9"}]
            return json.dumps({"content_versions": v}).encode()
        if "/full/" in url:
            if self.text is None:
                raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
            return self.text.encode()
        raise AssertionError(url)


class OnlineTest(unittest.TestCase):
    """The --online check, against a fake eCFR. The manifest's source is an
    appendix (no `section` key), which the check used to skip."""

    def setUp(self):
        self.saved = sc._fetch_once, sc.sleep
        self.sleeps = []
        sc.sleep = self.sleeps.append

    def tearDown(self):
        sc._fetch_once, sc.sleep = self.saved

    def repo(self, ecfr_amended='ecfr_amended = "2026-01-01"\n'):
        r = Repo()
        r.replace("ear/part_1/sync.toml", 'snapshot_file = "src/snap.xml"\n',
                  'snapshot_file = "src/snap.xml"\nappendix = "Supplement No. 1 to Part 1"\n'
                  + ecfr_amended)
        r.replace("ear/part_1/sync.toml", 'appendix = "x"', 'appendix = "Supplement No. 1 to Part 1"')
        return r

    def run_check(self, fake, r=None):
        sc._fetch_once = fake
        return (r or self.repo()).states(online=True)

    def test_appendix_source_in_sync(self):
        fake = FakeEcfr()
        states, rc = self.run_check(fake)
        self.assertEqual(rc, 0, states)
        self.assertEqual(states["1.1"], [])
        full = [u for u in fake.urls if "/full/" in u]
        self.assertTrue(full and all("/full/2026-12-17/" in u and "appendix=Supplement" in u
                                     for u in full), full)

    def test_appendix_quote_gone_from_current_text(self):
        states, rc = self.run_check(FakeEcfr(text=SNAPSHOT.replace("Second", "Amended")))
        self.assertIn("law_changed", states["1.1(b)"])
        self.assertIn("dependency_changed", states["Note 3"])
        self.assertEqual(states["1.1(a)"], [])
        self.assertEqual(rc, 1)

    def test_appendix_amended_since(self):
        # The version of section 1.9, dated 2030, is not the appendix's.
        states, rc = self.run_check(FakeEcfr(latest="2026-06-01"))
        self.assertEqual(states["1.1"], ["amended_since"])
        self.assertIn("amended_since", states["gen"])
        self.assertEqual(rc, 1)

    def test_not_in_ecfr(self):
        states, rc = self.run_check(FakeEcfr(latest=None))
        self.assertEqual(states["1.1"], ["not_in_ecfr"])
        self.assertEqual(rc, 1)

    def assert_removed(self, states, rc):
        for key in ("1.1", "1.1(a)", "1.1(b)", "gen"):
            self.assertIn("not_in_ecfr", states[key], key)
        self.assertEqual(rc, 1)

    def test_removed_section_is_not_an_api_failure(self):
        self.assert_removed(*self.run_check(
            FakeEcfr(text=None, removed=[("2026-06-01", "2026-06-01")])))

    def test_removed_on_the_date_of_the_version_before(self):
        # As § 742.10: the same date, but a later issue.
        self.assert_removed(*self.run_check(
            FakeEcfr(text=None, removed=[("2026-01-01", "2026-06-01")])))

    def test_removed_then_added_again(self):
        states, rc = self.run_check(FakeEcfr(removed=[("2025-06-01", "2025-06-01")]))
        self.assertEqual(rc, 0, states)

    def test_future_removal_is_only_a_warning(self):
        states, rc = self.run_check(FakeEcfr(removed=[("2027-01-01", "2026-12-01")]))
        self.assertEqual(states["1.1"], ["amended_since"])
        self.assertEqual(rc, 1)

    def test_404_for_a_section_not_marked_removed_is_an_api_failure(self):
        with self.assertRaises(sc.EcfrError):
            self.run_check(FakeEcfr(text=None))

    def test_missing_ecfr_amended_is_reported(self):
        states, _ = self.run_check(FakeEcfr(), self.repo(ecfr_amended=""))
        self.assertEqual(states["1.1"], ["ecfr_amended_missing"])

    def test_source_with_no_section_or_appendix(self):
        states, _ = self.run_check(FakeEcfr(), Repo())
        self.assertEqual(states["1.1"], ["no_online_check"])

    def test_transient_errors_are_retried(self):
        fake = FakeEcfr(fail=[urllib.error.URLError("reset"),
                              urllib.error.HTTPError("u", 503, "Unavailable", {}, None)])
        states, rc = self.run_check(fake)
        self.assertEqual(rc, 0, states)
        self.assertEqual(self.sleeps, [sc.BACKOFF, 2 * sc.BACKOFF])

    def test_persistent_failure_is_an_api_error_not_drift(self):
        sc._fetch_once = FakeEcfr(fail=[TimeoutError("timed out")] * sc.RETRIES)
        r = self.repo()
        cwd = os.getcwd()
        out, err = io.StringIO(), io.StringIO()
        try:
            os.chdir(r.root)
            sys.argv = ["sync_check.py", "check", "--online"]
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = sc.main()
        finally:
            os.chdir(cwd)
        self.assertEqual(rc, 3)
        self.assertEqual(out.getvalue(), "", "no states are reported")
        self.assertIn("eCFR API failure", err.getvalue())
        self.assertEqual(len(self.sleeps), sc.RETRIES - 1)

    def test_client_error_is_not_retried(self):
        sc._fetch_once = FakeEcfr(fail=[urllib.error.HTTPError("u", 404, "Not Found", {}, None)])
        with self.assertRaises(sc.EcfrError):
            sc.fetch("https://example.invalid/x")
        self.assertEqual(self.sleeps, [])


if __name__ == "__main__":
    unittest.main()
