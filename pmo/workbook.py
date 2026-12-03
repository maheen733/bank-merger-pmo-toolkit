"""Builds the integration management workbook (Excel) with openpyxl.

Sheets: Dashboard, Gap_Analysis, Requirements, RAID_Log, Decisions,
Milestones, Actions. Ratings are Excel formulas, so the workbook keeps
working when people edit it; drop-down lists keep entries consistent.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

from . import data as sample
from .metrics import RISK_AMBER, RISK_RED, SLIP_RED_DAYS

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
RED = PatternFill("solid", fgColor="F4B6B6")
AMBER = PatternFill("solid", fgColor="FFE699")
GREEN = PatternFill("solid", fgColor="C6E0B4")
GREY = PatternFill("solid", fgColor="D9D9D9")
DATE_FMT = "DD.MM.YYYY"


def _sheet(wb, title, headers, rows, widths, table_name):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for r in rows:
        ws.append(list(r))
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if isinstance(cell.value, date):
                cell.number_format = DATE_FMT
    ws.freeze_panes = "B2"
    last = f"{get_column_letter(len(headers))}{max(ws.max_row, 2)}"
    table = Table(displayName=table_name, ref=f"A1:{last}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(table)
    return ws


def _dropdown(ws, col_letter, options, rows=200):
    dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
    dv.add(f"{col_letter}2:{col_letter}{rows}")
    ws.add_data_validation(dv)


def _rag_colours(ws, rng):
    for text, fill in (("Red", RED), ("Amber", AMBER), ("Green", GREEN)):
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{text}"'], fill=fill))
    for text in ("Done", "Closed", "Mitigated"):
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{text}"'], fill=GREY))


def build_workbook(path: str | Path, report_date: date = sample.REPORT_DATE, d=sample) -> Path:
    wb = Workbook()
    dash = wb.active
    dash.title = "Dashboard"

    # --- Gap analysis ---------------------------------------------------------
    gaps = _sheet(
        wb, "Gap_Analysis",
        ["Gap ID", "Area", "Workstream", "Bank A (current)", "Bank B (current)", "Target state",
         "Harmonisation", "IT requirement", "Owner", "Priority", "Status"],
        d.GAPS, [8, 13, 18, 30, 30, 22, 17, 12, 20, 10, 13], "Gaps")
    _dropdown(gaps, "B", ["System", "Process", "Infrastructure"])
    _dropdown(gaps, "C", d.WORKSTREAMS)
    _dropdown(gaps, "J", ["High", "Medium", "Low"])
    _dropdown(gaps, "K", ["Open", "In analysis", "Agreed", "Implemented"])
    # Gaps without a linked IT requirement are highlighted so nothing is forgotten.
    gaps.conditional_formatting.add(f"H2:H{len(d.GAPS) + 1}", FormulaRule(formula=['AND($B2<>"Process",$H2="")'], fill=AMBER))

    # --- Requirements traceability --------------------------------------------
    req = _sheet(
        wb, "Requirements",
        ["Req ID", "Source", "Regulatory / legal requirement", "Technical action", "IT requirement",
         "System / workstream", "Acceptance criterion", "Status"],
        d.REQUIREMENTS, [8, 22, 40, 40, 12, 18, 40, 13], "Requirements")
    _dropdown(req, "H", ["Not started", "Planned", "In progress", "Done"])

    # --- RAID log -------------------------------------------------------------
    raid_rows = [(*r[:9], None, None, *r[9:]) for r in d.RAID]
    raid = _sheet(
        wb, "RAID_Log",
        ["ID", "Type", "Workstream", "Description", "Owner", "Raised", "Due", "Probability (1-5)",
         "Impact (1-5)", "Score", "RAG", "Mitigation / next step", "Status"],
        raid_rows, [8, 12, 18, 42, 20, 12, 12, 11, 10, 8, 10, 40, 11], "RAID")
    for i in range(2, len(d.RAID) + 2):
        raid[f"J{i}"] = f"=H{i}*I{i}"
        raid[f"K{i}"] = (f'=IF(OR(M{i}="Closed",M{i}="Mitigated"),M{i},'
                         f'IF(J{i}>={RISK_RED},"Red",IF(J{i}>={RISK_AMBER},"Amber","Green")))')
    _dropdown(raid, "B", ["Risk", "Assumption", "Issue", "Dependency"])
    _dropdown(raid, "M", ["Open", "Mitigated", "Closed"])
    for col in ("H", "I"):
        dv = DataValidation(type="whole", operator="between", formula1="1", formula2="5")
        dv.add(f"{col}2:{col}200")
        raid.add_data_validation(dv)
    _rag_colours(raid, f"K2:K{len(d.RAID) + 1}")

    # --- Decision log ---------------------------------------------------------
    _sheet(wb, "Decisions", ["Decision ID", "Date", "Body", "Decision", "Rationale", "Linked items"],
           d.DECISIONS, [11, 12, 18, 45, 45, 16], "Decisions")

    # --- Milestones -----------------------------------------------------------
    ms_rows = [(*m[:5], None, m[5], m[6], None) for m in d.MILESTONES]
    ms = _sheet(
        wb, "Milestones",
        ["ID", "Workstream", "Milestone", "Planned", "Forecast", "Slip (days)", "Depends on", "Status", "RAG"],
        ms_rows, [8, 18, 40, 12, 12, 10, 12, 13, 10], "Milestones")
    for i in range(2, len(d.MILESTONES) + 2):
        ms[f"F{i}"] = f"=E{i}-D{i}"
        ms[f"I{i}"] = f'=IF(H{i}="Done","Done",IF(F{i}>{SLIP_RED_DAYS},"Red",IF(F{i}>0,"Amber","Green")))'
    _dropdown(ms, "H", ["Not started", "In progress", "Done"])
    _rag_colours(ms, f"I2:I{len(d.MILESTONES) + 1}")

    # --- Actions / open points from meetings -----------------------------------
    act_rows = [(*a, None) for a in d.ACTIONS]
    act = _sheet(wb, "Actions", ["ID", "Meeting", "Meeting date", "Action", "Owner", "Due", "Status", "Overdue"],
                 act_rows, [8, 24, 13, 45, 20, 12, 10, 10], "Actions")
    for i in range(2, len(d.ACTIONS) + 2):
        act[f"H{i}"] = f'=IF(AND(G{i}<>"Done",F{i}<Dashboard!$B$3),"Yes","No")'
    _dropdown(act, "G", ["Open", "Done"])
    act.conditional_formatting.add(f"H2:H{len(d.ACTIONS) + 1}", CellIsRule(operator="equal", formula=['"Yes"'], fill=RED))

    # --- Dashboard ------------------------------------------------------------
    dash["A1"] = "Integration Management Office – status dashboard (fictional sample data)"
    dash["A1"].font = Font(bold=True, size=14)
    dash["A3"], dash["B3"] = "Report date", report_date
    dash["B3"].number_format = DATE_FMT
    dash["A3"].font = Font(bold=True)

    kpis = [
        ("Open gaps (not agreed or implemented)", '=COUNTIFS(Gap_Analysis!K:K,"<>Agreed",Gap_Analysis!K:K,"<>Implemented",Gap_Analysis!A:A,"G-*")'),
        ("High-priority open gaps", '=COUNTIFS(Gap_Analysis!J:J,"High",Gap_Analysis!K:K,"<>Agreed",Gap_Analysis!K:K,"<>Implemented")'),
        ("Gaps without IT requirement (system/infrastructure)", '=COUNTIFS(Gap_Analysis!B:B,"<>Process",Gap_Analysis!H:H,"",Gap_Analysis!A:A,"G-*")'),
        ("Red risks and issues", '=COUNTIF(RAID_Log!K:K,"Red")'),
        ("Amber risks and issues", '=COUNTIF(RAID_Log!K:K,"Amber")'),
        ("Milestones red", '=COUNTIF(Milestones!I:I,"Red")'),
        ("Milestones amber", '=COUNTIF(Milestones!I:I,"Amber")'),
        ("Overdue actions", '=COUNTIF(Actions!H:H,"Yes")'),
        ("Requirements not started", '=COUNTIF(Requirements!H:H,"Not started")'),
    ]
    dash["A5"], dash["B5"] = "Indicator", "Value"
    for c in (dash["A5"], dash["B5"]):
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEADER_FILL
    for i, (label, formula) in enumerate(kpis, start=6):
        dash[f"A{i}"], dash[f"B{i}"] = label, formula

    # Gaps per workstream, for the chart.
    start = 6 + len(kpis) + 2
    dash[f"A{start}"], dash[f"B{start}"], dash[f"C{start}"] = "Workstream", "Gaps (all)", "Gaps open"
    for c in (dash[f"A{start}"], dash[f"B{start}"], dash[f"C{start}"]):
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = HEADER_FILL
    for j, ws_name in enumerate(d.WORKSTREAMS, start=start + 1):
        dash[f"A{j}"] = ws_name
        dash[f"B{j}"] = f'=COUNTIF(Gap_Analysis!C:C,A{j})'
        dash[f"C{j}"] = f'=COUNTIFS(Gap_Analysis!C:C,A{j},Gap_Analysis!K:K,"<>Agreed",Gap_Analysis!K:K,"<>Implemented")'
    end = start + len(d.WORKSTREAMS)

    chart = BarChart()
    chart.type = "bar"
    chart.title = "Gaps per workstream"
    chart.y_axis.title = "Number of gaps"
    chart.add_data(Reference(dash, min_col=2, max_col=3, min_row=start, max_row=end), titles_from_data=True)
    chart.set_categories(Reference(dash, min_col=1, min_row=start + 1, max_row=end))
    chart.height, chart.width = 8, 16
    dash.add_chart(chart, "E5")

    dash.column_dimensions["A"].width = 48
    dash.column_dimensions["B"].width = 12
    dash.column_dimensions["C"].width = 12
    dash[f"A{end + 2}"] = "All data in this workbook is invented for demonstration."
    dash[f"A{end + 2}"].font = Font(italic=True, color="666666")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path
