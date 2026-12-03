"""Rating rules used by both the Excel formulas and the Python status report.

Keeping the thresholds in one place means the workbook and the report always
agree. Tests check the boundaries.
"""

from __future__ import annotations

from datetime import date

RISK_RED = 15     # probability x impact (each 1-5) at or above this is red
RISK_AMBER = 8
SLIP_RED_DAYS = 14  # milestone forecast later than plan by more than this is red

CLOSED_RAID = {"Closed", "Mitigated"}


def risk_score(probability: int, impact: int) -> int:
    for v in (probability, impact):
        if not 1 <= v <= 5:
            raise ValueError("probability and impact must be between 1 and 5")
    return probability * impact


def risk_rag(probability: int, impact: int, status: str) -> str:
    if status in CLOSED_RAID:
        return status
    score = risk_score(probability, impact)
    if score >= RISK_RED:
        return "Red"
    if score >= RISK_AMBER:
        return "Amber"
    return "Green"


def slip_days(planned: date, forecast: date) -> int:
    return (forecast - planned).days


def milestone_rag(planned: date, forecast: date, status: str) -> str:
    if status == "Done":
        return "Done"
    slip = slip_days(planned, forecast)
    if slip > SLIP_RED_DAYS:
        return "Red"
    if slip > 0:
        return "Amber"
    return "Green"


def is_overdue(due: date, status: str, report_date: date) -> bool:
    return status != "Done" and due < report_date
