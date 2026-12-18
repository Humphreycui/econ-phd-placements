"""Optional offline review of a separate English v4 database. Its output is PRIVATE."""
from __future__ import annotations
import json
import sqlite3
import tempfile
from pathlib import Path
from .data import ROOT, require, sha256
from .normalize import clean_text, mapping, market, organization, source

SCHEMA = """
CREATE TABLE labels(
 pid TEXT PRIMARY KEY, in_sample INTEGER NOT NULL, source_group TEXT,
 mapping_group TEXT NOT NULL, market_group TEXT NOT NULL,
 employer_raw TEXT, employer_display TEXT, employer_rules TEXT, employer_flags TEXT,
 family_raw TEXT, family_display TEXT, family_rules TEXT, family_flags TEXT
);
CREATE TABLE text_edits(
 kind TEXT, record_id TEXT, raw TEXT NOT NULL, display TEXT NOT NULL, rules TEXT NOT NULL,
 PRIMARY KEY(kind, record_id)
);
CREATE TABLE vocabulary(
 field TEXT NOT NULL, original TEXT, short TEXT NOT NULL, records INTEGER, in_sample INTEGER
);
CREATE TABLE provenance(source_sha256 TEXT, release TEXT, note TEXT);
CREATE VIEW family_changes AS SELECT * FROM labels
 WHERE family_raw IS NOT family_display OR employer_raw IS NOT employer_display;
CREATE VIEW review_queue AS SELECT * FROM labels WHERE family_flags<>'' OR employer_flags<>'';
CREATE VIEW family_totals AS SELECT family_display, count(*) AS n FROM labels
 WHERE in_sample=1 AND family_display IS NOT NULL GROUP BY family_display;
"""

def review(path:Path, out:Path):
    path=path.resolve()
    out=out.resolve()
    require(not path.is_relative_to(ROOT) and not out.is_relative_to(ROOT),
            "Keep inputs and review files outside this repository")
    require(path.is_file() and not out.exists(),"Use an existing compatible database and a new review directory")
    digest=sha256(path)
    out.mkdir(parents=True)
    src=sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)
    src.row_factory=sqlite3.Row
    src.execute("PRAGMA query_only=ON")
    src.execute("PRAGMA trusted_schema=OFF")
    try:
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            file=Path(tmp)/"review.sqlite"
            dest=sqlite3.connect(file)
            try:
                stats=build(src,dest)
                dest.execute("INSERT INTO provenance VALUES (?,?,?)",(digest,"4.0.0","Local proposals only"))
                dest.commit()
                require(dest.execute("PRAGMA integrity_check").fetchone()[0]=="ok","SQLite integrity")
            finally:
                dest.close()
            require(digest==sha256(path),"Input changed while reading")
            file.replace(out/"PRIVATE-review.sqlite")
        (out/"PRIVATE-summary.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
        return stats
    finally:
        src.close()

def build(src,dest):
    dest.executescript(SCHEMA)
    vocab={}
    firms=[{},{}]
    sql="""SELECT pid,eligible,host,employer,org_family,mapped,is_inferred,market_basis,source,
                  sector FROM placements ORDER BY pid"""
    for r in src.execute(sql):
        a=organization(r["employer"],r["host"])
        b=organization(r["org_family"],r["host"])
        group=(source(r["source"]),mapping(r["mapped"],r["is_inferred"]),market(r["market_basis"]))
        dest.execute("INSERT INTO labels VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (r["pid"],r["eligible"],*group,r["employer"],*a,r["org_family"],*b))
        for field,new in zip(["source","mapped","market_basis"],group):
            key=(field,r[field],new)
            nums=vocab.setdefault(key,[0,0])
            nums[0]+=1
            nums[1]+=r["eligible"]
        if r["eligible"] and r["sector"]=="Private sector":
            for counts,s in zip(firms,(r["org_family"],b[0])):
                if s:
                    counts[s]=counts.get(s,0)+1
    dest.executemany("INSERT INTO vocabulary VALUES(?,?,?,?,?)",
                     [(*k,*v) for k,v in vocab.items()])
    for table,key,field in (("works","wid","title"),("placements","pid","jmp"),("experience","jid","evidence")):
        for record_id,raw in src.execute(f"SELECT {key},{field} FROM {table} ORDER BY {key}"):
            display,rules=clean_text(field,raw)
            if raw!=display:
                dest.execute("INSERT INTO text_edits VALUES(?,?,?,?,?)",(field,record_id,raw,display,rules))
    def top(d):
        return sorted([(k,v) for k,v in d.items() if v>=20],key=lambda pair:(-pair[1],pair[0]))[:10]
    summary={"same_private_sector_top_10_with_counts":top(firms[0])==top(firms[1])}
    for sample,where in [("all_records","1"),("main_sample","in_sample=1")]:
        row=dest.execute("""SELECT COUNT(*),COUNT(DISTINCT family_raw),COUNT(DISTINCT family_display),
            SUM(family_raw IS NOT family_display OR employer_raw IS NOT employer_display),
            SUM(family_flags<>'' OR employer_flags<>''),
            SUM((family_flags<>'' OR employer_flags<>'') AND
                (family_raw IS NOT family_display OR employer_raw IS NOT employer_display)),
            SUM(family_rules LIKE '%role_%' OR employer_rules LIKE '%role_%'),
            COUNT(DISTINCT mapping_group),COUNT(DISTINCT market_group),COUNT(DISTINCT source_group)
            FROM labels WHERE """+where).fetchone()
        summary[sample]=dict(zip(["records","raw_labels","proposed_labels","changed","flagged","both",
                                  "role_changes","mapping_groups","market_groups_incl_missing","source_groups"],row))
    summary["text_edits"]=dict(dest.execute("SELECT kind,COUNT(*) FROM text_edits GROUP BY kind"))
    return summary
