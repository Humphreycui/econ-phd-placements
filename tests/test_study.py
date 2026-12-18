import copy
import sqlite3
import tempfile
import unittest
from pathlib import Path
from src.data import ROOT, SCHEMAS, read_tables, check_rows, build_db, export_private, json_html
from src.verify import validate, artifacts


class StudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = read_tables()

    def test_frozen_totals(self):
        validate(self.tables)

    def test_distribution(self):
        artifacts(self.tables)

    def test_rebuild(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/"public.sqlite"
            build_db(self.tables, f)
            db=sqlite3.connect(f)
            try:
                n=db.execute("SELECT count(*) FROM program_coverage WHERE observed_years=5").fetchone()[0]
                self.assertEqual(n,125)
                self.assertEqual(db.execute("SELECT count(*) FROM field_rates").fetchone()[0],15)
            finally:
                db.close()

    def test_prevent_private_column(self):
        with self.assertRaises(ValueError):
            check_rows("sectors",["sector","n","name"],[["Example",800,"x"]])

    def test_prevent_private_url_and_csv_formula(self):
        for label in ["https://example.org","=1+2","@user","   +X"]:
            with self.assertRaises(ValueError):
                check_rows("sectors",SCHEMAS["sectors"],[[label,22]])

    def test_forbid_local_export(self):
        with self.assertRaisesRegex(ValueError,"outside"):
            export_private(Path("unavailable.sqlite"),ROOT/"review")

    def test_cell_size_and_flags(self):
        with self.assertRaises(ValueError):
            check_rows("employers",SCHEMAS["employers"],[["Example employer",7]])
        with self.assertRaises(ValueError):
            check_rows("programs",SCHEMAS["programs"],[["School","Department","US","Economics",1,1,0,7,0]])

    def test_bad_totals_fail(self):
        wrong=copy.deepcopy(self.tables)
        wrong["cohorts"][0]["cv"]+=1
        with self.assertRaises(ValueError):
            validate(wrong)

    def test_escape_html(self):
        self.assertNotIn("<",json_html({"example":"</script><b>text</b>"}))


if __name__=="__main__":
    unittest.main()
