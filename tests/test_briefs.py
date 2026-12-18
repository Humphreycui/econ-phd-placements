"""Check both languages against the public CSVs. No browser or PDF dependency."""
import copy
import re
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.briefs import validate_brief, check_prints, render
from src.data import LANGUAGES, ROOT, read_tables
from src.verify import validate


class BriefTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = read_tables()
        cls.briefs = {lang: (ROOT/"reports"/lang/"brief.html").read_text(encoding="utf-8")
                      for lang in LANGUAGES}

    def test_reject_old_teaching_assistant_count(self):
        for lang, text in self.briefs.items():
            with self.subTest(language=lang):
                self.assertIn("<b>150</b>", text)
                old = text.replace("<b>150</b>", "<b>62</b>")
                with self.assertRaisesRegex(ValueError, "Outdated"):
                    validate_brief(old, self.tables, lang)
                self.assertEqual(render(old, self.tables, lang), text)

    def test_reject_changed_input(self):
        changed = copy.deepcopy(self.tables)
        for row in changed["experience"]:
            if row["destination"] == "Private sector" and row["jobtype"] == "Teaching assistant":
                row["n"] = 62
        with self.assertRaisesRegex(ValueError, "experience totals"):
            validate(changed)
        for text in self.briefs.values():
            lang = "zh-CN" if "高校教职" in text else "en"
            self.assertIn("<b>62</b>", render(text, changed, lang))

    def test_order_and_colors(self):
        totals = sorted((r["n"] for r in self.tables["sectors"]), reverse=True)
        for lang, text in self.briefs.items():
            with self.subTest(language=lang):
                chart = text.split("<!-- begin:destinations -->")[1].split("<!-- end:destinations -->")[0]
                counts = [int(n.replace(",","")) for n in re.findall(r"<b>([\d,]+)</b>", chart)]
                self.assertEqual(counts, totals)
                self.assertEqual(re.findall(r"background:(#[a-f0-9]+)", chart)[:3],
                                 ["#096c63", "#365985", "#b55428"])
                self.assertEqual(re.findall(r"<span>(.*?)</span>", chart)[:3],
                                 ["高校教职","博士后","企业"] if lang == "zh-CN"
                                 else ["Faculty title","Postdoctoral position","Private sector"])

    def test_missing_section_rejected(self):
        for lang, text in self.briefs.items():
            with self.assertRaisesRegex(ValueError, "Missing or repeated"):
                validate_brief(text.replace("<!-- begin:private-experience -->",""),self.tables,lang)

    def test_stale_print_rejected(self):
        with TemporaryDirectory() as td:
            root = Path(td)/"reports"
            shutil.copytree(ROOT/"reports", root)
            check_prints(root)
            for path in (root/"en"/"brief.pdf",root/"zh-CN"/"brief.html"):
                data = path.read_bytes()
                path.write_bytes(data+b" ")
                with self.assertRaisesRegex(ValueError, "print both"):
                    check_prints(root)
                path.write_bytes(data)


if __name__ == "__main__":
    unittest.main()
