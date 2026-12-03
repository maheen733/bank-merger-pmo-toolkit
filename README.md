# Integration Management Office toolkit

An Excel-based tracker and a small Python tool for running the project office of a **bank merger**: gap analysis between the two banks, traceability from regulatory requirements to IT requirements, a RAID log (risks, assumptions, issues, dependencies), a decision log, milestone tracking, meeting actions, and an automatically generated weekly status report in Word.

All data in this repository is **fictional** ("Bank A" absorbs "Bank B"). It shows the structure and the typical topics of an integration programme; it does not describe any real bank.

![Generated weekly status report](docs/status_report.png)

## What is inside

| File | Purpose |
| --- | --- |
| [`examples/integration_tracker.xlsx`](examples/integration_tracker.xlsx) | Ready-to-use Excel workbook with sample data |
| [`examples/status_report.docx`](examples/status_report.docx) | Status report generated from that workbook |
| `pmo/` | Python code that builds the workbook and writes the report |
| `tests/` | 16 automated tests |

### Workbook sheets

| Sheet | What it tracks |
| --- | --- |
| **Dashboard** | Key figures (open gaps, red/amber risks, slipping milestones, overdue actions) and a chart of gaps per workstream, all calculated with formulas |
| **Gap_Analysis** | For each system, process or infrastructure topic: Bank A today, Bank B today, target state, harmonisation decision, linked IT requirement, owner, priority, status. System gaps without an IT requirement are highlighted |
| **Requirements** | Regulatory or legal requirement → technical action → IT requirement → acceptance criterion (e.g. PSD2 strong customer authentication for migrated online-banking users, GDPR data minimisation in the migration mapping) |
| **RAID_Log** | Risks, assumptions, issues and dependencies with probability × impact score and an automatic red/amber/green rating |
| **Decisions** | What was decided, when, by which body (steering committee, project board) and why |
| **Milestones** | Planned vs. forecast date, slip in days, dependencies, automatic rating |
| **Actions** | Tasks and open points from meetings (jour fixe, vendor calls, steering committee preparation) with an overdue flag |

Drop-down lists keep entries consistent (status, priority, workstream, RAID type) and probability/impact only accept values from 1 to 5.

### Rating rules

| Item | Red | Amber | Green |
| --- | --- | --- | --- |
| Risk / issue | score ≥ 15 | score 8–14 | score < 8 |
| Milestone | forecast > 14 days late | 1–14 days late | on time or early |

Closed or mitigated RAID items and finished milestones are not rated. The overall status in the report is red if any milestone or open risk is red, amber if any is amber or an action is overdue, otherwise green. The thresholds live in one place (`pmo/metrics.py`) and are used for both the Excel formulas and the report.

## Use it

You only need Excel for the tracker itself: open `examples/integration_tracker.xlsx`, replace the sample rows, and the dashboard updates.

To regenerate the workbook or create a status report from your edited workbook (Python 3.10+):

```bash
pip install -e ".[dev]"
python -m pmo build --out examples/integration_tracker.xlsx
python -m pmo report examples/integration_tracker.xlsx --out examples/status_report.docx
pytest -q
```

The report reads the input columns of the workbook and applies the same rules as the Excel formulas, so it is correct even for a workbook that was edited but never opened in Excel.

## Tests

16 tests check every rating boundary (risk score 15 vs 12 and 8 vs 6, 14 vs 15 days of slip, due today vs yesterday), the workbook structure and formulas, that the report matches the expected sample status, and that the report changes correctly when the workbook is edited (closing all risks and actions turns the overall status green). GitHub Actions runs them on Python 3.10 and 3.12.

## License

MIT
