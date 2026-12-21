#!/usr/bin/env python3
"""Tests for tools/sync_check.py. Run: python3 -m unittest tools/test_sync_check.py

Each test builds a tiny repository in a temporary directory (one Part, one
snapshot, one Catala file, one manifest), runs the offline check on it, and
looks at the state reported for each entry. They test the checker, not the
model.
"""
import contextlib
import io
import os
import sys
import tempfile
import textwrap
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sync_check as sc  # noqa: E402

SNAPSHOT = """<DIV8 N="1.1" TYPE="SECTION"><HEAD>§ 1.1 Test.</HEAD>
<P>(a) First paragraph.</P>
<P>(b) Second paragraph.</P>
<TABLE><TFOOT><TR><TD><sup>3</sup> A footnote.</TD></TR></TFOOT></TABLE>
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

    def states(self):
        """Run the offline check; return {entry: [states]} and the exit code."""
        cwd = os.getcwd()
        buf = io.StringIO()
        try:
            os.chdir(self.root)
            with contextlib.redirect_stdout(buf):
                rc = sc.check(online=False)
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


if __name__ == "__main__":
    unittest.main()
