"""Tools for the disclosure-limited, bilingual placement study. Standard library only."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TABLES = DATA / "tables"
DB_FILE = DATA / "placements.sqlite"
YEARS = tuple(range(2022, 2027))
LANGUAGES = ("en", "zh-CN")
FIELDS = ("Economics", "ARE & applied", "Interdisciplinary")
# No arbitrary columns can be passed from a private database to a public export.
SCHEMAS = {
    "cohorts": "sample year n faculty postdoc private_sector public_sector university_unspecified cv prior_work earlier_paper same_year_paper later_paper early_date_check",
    "sectors": "sector n",
    "fields": "field programs n faculty postdoc private_sector public_sector cv prior_work earlier_paper later_paper",
    "field_year": "field year programs n faculty postdoc private_sector public_sector",
    "countries": "country schools programs n faculty postdoc private_sector public_sector",
    "paired": "field schools school_years n faculty_share postdoc_share private_share public_share unspecified_share",
    "industries": "industry n",
    "employers": "employer n",
    "publications": "timing n article_links",
    "evidence": "category n cv prior_work earlier_paper early_date_check later_paper",
    "experience": "destination jobtype n",
    "coverage": "field programs all_five y2022 y2023 y2024 y2025 y2026 unnamed inferred",
    "programs": "school department country field y2022 y2023 y2024 y2025 y2026",
    "methodology": "records schools programs inferred unnamed cv reconstructed advisor continued degree_months proxy_months postdocs_with_followup tenure_documented reverse_checks registry_events no_destination unconfirmed_leads market_unverified finance_unverified us_benchmark us_seen us_seen_2022_25 us_placements_2022_25 us_awards_2022_25 us_above_awards",
    "faculty": "category n",
}
SCHEMAS = {k: v.split() for k,v in SCHEMAS.items()}
TEXT = set("sample sector field country industry employer timing category destination jobtype school department".split())
TEXT_UNSAFE = re.compile(r"(?i)(https?://|www\.|mailto:|file:/|[a-z]:\\users\\|@|(?:^\s*)[=+\-]|[\x00-\x1f\x7f-\x9f\ufffd])")
KEYS = dict(cohorts="sample year", sectors="sector", fields="field", field_year="field year",
            countries="country", paired="field", industries="industry", employers="employer",
            publications="timing", evidence="category", experience="destination jobtype",
            coverage="field",programs="school department country field", faculty="category")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sql_type(k):
    return "TEXT" if k in TEXT else ("REAL" if k.endswith("_share") else "INTEGER")


def typed(k, v):
    require(v is not None and v != "", f"Empty {k}")
    if k in TEXT:
        require(isinstance(v,str) and len(v) <= 175 and not TEXT_UNSAFE.search(v), f"Unsafe label in {k}")
        return v
    if k.endswith("_share"):
        p = float(v)
        require(0 <= p <= 1, f"Out-of-bounds proportion in {k}")
        return p
    require(re.fullmatch(r"[0-9]+", str(v)), f"Invalid count in {k}")
    return int(v)


def check_rows(name, headers, records):
    require(headers == SCHEMAS[name], f"Unexpected columns in {name}")
    result = []
    for source in records:
        require(len(source) == len(headers), f"Unexpected width in {name}")
        row = {k: typed(k,v) for k,v in zip(headers,source)}
        if "year" in row:
            require(row["year"] in YEARS, "Cohort outside release")
        if "field" in row:
            require(row["field"] in FIELDS, "Unknown field")
        if "country" in row:
            require(row["country"] in ("US","CA"), "Unknown country")
        if name == "programs":
            require(all(row[f"y{y}"] in (0,1) for y in YEARS), "Expected binary coverage")
        if name in ("employers", "experience"):
            require(row["n"] >= (20 if name == "employers" else 10), "Small cell")
        result.append(row)
    require(result, f"No results for {name}")
    return result


def read_tables(folder=TABLES):
    result = {}
    for table in SCHEMAS:
        with (folder / (table + ".csv")).open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f)
            result[table] = check_rows(table, next(reader), reader)
    return result


def export_private(path, directory):
    """Run fixed SELECTs on a compatible, lawfully held local snapshot, outside the checkout."""
    directory = directory.resolve()
    require(not directory.is_relative_to(ROOT), "Review new exports outside the repository")
    require(not directory.exists(), "Choose a new review directory")
    sql = (ROOT / "sql/aggregate.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- table: ([a-z_]+)\s*$", sql, flags=re.M)
    statements = dict(zip(parts[1::2], parts[2::2]))
    require(list(statements) == list(SCHEMAS), "Review changed export schema")
    con = sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True)
    results = {}
    try:
        con.execute("PRAGMA query_only=ON")
        con.execute("PRAGMA trusted_schema=OFF")
        for table, query in statements.items():
            cur = con.execute(query)
            results[table] = check_rows(table, [c[0] for c in cur.description], cur)
    finally:
        con.close()
    directory.mkdir(parents=True)
    for table, rows in results.items():
        with (directory / (table+".csv")).open("w", encoding="utf-8-sig",newline="") as f:
            w = csv.DictWriter(f, fieldnames=SCHEMAS[table], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return results


def build_db(tables, output=DB_FILE):
    """Always create a fresh file, never DELETE from or copy a person-level database."""
    require(set(tables) == set(SCHEMAS), "Unexpected tables")
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        tmp = Path(temp) / "aggregate.sqlite"
        con = sqlite3.connect(tmp)
        try:
            con.execute("PRAGMA user_version=4")
            for table, columns in SCHEMAS.items():
                declarations = [f'"{k}" {sql_type(k)} NOT NULL' for k in columns]
                if table in KEYS:
                    declarations.append("PRIMARY KEY ("+",".join(KEYS[table].split())+")")
                con.execute(f'CREATE TABLE "{table}" (' + ", ".join(declarations) + ")")
                places = ",".join("?" for _ in columns)
                con.executemany(f'INSERT INTO "{table}" VALUES ({places})',
                                ([r[k] for k in columns] for r in tables[table]))
            con.executescript((ROOT / "sql/views.sql").read_text(encoding="utf-8"))
            con.commit()
            require(con.execute("PRAGMA integrity_check").fetchone()[0]=="ok","SQLite integrity failed")
        finally:
            con.close()
        tmp.replace(output)


def json_html(payload):
    text = json.dumps(payload, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    for char in "&<>\u2028\u2029":
        text = text.replace(char, "\\u%04x" % ord(char))
    return text


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()
