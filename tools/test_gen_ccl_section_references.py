#!/usr/bin/env python3
"""Tests for tools/gen_ccl_section_references.py.
Run: python3 -m unittest tools/test_gen_ccl_section_references.py"""
import os
import re
import sys
import unittest
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ccl_section_references as r  # noqa: E402

SNAPSHOT = os.path.join(os.path.dirname(HERE), "source/ecfr/2026-12-15")
NS5, RS10, RS15 = r.SECTIONS
A5 = r.SECTIONS[NS5][1]


def answers(*rows, text="c.1. Things.", eccn="1A001"):
    entry = {"heading": f"{eccn} Things.", "blocks": [
        {"table": {"head": [["Control(s)", "Country chart"]],
                   "body": [list(x) for x in rows]}}, {"text": text}]}
    out = r.read({eccn: entry})[NS5]
    return out["read"].get(eccn, "refused" if out["not_readable"] else "not cited")


class ReadTest(unittest.TestCase):
    def test_scopes(self):
        self.assertEqual(answers(("NS applies to entire entry", A5)), [""])
        self.assertEqual(answers(("NS applies to the entire entry", A5)), [""])
        self.assertEqual(answers(("NS applies to 1A001.c.1", A5)), ["c.1"])
        self.assertEqual(answers(("AT applies to entire entry", "AT Column 1")), "not cited")

    def test_refused(self):
        for row in (("NS applies to “software” for 1B001.q", A5),
                    ("NS applies to entire entry, except 1A001.c.1", A5),
                    ("NS applies to 1A002.c.1", A5),
                    ("NS applies to 1A001.c.9", A5),        # not in the entry
                    ("NS applies to 1A001.c.1 to c.3", A5),
                    ("RS applies to entire entry", A5),      # NS section
                    ("NS applies to entire entry", A5 + " Except Canada."),
                    ("NS applies to entire entry", "See § 742.4 (a)(4) and (5)."),
                    ("NS applies to entire entry", "See §§ 742.4(a)(1) to (a)(7).")):
            self.assertEqual(answers(row), "refused", row)
        # One row that cannot be read refuses the entry.
        self.assertEqual(answers(("NS applies to 1A001.c.1", A5),
                                 ("NS applies to some items", A5)), "refused")

    def test_reference_outside_the_table_fails(self):
        with self.assertRaisesRegex(ValueError, "outside its tables"):
            answers(text="Note: see § 742.4(a)(5) of the EAR.")

    def test_could_reference(self):
        for t in ("§ 742.4(a)(5)", "§ 742.4 (a) (5)(i)", "§§ 742.4(a)(4) and (a)(5)",
                  "742.4(a)(1) through (a)(7)", "§ 742.4(b)(1) and (a)(5)"):
            self.assertTrue(r.could_reference(t, NS5), t)
        for t in ("§ 742.4(a)(4)", "§ 742.4(a)(4) and (b)(5)", "§ 742.4", "§ 742.6(a)(5)",
                  "§ 742.4(a)(15)"):
            self.assertFalse(r.could_reference(t, NS5), t)
        self.assertFalse(r.could_reference("§ 742.6(a)(14) and (b)(15) of the EAR", RS15))


class RepositoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(f"{SNAPSHOT}/part774_supp1.xml", "rb") as f:
            cls.refs, cls.text = r.generate(f.read(), "2026-12-15")

    def test_file_is_what_the_generator_writes(self):
        with open(os.path.join(os.path.dirname(HERE), r.OUT), encoding="utf-8") as f:
            self.assertEqual(f.read(), self.text)

    def test_the_32_entries(self):
        """Copied from the entries' tables, not from the generator's output."""
        whole = """2B910 2D910 2E903 2E910 3A901 3A904 3B903 3B904 3C907 3C908 3C909
            3D901 3D907 3E901 3E905 4A906 4D906 4E906""".split()
        worldwide = {**{e: [""] for e in whole}, "3B001": ["c.1.a", "c.1.c", "q"]}
        for s in (NS5, RS10):
            self.assertEqual(self.refs[s]["read"], worldwide)
            self.assertEqual(set(self.refs[s]["not_readable"]),
                             {"3D001", "3D002", "3D992", "3E992"})
        self.assertEqual(self.refs[RS15]["read"], {
            "3A004": [""], "3D007": [""], "3D008": [""], "3E005": [""],
            "6A004": ["a.5"], "6A005": ["d.7", "e.4"], "6C004": ["g"]})
        self.assertEqual(set(self.refs[RS15]["not_readable"]), {"3E001", "6E001"})

    def test_entries_the_sections_name(self):
        """Every ECCN named in the deemed export exclusions of §§ 742.4(a)(5) and
        742.6(a)(10) cites the section, or is in NAMED_BUT_NOT_CITING. (3B001,
        3A901 and so on are named there as what "technology" is for.)"""
        for sec, start, end, s in (("742.4", "(5)(i) Scope", "(b)", NS5),
                                   ("742.6", "(10)(i) Scope", "(11)", RS10)):
            root = ET.parse(f"{SNAPSHOT}/part742_s{sec}.xml").getroot()
            paras = [" ".join("".join(p.itertext()).split()) for p in root.iter("P")]
            i = next(n for n, p in enumerate(paras) if p.startswith(start))
            j = next(n for n, p in enumerate(paras) if n > i and p.startswith(end))
            named = set(re.findall(r"\d[A-E]\d{3}", " ".join(paras[i:j])))
            self.assertIn("3E001", named)
            citing = set(self.refs[s]["read"]) | set(self.refs[s]["not_readable"])
            self.assertEqual(sorted(named - citing), r.NAMED_BUT_NOT_CITING)


if __name__ == "__main__":
    unittest.main()
