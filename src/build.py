"""Rebuild deterministic offline assets, including an aggregate-only SQLite database."""
import zipfile
from .data import ROOT,DATA,TABLES,SCHEMAS,read_tables,build_db,json_html
from .labels import dictionary,ZH
from .briefs import render
from .data import LANGUAGES


def write(target, text):
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(text.rstrip()+"\n",encoding="utf-8",newline="\n")


def build():
    tables=read_tables()
    html={}
    for lang in LANGUAGES:
        path=ROOT/"reports"/lang/"brief.html"
        html[path]=render(path.read_text(encoding="utf-8"),tables,lang)
    for path,content in html.items():
        write(path,content)
    build_db(tables)
    web=ROOT/"src"/"site"
    read=lambda name:(web/name).read_text(encoding="utf-8")
    layout=read("template.html").replace("@@CSS@@",read("style.css")).replace("@@JS@@",read("app.js"))
    payload={"tables":tables,"zh":ZH}
    write(ROOT/"index.html",layout.replace("@@DATA@@",json_html(payload)))
    write(ROOT/"docs"/"DICTIONARY.md",dictionary())
    with zipfile.ZipFile(DATA/"all-tables.zip","w") as z:
        for name in sorted(SCHEMAS):
            file=TABLES/(name+".csv")
            entry=zipfile.ZipInfo(file.name,date_time=(2026,12,17,0,0,0))
            entry.create_system=3
            entry.external_attr=0o100644<<16
            z.writestr(entry,file.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    print("Built index.html, aggregate SQLite, CSV archive, bilingual dictionary and brief figures.")
