"""Conservative, reversible display rules for a local review. No data retrieval."""
from __future__ import annotations
import re

# Match only standalone role labels separated from an organization. Keep the
# original string and every matched rule in a separate audit table.
ROLE = (r"(?:(?:visiting |adjunct |clinical |instructional |research |teaching |assistant |"
        r"associate |full |tenure[- ]track )*professor(?: of economics)?|"
        r"post[. -]?doc(?:toral)?(?: (?:research |teaching )?(?:scholar|associate|"
        r"fellow|researcher|position))?|adjunct faculty|lecturer|instructor|"
        r"(?:senior |health |research |staff )?economist|"
        r"research (?:associate|fellow|scientist)|assistant professor of economics)")
DELIM = r"(?:\s*[,·:]\s+|\s+(?:at|[-–—])\s+)"
PREFIX = re.compile(r"^"+ROLE+DELIM+r"(.+)$",re.I)
TAIL = re.compile(r"^(.+?)\s+\(\s*(?:"+ROLE+r"|tenure[- ]track)\s*\)\s*$",re.I)
AFTER = re.compile(r"^(.+?)"+DELIM+ROLE+r"(?:,?\s*\(?20\d\d[–-](?:20)?\d{0,2}\)?)?$",re.I)
SIGNAL = re.compile(r"\b(?:post[. -]?doc\w*|professors?|lecturer|instructor|economist|research (?:fellow|associate|scientist)|adjunct faculty)\b",re.I)
MIXED = re.compile(r"\s+/\s+|;|\b(?:then|concurrent|followed by|joint appointment)\b|"
                   r"(?<=\w) (?:and|&) (?:the )?(?:(?:\w+ ){0,3}(?:University|College|Institute)\b|"
                   r"Princeton\b|Yale\b|Harvard\b|Stanford\b)",re.I)
# Match whole labels only. Never turn a school, laboratory, affiliated institution
# or hospital into a university with a substring replacement.
ACADEMIC = {"Princeton":"Princeton University","Harvard":"Harvard University",
            "Stanford":"Stanford University","Yale":"Yale University",
            "The University of Chicago":"University of Chicago",
            "the University of Chicago":"University of Chicago",
            "St.Olaf College":"St. Olaf College"}

def organization(original, host):
    if not original:
        return original, "", ""
    s = original.strip()
    rules = ["spaces"] if s != original else []
    problems = []
    if MIXED.search(s) or re.search(r"\buniversity\b.*\buniversity\b",s,re.I):
        return original, "", "possible_multiple"
    for regex, rule in [(PREFIX,"role_prefix"),(TAIL,"role_parentheses"),(AFTER,"role_suffix")]:
        match = regex.fullmatch(s)
        if not match:
            continue
        rest = match[1].strip()
        if len(rest)<2 or not any(c.isalpha() for c in rest) or rest[0] in "([{,-":
            continue
        if rest.casefold() in {"china","canada","korea","south korea","united states","australia",
                              "japan","united kingdom","france","germany","singapore","india"}:
            return original, "", "geography_only"
        s = rest
        rules.append(rule)
    if host=="University" and s in ACADEMIC:
        s = ACADEMIC[s]
        rules.append("exact_academic_alias")
    if SIGNAL.search(s):
        problems.append("role_like_text")
    if "(" in s or ")" in s:
        problems.append("parentheses")
    if " · " in s or re.search(r"\b(?:school|dept|department|faculty|division) of\b",s,re.I):
        problems.append("subunit")
    if re.search(r"\b20\d\d\b",s):
        problems.append("date")
    if rules and len(s.split())==1 and host=="University":
        problems.append("shorthand")
    return s, "|".join(rules), "|".join(problems)

def mapping(value, inferred):
    if inferred:
        return "inferred"
    if value=="Unnamed":
        return "unnamed"
    if value=="Independent reverse lookup":
        return "reverse"
    if value in ("Named in source","Named by the department"):
        return "source_named"
    if re.search(r"advis[eo]r",value or "",re.I):
        return "advisor"
    if value in ("Department confirms destination","Department identifies first job"):
        return "department"
    if value in ("Employed at graduation","Position held at graduation"):
        return "continuing_role"
    if value in ("Degree and employment timeline","Degree and same-year appointment"):
        return "degree_appointment"
    raise ValueError("Unexpected mapping basis. Review before using.")

def market(value):
    if not value:
        return "missing"
    if value=="Market unverified":
        return "unverified"
    if value in ("Degree field","Joint economics degree and economics position"):
        return "degree"
    if value=="Registry corroboration":
        return "registry"
    if value in ("Economics committee evidence","Economics advisor placement"):
        return "committee_advisor"
    if value=="Economics appointment on placement record" or value.startswith("The Economics department lists this employer"):
        return "department_appointment"
    if value in ("Named market profile in labor economics","Economics track or market evidence",
                 "Economics fields on market CV and economic research position"):
        return "market_track"
    raise ValueError("Unexpected market basis. Review before using.")

def source(value):
    if value in ("Advisor","Advisor placement list","Advisor’s degree list","Doctoral supervisor"):
        return "Advisor"
    return value

def clean_text(field, original):
    if not original:
        return original,""
    s = original
    rules = []
    if field=="title":
        # In this snapshot the byte error occurs only in this possessive.
        s = s.replace("Women\x90s", "Women’s")
        if s!=original:
            rules.append("possessive_encoding")
    if field in ("jmp","evidence"):
        s = re.sub(r"^\s*[●○■▪•\x88]+\s*","",s)
        if s!=original:
            rules.append("leading_bullet")
    if field=="evidence":
        cleaned = re.sub(r"\s*\[\x80\]\s*", " · ", s)
        cleaned = re.sub(r"\s*[■\x88]\s*", " · ", cleaned)
        cleaned = re.sub(r"(?: ·){2,} "," · ",cleaned)
        if cleaned!=s:
            rules.append("inline_separator")
        s=cleaned
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufffd]",s):
        raise ValueError("Unfamiliar encoding. Inspect the source before editing.")
    return s,"|".join(rules)
