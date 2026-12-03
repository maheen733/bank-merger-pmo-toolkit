"""Command line: build the sample workbook and create a status report from a workbook."""

from __future__ import annotations

import argparse

from .status_report import collect, write_report
from .workbook import build_workbook


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="pmo", description="Integration management office toolkit")
    sub = p.add_subparsers(dest="command", required=True)
    b = sub.add_parser("build", help="create the Excel workbook with fictional sample data")
    b.add_argument("--out", default="examples/integration_tracker.xlsx")
    r = sub.add_parser("report", help="create a Word status report from a workbook")
    r.add_argument("workbook")
    r.add_argument("--out", default="examples/status_report.docx")
    args = p.parse_args(argv)

    if args.command == "build":
        print(f"Wrote {build_workbook(args.out)}")
    else:
        status = collect(args.workbook)
        print(f"Overall status: {status.overall}; {status.open_gaps} open gaps; "
              f"{len(status.overdue_actions)} overdue actions")
        print(f"Wrote {write_report(status, args.out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
