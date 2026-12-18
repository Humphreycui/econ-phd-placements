"""Derive the figures most liable to transcription errors in both HTML briefs."""
from __future__ import annotations

import json
import re
from html import escape
from .data import ROOT, LANGUAGES, require, sha256
from .labels import ZH

EN_NAMES = {"Postdoc": "Postdoctoral position", "Other academic": "Other academic position"}
GROUPS = ("Faculty title", "Postdoc", "Private sector")
COLORS = ("#096c63", "#365985", "#b55428")


def figures(tables, language):
    require(language in LANGUAGES, "Unknown language")
    zh = language == "zh-CN"
    n = tables["methodology"][0]["records"]
    counts = {r["sector"]: r["n"] for r in tables["sectors"]}
    require(len(counts) == 10 and sum(counts.values()) == n, "Incomplete first-job totals")
    faculty, postdoc, private = (counts[k] for k in GROUPS)
    headline = (
        f"在美国和加拿大博士项目公开可查的 {n:,} 条就业记录中，{faculty/n:.1%} 的毕业生获得高校教职，"
        f"{postdoc/n:.1%} 从事博士后研究，{private/n:.1%} 进入企业。就业地点涵盖全球。"
        if zh else
        f"Among {n:,} documented placements from US and Canadian programs, {faculty/n:.1%} had a faculty title, "
        f"{postdoc/n:.1%} started a postdoc and {private/n:.1%} entered the private sector. "
        "The sample includes jobs worldwide."
    )
    bars = []
    for key, value in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        label = ZH[key] if zh else EN_NAMES.get(key, key)
        share = "&lt;0.1%" if 0 < value/n < .001 else f"{value/n:.1%}"
        width = value/max(counts.values())
        color = COLORS[GROUPS.index(key)] if key in GROUPS else "#7b9396"
        bars.append(
            f'<div class="bar"><span>{escape(label)}</span>'
            f'<div><i style="width:{width:.3%};background:{color}"></i></div>'
            f'<b>{value:,}</b><em>{share}</em></div>'
        )
    experience = {r["jobtype"]: r["n"] for r in tables["experience"]
                  if r["destination"] == "Private sector"}
    ra, ta, internship = (experience[k] for k in ("RA or predoc", "Teaching assistant", "Internship"))
    require(all(0 <= count <= private for count in experience.values()), "Experience count out of range")
    history = (
        f"在 {private:,} 条企业首职记录中，<b>{ra:,}</b> 条可查到研究助理或博士前研究经历，"
        f"<b>{ta:,}</b> 条有助教经历，<b>{internship:,}</b> 条有实习记录。同一人可能有多种经历。"
        if zh else
        f"Of {private:,} private-sector placements, we found earlier research assistant or predoctoral roles "
        f"for <b>{ra:,}</b>, teaching assistant roles for <b>{ta:,}</b> and internships for <b>{internship:,}</b>. "
        "One graduate can appear in several categories."
    )
    return {"headline": headline, "destinations": "\n".join(bars), "private-experience": history}


def render(text, tables, language):
    for name, value in figures(tables, language).items():
        start, end = f"<!-- begin:{name} -->", f"<!-- end:{name} -->"
        require(text.count(start) == text.count(end) == 1, f"Missing or repeated block {name}")
        prefix, rest = text.split(start)
        require(end in rest, f"Bad block order {name}")
        page = 3 if name == "private-experience" else 1
        require(len(re.findall(r"<section\b", prefix)) == page, f"Wrong page for {name}")
        text = prefix + start + value + end + rest.split(end, 1)[1]
    return text


def validate_brief(text, tables, language):
    require(text == render(text, tables, language), f"Outdated {language} brief figures. Rebuild from CSVs.")


def check_prints(folder=ROOT/"reports"):
    """Verify a PDF is the one produced alongside this exact HTML by the printer."""
    manifest = json.loads((folder/"print-manifest.json").read_text(encoding="utf8"))
    expected = {f"{lang}/brief.{ext}": sha256(folder/lang/f"brief.{ext}")
                for lang in LANGUAGES for ext in ("html", "pdf")}
    require(manifest == expected, "HTML or PDF changed. Review and print both reports again.")
