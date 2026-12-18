"""Fictional input and fixed phrases only. No external study input required."""
import sqlite3
import unittest
from pathlib import Path
from src.normalize import organization, mapping, market, source, clean_text
from src.review import build,review
from src.data import ROOT


class ReviewTests(unittest.TestCase):
    def test_exact_role(self):
        for text in ("Postdoc · Example University","Example University (Visiting Assistant Professor)",
                     "Example University · Postdoctoral Fellow (2023–24)",
                     "Assistant Professor, Example University"):
            self.assertEqual(organization(text,"University")[0],"Example University")
        self.assertEqual(organization("Postdoc · Stanford","University")[0],"Stanford University")
        self.assertEqual(organization("Postdoc · Stanford","Private sector")[0],"Stanford")

    def test_preserve(self):
        for text in ["Example School of Business","Agency (Canada)","Example Bank (EB)",
                     "Example University / Another University","Assistant Professor, China",
                     "Example University Hospital","Example University and Another University",
                     "Company (Holding Group)"]:
            self.assertEqual(organization(text,"University")[0],text)

    def test_text(self):
        self.assertEqual(clean_text("title","Women\x90s")[0],"Women’s")
        self.assertEqual(clean_text("jmp","●Study")[0],"Study")
        self.assertEqual(clean_text("evidence","One • Two")[0],"One • Two")
        self.assertEqual(clean_text("evidence","One [\x80] Two")[0],"One · Two")
        self.assertRaises(ValueError,clean_text,"title","a\x81b")

    def test_vocabulary(self):
        self.assertEqual(mapping("Placement identified by adviser",0),"advisor")
        self.assertEqual(mapping("Inferred from advisor",1),"inferred")
        self.assertNotEqual(market(None),market("Market unverified"))
        self.assertEqual(source("Advisor placement list"),source("Advisor"))
        self.assertRaises(ValueError,market,"new input")

    def test_private_outside_only(self):
        self.assertRaisesRegex(ValueError,"outside",review,ROOT/"example.sqlite",ROOT/"temp")

    def test_reversible(self):
        src=sqlite3.connect(":memory:")
        dest=sqlite3.connect(":memory:")
        try:
            src.row_factory=sqlite3.Row
            src.executescript("""
              CREATE TABLE placements(pid,eligible,host,employer,org_family,mapped,is_inferred,
                                        market_basis,source,sector,jmp);
              INSERT INTO placements VALUES('demo',1,'University','Postdoc · Sample U',
                  'Postdoc · Sample U','Named in source',0,'Degree field','Department','Postdoc','●Study');
              CREATE TABLE experience(jid,evidence);
              CREATE TABLE works(wid,title);
            """)
            results=build(src,dest)
            self.assertEqual(results["main_sample"]["changed"],1)
            self.assertEqual(results["text_edits"]["jmp"],1)
            self.assertEqual(src.execute("SELECT jmp FROM placements").fetchone()[0],"●Study")
            self.assertEqual(dest.execute("SELECT family_raw,family_display FROM family_changes").fetchone(),
                             ("Postdoc · Sample U","Sample U"))
        finally:
            src.close()
            dest.close()


if __name__=="__main__":
    unittest.main()
