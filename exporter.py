"""
exporter.py
Export helpers for DONNA AI.

Supported formats:
- PDF (report-style)
- Markdown
- JSON
- CSV (for tabular data)
"""

from __future__ import annotations

import csv
import json
from io import BytesIO, StringIO
from typing import Any, Dict, List

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def export_pdf(query: str, report: Dict[str, Any]) -> BytesIO:
    """
    Render a structured report dict into a branded PDF suitable for briefings.
    """
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72,
    )
    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    title_style.textColor = HexColor("#FF6B35")
    title_style.fontSize = 18
    title_style.spaceAfter = 12

    h1 = styles["Heading1"]
    h1.textColor = HexColor("#FF8C42")
    h1.fontSize = 14

    h2 = styles["Heading2"]
    h2.fontSize = 12

    normal = styles["Normal"]
    normal.fontSize = 10

    story: List[Any] = []
    story.append(Paragraph("DONNA AI – Intelligence Report", title_style))
    story.append(Paragraph(f"Query: {query}", h2))
    story.append(Spacer(1, 12))

    exec_summary = report.get("executive_summary") or "No executive summary available."
    story.append(Paragraph("Executive Summary", h1))
    story.append(Paragraph(exec_summary.replace("\n", "<br/>"), normal))
    story.append(Spacer(1, 8))

    methodology = report.get("methodology") or {}
    if methodology:
        story.append(Paragraph("Methodology", h1))
        for key, value in methodology.items():
            if isinstance(value, list):
                text = ", ".join(str(v) for v in value)
            else:
                text = str(value)
            story.append(Paragraph(f"<b>{key.title()}</b>: {text}", normal))
        story.append(Spacer(1, 8))

    for section_name, key in (
        ("Dark Web Findings", "dark_web_findings"),
        ("Surface Web Findings", "surface_web_findings"),
    ):
        findings = report.get(key) or []
        story.append(Paragraph(section_name, h1))
        if not findings:
            story.append(Paragraph("No findings recorded.", normal))
            continue
        for idx, finding in enumerate(findings, 1):
            story.append(
                Paragraph(
                    f"<b>Finding {idx}: {finding.get('title','Untitled')}</b>",
                    h2,
                )
            )
            story.append(Paragraph(finding.get("summary", ""), normal))
            if finding.get("source_ref"):
                story.append(
                    Paragraph(f"<i>Source:</i> {finding['source_ref']}", normal)
                )
            if finding.get("confidence"):
                story.append(
                    Paragraph(
                        f"<i>Confidence:</i> {finding['confidence']}", normal
                    )
                )
            story.append(Spacer(1, 6))

    low_conf = report.get("low_confidence_signals") or []
    story.append(Spacer(1, 10))
    story.append(Paragraph("Low-Confidence Signals", h1))
    if low_conf:
        for sig in low_conf:
            story.append(Paragraph(f"• {sig}", normal))
    else:
        story.append(Paragraph("None recorded.", normal))

    sources = report.get("source_index") or []
    story.append(Spacer(1, 10))
    story.append(Paragraph("Source Index", h1))
    for src in sources:
        url = src.get("url") or "unknown"
        cred = src.get("credibility") or "unknown"
        story.append(Paragraph(f"{url} — credibility: {cred}", normal))

    doc.build(story)
    buf.seek(0)
    return buf


def export_markdown(report: Dict[str, Any]) -> BytesIO:
    """Serialize a structured report dict as a markdown document."""
    lines: List[str] = []
    lines.append("# DONNA AI – Intelligence Report")
    lines.append("")

    if report.get("executive_summary"):
        lines.append("## Executive Summary")
        lines.append(report["executive_summary"])
        lines.append("")

    if report.get("methodology"):
        lines.append("## Methodology")
        for key, value in report["methodology"].items():
            lines.append(f"- **{key.title()}**: {value}")
        lines.append("")

    def _append_findings(title: str, findings_key: str) -> None:
        findings = report.get(findings_key) or []
        lines.append(f"## {title}")
        if not findings:
            lines.append("_No findings recorded._")
            lines.append("")
            return
        for idx, f in enumerate(findings, 1):
            lines.append(f"### Finding {idx}: {f.get('title','Untitled')}")
            lines.append(f.get("summary", ""))
            if f.get("source_ref"):
                lines.append(f"- **Source**: {f['source_ref']}")
            if f.get("confidence"):
                lines.append(f"- **Confidence**: {f['confidence']}")
            lines.append("")

    _append_findings("Dark Web Findings", "dark_web_findings")
    _append_findings("Surface Web Findings", "surface_web_findings")

    low = report.get("low_confidence_signals") or []
    lines.append("## Low-Confidence Signals")
    if low:
        for sig in low:
            lines.append(f"- {sig}")
    else:
        lines.append("_None recorded._")
    lines.append("")

    sources = report.get("source_index") or []
    lines.append("## Source Index")
    for src in sources:
        url = src.get("url") or "unknown"
        cred = src.get("credibility") or "unknown"
        lines.append(f"- {url} — credibility: {cred}")

    content = "\n".join(lines)
    return BytesIO(content.encode("utf-8"))


def export_json(data: Dict[str, Any]) -> BytesIO:
    return BytesIO(json.dumps(data, indent=2, default=str).encode("utf-8"))


def export_csv(rows: List[Dict[str, Any]]) -> BytesIO:
    """
    Export a list of flat dicts as CSV. Keys from the first row define columns.
    """
    output = StringIO()
    if not rows:
        return BytesIO(output.getvalue().encode("utf-8"))

    fieldnames = list(rows[0].keys())
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)

    return BytesIO(output.getvalue().encode("utf-8"))
