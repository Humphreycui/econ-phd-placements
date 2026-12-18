"""Regression and disclosure checks for the published v4 snapshot."""
from __future__ import annotations

import json
import re
import sqlite3
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

from .data import ROOT, LANGUAGES, FIELDS, DATA, TABLES, DB_FILE, SCHEMAS, YEARS, require, read_tables
from .labels import dictionary, ZH
from .briefs import validate_brief, check_prints


def validate(x):
    m=x["methodology"][0]
    n=m["records"]
    require((n,m["schools"],m["programs"]) == (5939,162,259),"Snapshot totals changed")
    require((m["inferred"],m["unnamed"],m["cv"])==(537,245,2892),"Check identity and CV counts")
    usa=[r for r in x["programs"] if r["country"]=="US"]
    require(len({r["school"] for r in usa})==m["us_seen"]==137,"US coverage 2022–26")
    require(len({r["school"] for r in usa if any(r["y"+str(y)] for y in YEARS[:-1])})==
            m["us_seen_2022_25"]==135,"US coverage 2022–25")
    require((m["us_placements_2022_25"],m["us_awards_2022_25"],m["us_above_awards"])==(4588,5797,15),"US benchmarks")
    require(sum(r["y2026"] for r in x["programs"])==161,"Preliminary cohort")
    require(len({r["school"] for r in x["programs"] if r["y2026"]})==117,"2026 schools")
    require({k["year"] for k in x["cohorts"]}==set(YEARS),"Wrong years")
    all_records={r["year"]:r for r in x["cohorts"] if r["sample"]=="all"}
    panel={r["year"]:r for r in x["cohorts"] if r["sample"]=="panel"}
    require([all_records[y]["n"] for y in YEARS]==[1290,1260,1230,1134,1025],"Cohort totals")
    require([panel[y]["n"] for y in YEARS]==[1115,1044,1049,999,964],"Fixed-program totals")
    for name in ["sectors","fields","countries","evidence","field_year"]:
        require(sum(r["n"] for r in x[name])==n, f"Total mismatch in {name}")
    for c in ["cv","prior_work","earlier_paper","early_date_check","later_paper"]:
        require(sum(r[c] for r in all_records.values())==sum(r[c] for r in x["evidence"]),f"Evidence mismatch: {c}")
    require([sum(r[c] for r in x["evidence"]) for c in ("cv","prior_work","earlier_paper","early_date_check","later_paper")]
            ==[2892,2394,1088,1123,933],"Evidence totals")
    require(sum(r["n"] for r in x["faculty"])==1896,"Faculty count")
    require(sum(r["n"] for r in x["industries"])==1268,"Private count")
    jobs={r["jobtype"]:r["n"] for r in x["experience"] if r["destination"]=="Private sector"}
    require([jobs[k] for k in ("RA or predoc","Teaching assistant","Internship","Research position")]
            ==[183,150,119,61],"Private-sector experience totals changed")
    require(sum(r["n"] for r in x["employers"][:3])==334,"Employer count")
    require(sum(r["n"] for r in x["paired"])==1702,"Matched total")
    require(all(r["school_years"]==117 and r["schools"]==32 for r in x["paired"]),"Matched pairs")
    require([r["n"] for r in x["publications"]]==[1088,556,933],"Article windows")
    require(len(x["programs"])==259 and len({r["school"] for r in x["programs"]})==162,"Directory")
    require(sum(r["all_five"] for r in x["coverage"])==125,"Panel count")
    require(sum(r["y"+str(y)] for r in x["programs"] for y in YEARS)==953,"Program-year coverage")
    for field in FIELDS:
        a=[r for r in x["programs"] if r["field"]==field]
        b=next(r for r in x["coverage"] if r["field"]==field)
        counts=next(r for r in x["fields"] if r["field"]==field)
        require(len(a)==b["programs"]==counts["programs"],field)
        require(sum(all(r[f"y{y}"] for y in YEARS) for r in a)==b["all_five"],"Panel")
        for y in YEARS:
            g=next(r for r in x["field_year"] if r["field"]==field and r["year"]==y)
            require(sum(r[f"y{y}"] for r in a)==b[f"y{y}"]==g["programs"],"Directory coverage")
        for k in ["n","faculty","postdoc","private_sector","public_sector"]:
            require(sum(r[k] for r in x["field_year"] if r["field"]==field)==counts[k],"Field total")
    for year in YEARS:
        for k in ["n","faculty","postdoc","private_sector","public_sector"]:
            require(sum(r[k] for r in x["field_year"] if r["year"]==year)==all_records[year][k],"Annual total")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.sections=0

    def handle_starttag(self,tag,attrs):
        if tag=="section":
            self.sections+=1
        if tag=="a":
            self.links.append(dict(attrs).get("href",""))


def workbook(path,lang,tables):
    from .sheets import workbook_data
    expected=workbook_data(tables,lang)["sheets"]
    with zipfile.ZipFile(path) as book:
        require(book.testzip() is None,"Broken workbook")
        sheets=[p for p in book.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml",p)]
        require(len(sheets)==17,"Workbook must have overview, guide and 15 data tabs")
        require(not any("externalLinks/" in n or "vbaProject.bin" in n for n in book.namelist()),"External workbook data")
        for p in sheets:
            data=ET.fromstring(book.read(p))
            require(not [c for c in data.iterfind(".//{*}c") if c.get("t")=="e"],"Excel error")
        summary=ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        values={c.get("r"):c.findtext("{*}v") for c in summary.iterfind(".//{*}c")}
        require([float(values["C"+str(row)]) for row in range(6,11)]==[1290,1260,1230,1134,1025],"Workbook cohort counts")
        require(abs(float(values["E14"])-236/743)<0.0001,"Workbook applied postdocs")
        group=ET.fromstring(book.read("xl/worksheets/sheet16.xml"))
        require(len(list(group.iterfind(".//{*}row")))>=262,"Workbook directory")
        names=ET.fromstring(book.read("xl/workbook.xml")).findall(".//{*}sheet")
        require([s.get("name") for s in names[2:]]==[s["name"] for s in expected],"Tab order")
        require(all(s.get("state","visible")=="visible" for s in names),"Hidden workbooks")
        strings=[]
        if "xl/sharedStrings.xml" in book.namelist():
            strings=["".join(item.itertext()) for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for i,spec in enumerate(expected,3):
            xml=ET.fromstring(book.read(f"xl/worksheets/sheet{i}.xml"))
            rows=[spec["headers"]]+spec["values"]
            cells={c.get("r"):c for c in xml.iterfind(".//{*}c")}
            for y,row in enumerate(rows,3):
                for x,want in enumerate(row):
                    address=f"{chr(65+x)}{y}"
                    cell=cells[address]
                    actual=cell.findtext("{*}v")
                    require(cell.find("{*}f") is None,"Unexpected data formula")
                    if cell.get("t")=="s":
                        actual=strings[int(actual)]
                    elif cell.get("t")=="inlineStr":
                        actual="".join(cell.find("{*}is").itertext())
                    match=actual==want if isinstance(want,str) else abs(float(actual)-want)<1e-9
                    require(match,f"Workbook differs from public data: {lang} {spec['name']} {address}")


def artifacts(x):
    with zipfile.ZipFile(DATA/"all-tables.zip") as z:
        require(set(z.namelist())=={k+".csv"for k in x},"CSV archive members")
        for n in z.namelist():
            require(z.read(n)==(TABLES/n).read_bytes(),"Stale CSV archive")
    db=sqlite3.connect(DB_FILE.resolve().as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    try:
        require(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok","SQLite integrity")
        require(db.execute("PRAGMA freelist_count").fetchone()[0]==0,"Unused pages in SQLite")
        names={(r[0],r[1])for r in db.execute("SELECT name,type FROM sqlite_schema WHERE type IN ('table','view')")}
        views={"cohort_rates","field_rates","program_coverage","matched_difference","evidence_rates"}
        require(names=={(k,"table")for k in x}|{(k,"view")for k in views},"Unexpected relation")
        for name,data in x.items():
            require([dict(r)for r in db.execute(f'SELECT * FROM "{name}" ORDER BY rowid')]==data,name)
        require(round(db.execute("SELECT postdoc_pp FROM matched_difference").fetchone()[0],1)==19.8,"Paired estimate")
        db.execute("PRAGMA query_only=ON")
        db.executescript((ROOT/"sql/examples.sql").read_text(encoding="utf8"))
    finally:
        db.close()
    require((ROOT/"docs/DICTIONARY.md").read_text(encoding="utf8")==dictionary(),"Rebuild the dictionary")
    page=(ROOT/"index.html").read_text(encoding="utf8")
    data=json.loads(page.split('id="study">',1)[1].split("</script>",1)[0])
    require(data=={"tables":x,"zh":ZH},"Stale or extra embedded data")
    require("connect-src 'none'" in page,"Offline policy missing")
    h=Page()
    h.feed(page)
    for link in h.links:
        if not link.startswith("#"):
            require(not link.startswith(("https:","http:")) and (ROOT/link).is_file(),link)
    sources={"www.econphdplacements.com","github.com","econ-faculty.github.io","ideas.repec.org",
             "www.crossref.org","support.econjobmarket.org","nces.ed.gov","www150.statcan.gc.ca"}
    for lang in LANGUAGES:
        folder=ROOT/"reports"/lang
        pdf=(folder/"brief.pdf").read_bytes()
        require(pdf.startswith(b"%PDF") and len(re.findall(rb"/Type\s*/Page\b",pdf))==7,"PDF page count")
        brief=(folder/"brief.html").read_text(encoding="utf8")
        h=Page();h.feed(brief)
        require(h.sections==7 and "5,939" in brief,"Brief pages")
        require(all(link.startswith("https://") and link.split("/")[2] in sources for link in h.links),"Unexpected link in brief")
        validate_brief(brief,x,lang)
        workbook(folder/"placements.xlsx",lang,x)
    check_prints()


def verify():
    x=read_tables()
    validate(x)
    artifacts(x)
    print("Verified 15 aggregate tables, 5 views, the dashboard, both briefs, PDF fingerprints, workbooks and core findings.")
