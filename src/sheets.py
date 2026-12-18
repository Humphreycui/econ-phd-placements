"""Map public table values to the expected cells in the two prebuilt workbooks."""
from .data import LANGUAGES, SCHEMAS
from .labels import TABLES, LABEL, ZH


def workbook_data(tables, lang):
    idx = LANGUAGES.index(lang)
    sheets = []
    order = ["cohorts","fields","paired","sectors","evidence","publications","experience",
             "industries","employers","faculty","countries","field_year","coverage","programs","methodology"]
    for name in order:
        spec = TABLES[name]
        fields = SCHEMAS[name]

        def local(k,v):
            if not idx or k in ("department","school","employer"):
                return v
            return ZH.get(v,v)
        headers = [LABEL[k][idx] for k in fields]
        records = [[local(k,r[k]) for k in fields] for r in tables[name]]
        if name == "methodology":
            fields = ["stat", "n"]
            records = [list(v) for v in zip(headers,records[0])]
            headers = ["Measure","Count"] if not idx else ["指标","数量"]
        sheets.append(dict(name=spec[idx], code=name, fields=fields, headers=headers,
                           note=spec[2+idx], values=records))
    return dict(lang=lang, sheets=sheets)
