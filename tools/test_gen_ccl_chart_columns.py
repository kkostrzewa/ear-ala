#!/usr/bin/env python3
"""Tests for tools/gen_ccl_chart_columns.py.
Run: python3 -m unittest tools/test_gen_ccl_chart_columns.py"""
import os
import re
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ccl_chart_columns as r  # noqa: E402

ROOT = os.path.dirname(HERE)
SNAPSHOT = "source/ecfr/2026-12-15/part774_supp1.xml"
AT = ("AT applies to entire entry", "AT Column 1")
ITEMS = ("Items:", "a. One.", "a.1. Two.", "a.2. Three.", "a.3. Four.", "b. Five.",
         "c. Six.", "c.1. Seven.", "c.1.a Eight.", "y. Nine.")


def entry(*rows, reasons="AT", notes=(), after=(), items=ITEMS, heading="1A001 Things."):
    text = lambda *ts: [{"text": t} for t in ts]  # noqa: E731
    return {"heading": heading, "blocks": [
        *text("License Requirements", f"Reason for Control: {reasons}"),
        {"table": {"head": [["Control(s)", "Country chart"]], "body": [list(x) for x in rows]}},
        *text(*notes), *text("List Based License Exceptions", *after, *items)]}


def read(*rows, **kw):
    return r.read_entry("1A001", entry(*rows, **kw))


class ReadTest(unittest.TestCase):
    def rows(self, *rows, **kw):
        out = read(*rows, **kw)
        self.assertIn("rows", out, out)
        return [(x["covers"], x["but"], x["columns"]) for x in out["rows"]]

    def refused(self, *rows, because, **kw):
        out = read(*rows, **kw)
        self.assertNotIn("rows", out)
        self.assertRegex("; ".join(out["refused"]), because)

    def test_scopes(self):
        for cell, covers, but in (
                ("AT applies to the entire entry.", [""], []),
                ("AT applies to entire entry, except 1A001.a.1 and .y", [""], ["a.1", "y"]),
                ("AT applies to entire entry except for 1A001.y", [""], ["y"]),
                ("AT applies to 1A001.a.1 to a.3, b, and .y", ["a.1", "a.2", "a.3", "b", "y"], []),
                ("AT applies to 1A001.a.1 through a.2", ["a.1", "a.2"], []),
                ("AT applies to 1A001.a to c", ["a", "b", "c"], []),
                ("AT applies to paragraphs .a and .c.1.a of this entry", ["a", "c.1.a"], []),
                ("AT applies to 1A001.b only", ["b"], []),
                ("AT applies to items controlled by 1A001.b", ["b"], []),
                ("AT applies to 1A001", [""], [])):
            self.assertEqual(self.rows((cell, "AT Column 1.")), [(covers, but, ["AT1"])], cell)

    def test_scopes_refused(self):
        for cell in ("AT applies to 1A002.a",                       # another entry
                     "AT applies to items controlled by 1A002.a",
                     "AT applies to 1A001.a when “usable in” “missiles”",
                     "AT applies to items that meet or exceed the parameters of 1A101",
                     "AT applies to “technology” for 1A001.a",
                     "AT applies to entire entry, for items controlled for NP reasons",
                     "AT applies to entire entry except to Russia",
                     "AT applies to 1A001.a (except .a.1)",
                     "AT applies to a",                             # no ECCN, no dot
                     "AT applies 1A001.a", "AT applies to only 1A001.a", "",
                     "NS applies to entire entry AT applies to entire entry"):
            self.refused((cell, "AT Column 1"), because="not a plain list|a row that is not")
        self.refused(("AT applies to 1A001.d", "AT Column 1"), because="does not list")
        self.refused(("AT applies to 1A001.a.2 to a.4", "AT Column 1"), because="does not list")
        for part in ("a.1 to b", "a.3 to a.1", "a.1 to c.1", "a to a"):
            self.refused((f"AT applies to 1A001.{part}", "AT Column 1"), because="range")
        # ".b" after ".a.1" is .b or .a.b: read only if one of them exists.
        self.refused(("AT applies to 1A001.a.1 and .b", "AT Column 1"),
                     items=(*ITEMS, "a.b. Which?"), because="could be two")

    def test_controls_refused(self):
        for cell in ("Column 1.", "N/A.", "", "AT Column 3", "NS Column 1", "AT Column 1, 2",
                     "See § 742.99 of the EAR.", "AT Column 1. See § 742.19 of the EAR.",
                     "See § 746.1(b) for UN controls, except to Canada."):
            self.refused(("AT applies to entire entry", cell), because="control")

    def test_references(self):
        def flags(reason, cell):
            row = read((f"{reason} applies to entire entry", cell), reasons=reason)["rows"][0]
            return row["columns"], row["refers"], row["beyond"], row["states"]
        self.assertEqual(flags("AT", "AT Column 1"), (["AT1"], False, False, False))
        self.assertEqual(flags("UN", "See § 746.1(b) for UN controls"), ([], True, True, False))
        self.assertEqual(flags("RS", "China, Russia, or Venezuela (see § 742.6(a)(7))."),
                         ([], True, False, True))
        self.assertEqual(flags("RS", "RS Column 1, See § 742.6(a)(3) for license requirements."),
                         (["RS1"], True, False, False))
        self.assertEqual(flags("NS", "Worldwide control. See § 742.4(a)(5) and (b)(10) of the EAR."),
                         ([], True, False, True))
        self.assertEqual(flags("CC", "A license is required for ALL destinations, except Canada, "
                               "regardless of end use. Accordingly, a column specific to this "
                               "control does not appear on the Commerce Country Chart. (See part "
                               "742 of the EAR for additional information)"), ([], True, True, True))
        self.assertEqual(r.cites("See §§ 742.6 and 746.3 of the EAR"), (True, True))
        self.assertEqual(r.cites("supplement no. 1 to part 740 of the EAR"), (False, False))

    def test_a_cell_that_repeats_its_scope_must_agree_with_it(self):
        cell = ("A license is required for items controlled by paragraph .c of this entry to "
                "North Korea for anti-terrorism reasons. The Commerce Country Chart is not "
                "designed to determine AT licensing requirements for this entry. See § 742.19 of "
                "the EAR for additional information.")
        self.assertEqual(self.rows(("AT applies to 1A001.c", cell)), [(["c"], [], [])])
        for scope in ("1A001.b", "entire entry", "1A001.b and .c"):
            self.refused((f"AT applies to {scope}", cell), because="differ")

    def test_reason_for_control_must_agree(self):
        for line in ("NS, AT", "NS", "AT NS", "AT 1"):
            self.refused(AT, reasons=line, because="does not name the same")
        # A row that cannot be read refuses the whole entry, and the lines are not compared.
        out = read(AT, ("NS applies to some items", "NS Column 1"), reasons="NS, AT")
        self.assertEqual(len(out["refused"]), 1)

    def test_words_outside_the_section(self):
        for t in ("(1) A license is required for exports to China.",
                  "MT controls do not apply to accelerometers.",
                  "Some license requirement applies."):
            self.refused(AT, after=(t,), because="outside the section")
        self.refused(AT, heading="1A001 Things (a license is required).", because="outside")
        for t in ("Section 744.9 imposes a license requirement on cameras described in 1A001.",
                  "For additional controls that apply to this ECCN, see also § 744.11(a)(2)(v)."):
            out = read(AT, after=(t,))
            self.assertTrue(out["refers_744"])
        self.assertFalse(read(AT)["refers_744"])

    def test_notes(self):
        harmless = "License Requirement Note: 1A001 does not apply to something."
        out = read(AT, notes=(harmless,))
        self.assertEqual(out, {"refused": [], "notes": [harmless]})
        with mock.patch.dict(r.APPROVED_NOTES, {r.note_hash(harmless): "test"}):
            self.assertIn("rows", read(AT, notes=(harmless,)))
            # Approval is of that text only.
            self.assertNotIn("rows", read(AT, notes=(harmless + " Or other.",)))
            self.assertNotIn("rows", read(AT, notes=(harmless, "Another note.")))
        # A note that states a requirement is refused outright, not offered for approval.
        self.refused(AT, notes=("In addition, a license is required for .y to China.",),
                     because="states or changes")
        # A note further down the entry counts too.
        e = entry(AT)
        e["blocks"].append({"note": "License Requirement Note:", "paragraphs": ["Something."]})
        self.assertEqual(len(r.read_entry("1A001", e)["notes"]), 1)

    def test_no_table(self):
        out = r.read_entry("1A001", {"heading": "1A001 Things. (Subject to the ITAR.)", "blocks": []})
        self.assertEqual(out["refused"], ["no table of license requirements"])


class RepositoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, SNAPSHOT), "rb") as f:
            cls.xml = f.read()
        cls.result, cls.text = r.generate(cls.xml, "2026-12-15")

    def test_file_is_what_the_generator_writes(self):
        with open(os.path.join(ROOT, r.OUT), encoding="utf-8") as f:
            self.assertEqual(f.read(), self.text)

    def test_every_entry_is_read_or_listed_as_refused(self):
        refused = {e for e, x in self.result.items() if "rows" not in x}
        self.assertEqual(len(self.result), 641)
        self.assertEqual(set(re.findall(r"(?m)^\* (\w{5}): \S", self.text)), refused)
        for e in refused:
            self.assertTrue(self.result[e]["refused"] or self.result[e]["notes"], e)

    def test_traps_of_the_issue_are_refused(self):
        for e, why in (("0A501", "a note that states"), ("6A992", "a note that states"),
                       ("1C351", "a note that states"), ("9A515", "a note that states"),
                       ("3A232", "does not name the same"), ("1E001", "not a plain list"),
                       ("7A001", "not a plain list"), ("9D515", "not a plain list")):
            self.assertRegex("; ".join(self.result[e]["refused"]), why, e)

    def test_only_the_maintainer_approves_notes(self):
        """Change this list only with the maintainer's decision."""
        self.assertEqual(sorted(r.APPROVED_NOTES), [
            "sha256:17f53958d24f6d1f", "sha256:331e56c3848559d4", "sha256:818027cb896620d1",
            "sha256:d5cb1f02bb88c5b5", "sha256:e9cfa6a76d022b76", "sha256:fe8fa435e064d749"])

    def test_what_the_approved_notes_unlock(self):
        with mock.patch.dict(r.APPROVED_NOTES, clear=True):
            before, _ = r.generate(self.xml, "2026-12-15")
        self.assertEqual([e for e, x in self.result.items()
                          if "rows" in x and "rows" not in before[e]],
                         ["1D002", "2B003", "3D901", "3E901", "4A005", "4D906", "4E906",
                          "5B001", "6A001", "6A004", "6A006", "6B008", "6D003", "7D002",
                          "8A001", "8A002", "8D001", "8D002", "8E001", "8E002", "9E003"])
        # Each approved note is in the text, and is of the kind offered for approval.
        found = {r.note_hash(n): n for x in before.values() for n in x.get("notes", [])}
        for h in r.APPROVED_NOTES:
            self.assertIn(h, found)
            self.assertRegex(found[h], r"reporting requirements .*§ 743\.8|§ 743\.1 of the EAR "
                                       r"for reporting requirements")
        # An entry with a note that is not approved is still refused (7A994, for example).
        self.assertEqual(self.result["7A994"]["refused"], [])
        self.assertEqual(len(self.result["7A994"]["notes"]), 1)

    def test_9a604_y_expires(self):
        with self.assertRaisesRegex(ValueError, "91 FR 84322"):
            r.generate(self.xml, "2027-06-01")
        changed = self.xml.replace(b"NS applies to entire entry</TD>",
                                   b"NS applies to entire entry except 9A604.y</TD>")
        self.assertNotEqual(changed, self.xml)
        with self.assertRaisesRegex(ValueError, "9A604 has changed"):
            r.generate(changed, "2026-12-15")


if __name__ == "__main__":
    unittest.main()
