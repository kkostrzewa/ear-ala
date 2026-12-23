#!/usr/bin/env python3
"""Tests for tools/gen_ccl_entries.py.
Run: python3 -m unittest tools/test_gen_ccl_entries.py"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ccl_entries as g  # noqa: E402

ROOT = os.path.dirname(HERE)
TABLE = """<DIV><DIV><TABLE><THEAD><TR><TH>Control(s)</TH><TH>Country<br></br>chart</TH></TR>
</THEAD><TBODY><TR><TD>AT applies to entire entry</TD><TD>AT Column 1</TD></TR>
</TBODY></TABLE></DIV></DIV>"""
BODY = f"""<HEAD>The List</HEAD>
<XREF ID="1">Link to an amendment</XREF>
<HD1>Category 1</HD1>
<NOTE><HED>Note:</HED><P>For all of Category 1.</P></NOTE>
<FP-2><B>1A001 Things.</B></FP-2>
{TABLE}
<P>a. Under 10<E T="51">−4</E> m of H<E T="52">2</E>O; <I>or</I></P>
<P>1A002 does not cover these.</P>
<HD2>Acoustics</HD2>
<FP-2><B>1A002 Other things.</B></FP-2>
<FP-2><B>EAR99 Items not elsewhere specified.</B></FP-2>
<P>After the entries.</P>
<CITA>[1 FR 1]</CITA>
<EDNOTE><HED>Editorial Note:</HED><PSPACE>1A002 could not be amended.</PSPACE></EDNOTE>"""


def build(body=BODY, n=g.APPENDIX):
    return g.build(f'<DIV9 N="{n}">{body}</DIV9>'.encode(), "2026-01-10")


class BuildTest(unittest.TestCase):
    def refused(self, old, new, message):
        self.assertIn(old, BODY)
        with self.assertRaisesRegex(ValueError, message):
            build(BODY.replace(old, new, 1))

    def test_entries_and_the_text_between(self):
        d = build()
        self.assertEqual(list(d["entries"]), ["1A001", "1A002"])
        self.assertEqual(d["disclaimer"], "This project is not legal advice.")
        self.assertEqual(d["entries"]["1A001"]["heading"], "1A001 Things.")
        self.assertEqual(d["entries"]["1A001"]["blocks"], [
            {"table": {"head": [["Control(s)", "Country chart"]],
                       "body": [["AT applies to entire entry", "AT Column 1"]]}},
            {"text": ["a. Under 10", {"sup": "−4"}, " m of H", {"sub": "2"}, "O; or"]},
            {"text": "1A002 does not cover these."},
            {"heading": "Acoustics"}])
        self.assertEqual([(o["before"], len(o["blocks"])) for o in d["other_text"]],
                         [("1A001", 2), (None, 2)])

    def test_editorial_note_is_shown_with_the_entry_it_names(self):
        d = build()
        self.assertEqual(d["entries"]["1A002"]["editorial_notes"], d["editorial_notes"])
        self.assertNotIn("editorial_notes", d["entries"]["1A001"])

    def test_refusals(self):
        self.refused("<I>or</I>", "<U>or</U>", "unknown element")
        self.refused('T="51"', 'T="99"', "unknown element")
        self.refused("<HD2>Acoustics</HD2>", "<FOO>x</FOO>", "unknown element")
        self.refused("1A002 Other", "1A001 Other", "a second heading")
        self.refused("<B>1A002 Other", "<B>Other", "not an entry heading")
        self.refused("<TD>AT Column 1</TD>", "", "different lengths")
        self.refused("<TD>AT Column 1</TD>", "<TD>AT Column 1</TD><TD>x</TD>",
                     "different lengths")
        self.refused("<TD>AT applies", '<TD colspan="2">AT applies', "spans")
        self.refused("</FP-2>\n<DIV>", "</FP-2>\nstray<DIV>", "not the text")
        self.refused("PSPACE>1A002", "PSPACE>1A009", "has no entry")
        with self.assertRaisesRegex(ValueError, "not Supplement"):
            build(n="Supplement No. 2 to Part 774")

    def test_empty_third_cell_is_dropped(self):
        d = build(BODY.replace("<TD>AT Column 1</TD>", "<TD>AT Column 1</TD><TD></TD>"))
        self.assertEqual(d["entries"]["1A001"]["blocks"][0]["table"]["body"],
                         [["AT applies to entire entry", "AT Column 1"]])


class RepositoryTest(unittest.TestCase):
    def test_file_is_what_the_generator_writes(self):
        with open(os.path.join(ROOT, g.OUT), encoding="utf-8") as f:
            text = f.read()
        d = json.loads(text)
        path = f"source/ecfr/{d['ecfr_date']}/part774_supp1.xml"
        with open(os.path.join(ROOT, path), "rb") as f:
            self.assertEqual(g.dump(g.build(f.read(), d["ecfr_date"])), text)


if __name__ == "__main__":
    unittest.main()
