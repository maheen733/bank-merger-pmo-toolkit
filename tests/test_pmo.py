import zipfile
from datetime import date

import pytest
from docx import Document
from openpyxl import load_workbook

from pmo import data
from pmo.cli import main
from pmo.metrics import is_overdue, milestone_rag, risk_rag, risk_score, slip_days
from pmo.status_report import collect, write_report
from pmo.workbook import build_workbook


# --- rating rules: boundaries ---------------------------------------------------

@pytest.mark.parametrize("p,i,expected", [
    (5, 3, "Red"),     # score 15: lowest red
    (4, 3, "Amber"),   # score 12
    (2, 4, "Amber"),   # score 8: lowest amber
    (1, 7, None),      # impact out of range
    (2, 3, "Green"),   # score 6
])
def test_risk_rag_boundaries(p, i, expected):
    if expected is None:
        with pytest.raises(ValueError):
            risk_rag(p, i, "Open")
    else:
        assert risk_rag(p, i, "Open") == expected


def test_risk_score():
    assert risk_score(5, 3) == 15
    with pytest.raises(ValueError):
        risk_score(0, 3)


def test_closed_items_are_not_rated():
    assert risk_rag(5, 5, "Closed") == "Closed"
    assert risk_rag(5, 5, "Mitigated") == "Mitigated"


def test_milestone_rag_boundaries():
    planned = date(2027, 3, 1)
    assert milestone_rag(planned, planned, "Not started") == "Green"
    assert milestone_rag(planned, date(2027, 3, 2), "Not started") == "Amber"
    assert milestone_rag(planned, date(2027, 3, 15), "Not started") == "Amber"   # 14 days
    assert milestone_rag(planned, date(2027, 3, 16), "Not started") == "Red"     # 15 days
    assert milestone_rag(planned, date(2027, 2, 20), "In progress") == "Green"   # ahead of plan
    assert milestone_rag(planned, date(2027, 9, 1), "Done") == "Done"
    assert slip_days(planned, date(2027, 2, 27)) == -2


def test_overdue():
    today = date(2027, 2, 1)
    assert is_overdue(date(2027, 1, 31), "Open", today)
    assert not is_overdue(date(2027, 2, 1), "Open", today)   # due today is not overdue yet
    assert not is_overdue(date(2027, 1, 1), "Done", today)


# --- workbook ---------------------------------------------------------------------

@pytest.fixture
def workbook(tmp_path):
    return build_workbook(tmp_path / "tracker.xlsx")


def test_workbook_sheets_and_rows(workbook):
    wb = load_workbook(workbook)
    assert wb.sheetnames == ["Dashboard", "Gap_Analysis", "Requirements", "RAID_Log", "Decisions", "Milestones", "Actions"]
    assert wb["Gap_Analysis"].max_row == len(data.GAPS) + 1
    assert wb["RAID_Log"].max_row == len(data.RAID) + 1


def test_workbook_uses_formulas_with_shared_thresholds(workbook):
    wb = load_workbook(workbook)
    assert wb["RAID_Log"]["J2"].value == "=H2*I2"
    assert ">=15" in wb["RAID_Log"]["K2"].value and ">=8" in wb["RAID_Log"]["K2"].value
    assert ">14" in wb["Milestones"]["I2"].value
    assert "Dashboard!$B$3" in wb["Actions"]["H2"].value


def test_workbook_has_dropdowns_and_chart(workbook):
    wb = load_workbook(workbook)
    assert len(wb["RAID_Log"].data_validations.dataValidation) >= 3
    with zipfile.ZipFile(workbook) as z:
        assert any(n.startswith("xl/charts/chart") for n in z.namelist())


# --- status report ----------------------------------------------------------------

def test_collect_matches_expected_sample_status(workbook):
    s = collect(workbook)
    assert s.report_date == data.REPORT_DATE
    assert s.open_gaps == 9
    assert s.high_open_gaps == 6
    assert s.gaps_without_it_req == ["G-11"]
    assert [r["ID"] for r in s.risks if r["rag"] == "Red"] == ["RA-01", "RA-04"]
    assert sum(r["rag"] == "Amber" for r in s.risks) == 4
    assert {m["ID"]: m["rag"] for m in s.milestones}["M-05"] == "Red"
    assert [a["ID"] for a in s.overdue_actions] == ["A-02", "A-05"]
    assert s.overall == "Red"


def test_report_reflects_edits_in_workbook(workbook):
    wb = load_workbook(workbook)
    ws = wb["RAID_Log"]
    for row in range(2, ws.max_row + 1):
        ws[f"M{row}"] = "Closed"
    ms = wb["Milestones"]
    for row in range(2, ms.max_row + 1):
        ms[f"E{row}"] = ms[f"D{row}"].value
    act = wb["Actions"]
    for row in range(2, act.max_row + 1):
        act[f"G{row}"] = "Done"
    wb.save(workbook)
    assert collect(workbook).overall == "Green"


def test_write_report(workbook, tmp_path):
    out = write_report(collect(workbook), tmp_path / "report.docx")
    text = "\n".join(p.text for p in Document(out).paragraphs)
    assert "weekly status report" in text
    assert "Overall status: Red" in text
    assert "D-01" in text


def test_cli(tmp_path, capsys):
    xlsx = tmp_path / "t.xlsx"
    assert main(["build", "--out", str(xlsx)]) == 0
    assert main(["report", str(xlsx), "--out", str(tmp_path / "r.docx")]) == 0
    assert "Overall status: Red" in capsys.readouterr().out
