"""Creates a one-page weekly status report (Word) from the workbook.

It reads the input columns of the workbook (not the cached formula results,
which openpyxl cannot calculate) and applies the same rules as the Excel
formulas via pmo.metrics. So the report stays correct after people edit
the workbook, even if it was never opened in Excel.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor
from openpyxl import load_workbook

from .metrics import is_overdue, milestone_rag, risk_rag, risk_score, slip_days

RAG_COLOURS = {"Red": RGBColor(0xC0, 0x00, 0x00), "Amber": RGBColor(0xBF, 0x8F, 0x00), "Green": RGBColor(0x37, 0x86, 0x3C)}


def _d(v) -> date:
    return v.date() if isinstance(v, datetime) else v


def _rows(ws):
    header = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] is None:
            continue
        yield dict(zip(header, row))


@dataclass
class Status:
    report_date: date
    open_gaps: int = 0
    high_open_gaps: int = 0
    gaps_without_it_req: list[str] = field(default_factory=list)
    risks: list[dict] = field(default_factory=list)          # open RAID items with score and RAG
    milestones: list[dict] = field(default_factory=list)
    overdue_actions: list[dict] = field(default_factory=list)
    decisions: list[dict] = field(default_factory=list)

    @property
    def overall(self) -> str:
        """Overall project RAG: red if any red milestone or red risk, amber if any amber, else green."""
        rags = [m["rag"] for m in self.milestones] + [r["rag"] for r in self.risks]
        if "Red" in rags:
            return "Red"
        if "Amber" in rags or self.overdue_actions:
            return "Amber"
        return "Green"


def collect(path: str | Path) -> Status:
    wb = load_workbook(path)
    status = Status(report_date=_d(wb["Dashboard"]["B3"].value))

    for g in _rows(wb["Gap_Analysis"]):
        if g["Status"] not in ("Agreed", "Implemented"):
            status.open_gaps += 1
            if g["Priority"] == "High":
                status.high_open_gaps += 1
        if g["Area"] != "Process" and not g["IT requirement"]:
            status.gaps_without_it_req.append(g["Gap ID"])

    for r in _rows(wb["RAID_Log"]):
        p, i = r["Probability (1-5)"], r["Impact (1-5)"]
        rag = risk_rag(p, i, r["Status"])
        if r["Status"] not in ("Closed", "Mitigated"):
            status.risks.append({**r, "score": risk_score(p, i), "rag": rag})
    status.risks.sort(key=lambda r: -r["score"])

    for m in _rows(wb["Milestones"]):
        planned, forecast = _d(m["Planned"]), _d(m["Forecast"])
        status.milestones.append({**m, "slip": slip_days(planned, forecast),
                                  "rag": milestone_rag(planned, forecast, m["Status"])})

    for a in _rows(wb["Actions"]):
        if is_overdue(_d(a["Due"]), a["Status"], status.report_date):
            status.overdue_actions.append(a)

    status.decisions = [d for d in _rows(wb["Decisions"])]
    return status


def _rag_run(paragraph, text):
    run = paragraph.add_run(text)
    run.bold = True
    if text in RAG_COLOURS:
        run.font.color.rgb = RAG_COLOURS[text]
    return run


def _table(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    for cell, h in zip(t.rows[0].cells, headers):
        cell.text = h
    for row in rows:
        cells = t.add_row().cells
        for cell, v in zip(cells, row):
            cell.text = str(v)
    return t


def write_report(status: Status, path: str | Path) -> Path:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)

    doc.add_heading("Integration programme – weekly status report", level=1)
    p = doc.add_paragraph(f"Report date: {status.report_date:%d.%m.%Y}   ·   Overall status: ")
    _rag_run(p, status.overall)
    doc.add_paragraph("Fictional sample data for demonstration.").runs[0].italic = True

    doc.add_heading("Key figures", level=2)
    _table(doc, ["Indicator", "Value"], [
        ("Open gaps", status.open_gaps),
        ("High-priority open gaps", status.high_open_gaps),
        ("System/infrastructure gaps without IT requirement", ", ".join(status.gaps_without_it_req) or "none"),
        ("Open risks and issues (red / amber)",
         f"{sum(r['rag'] == 'Red' for r in status.risks)} / {sum(r['rag'] == 'Amber' for r in status.risks)}"),
        ("Overdue actions", len(status.overdue_actions)),
    ])

    doc.add_heading("Milestones", level=2)
    _table(doc, ["ID", "Milestone", "Planned", "Forecast", "Slip (days)", "RAG"], [
        (m["ID"], m["Milestone"], f"{_d(m['Planned']):%d.%m.%Y}", f"{_d(m['Forecast']):%d.%m.%Y}", m["slip"], m["rag"])
        for m in status.milestones
    ])

    doc.add_heading("Top risks and issues", level=2)
    _table(doc, ["ID", "Type", "Description", "Score", "RAG", "Mitigation"], [
        (r["ID"], r["Type"], r["Description"], r["score"], r["rag"], r["Mitigation / next step"]) for r in status.risks[:5]
    ])

    doc.add_heading("Overdue actions", level=2)
    if status.overdue_actions:
        _table(doc, ["ID", "Action", "Owner", "Due"], [
            (a["ID"], a["Action"], a["Owner"], f"{_d(a['Due']):%d.%m.%Y}") for a in status.overdue_actions
        ])
    else:
        doc.add_paragraph("None.")

    doc.add_heading("Decisions taken", level=2)
    for d in status.decisions:
        doc.add_paragraph(f"{d['Decision ID']} ({_d(d['Date']):%d.%m.%Y}, {d['Body']}): {d['Decision']}", style="List Bullet")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)
    return path
