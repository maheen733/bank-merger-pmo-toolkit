"""Fictional sample data for a merger of two banks ("Bank A" absorbs "Bank B").

All entries are invented for demonstration. They are typical of the topics an
integration management office tracks, but they do not describe any real bank.
"""

from datetime import date

REPORT_DATE = date(2027, 2, 1)

WORKSTREAMS = ["Legal merger", "Core banking", "Payments", "Cards", "Digital channels", "Regulatory reporting", "Data migration"]

# Gap analysis: where the two banks differ and what must be harmonised.
GAPS = [
    # id, area, workstream, bank_a, bank_b, target, harmonisation, it_req, owner, priority, status
    ("G-01", "System", "Core banking", "Core system X, release 2024", "Core system Y, in-house", "Core system X", "Migrate B to A", "IT-01", "Core Banking Lead", "High", "In analysis"),
    ("G-02", "System", "Payments", "SEPA hub with instant payments", "SEPA hub without instant payments", "Bank A SEPA hub", "Migrate B to A", "IT-02", "Payments Lead", "High", "Agreed"),
    ("G-03", "Process", "Payments", "Payment exceptions handled centrally", "Payment exceptions handled in branches", "Central exception team", "Adopt A process", "", "Operations", "Medium", "Agreed"),
    ("G-04", "System", "Cards", "Card switch vendor 1", "Card switch vendor 2", "Card switch vendor 1", "Migrate B to A", "IT-03", "Cards Lead", "High", "In analysis"),
    ("G-05", "Process", "Cards", "Fraud cases reviewed within 24 h", "Fraud cases reviewed within 48 h", "Review within 24 h", "Adopt A process", "IT-04", "Fraud Prevention", "High", "Open"),
    ("G-06", "System", "Digital channels", "Online banking with app-based authentication", "Online banking with SMS-TAN", "App-based authentication", "Migrate B to A", "IT-05", "Digital Lead", "High", "In analysis"),
    ("G-07", "Infrastructure", "Digital channels", "Cloud-hosted web front end", "On-premise web front end", "Cloud-hosted", "Migrate B to A", "IT-05", "IT Infrastructure", "Medium", "Open"),
    ("G-08", "Process", "Legal merger", "Customer letters via print provider", "Customer letters printed in-house", "Print provider", "Adopt A process", "IT-06", "Communications", "Medium", "Open"),
    ("G-09", "System", "Regulatory reporting", "Reporting tool R1", "Reporting tool R2", "Reporting tool R1", "Migrate B to A", "IT-07", "Regulatory Reporting", "High", "Open"),
    ("G-10", "Process", "Data migration", "Customer master data in format F1", "Customer master data in format F2", "Format F1", "New mapping", "IT-08", "Data Migration Lead", "High", "In analysis"),
    ("G-11", "Infrastructure", "Core banking", "Data centre site 1", "Data centre site 2", "Data centre site 1", "Decommission B", "", "IT Infrastructure", "Low", "Open"),
    ("G-12", "Process", "Regulatory reporting", "Monthly reporting calendar", "Quarterly reporting calendar for some reports", "Monthly calendar", "Adopt A process", "IT-07", "Regulatory Reporting", "Medium", "Agreed"),
]

# Regulatory / legal requirement -> technical action -> IT requirement.
REQUIREMENTS = [
    # req_id, source, requirement, technical action, it_req, system, acceptance criterion, status
    ("R-01", "Merger law / contracts", "Customer contracts of Bank B transfer to Bank A on the legal merger date",
     "Migrate all Bank B accounts and contracts into the target core system", "IT-01", "Core banking",
     "100% of Bank B contracts reconciled after migration (count and balances)", "In progress"),
    ("R-02", "Payments regulation", "Payments must continue without interruption for migrated customers",
     "Route Bank B payment traffic through the Bank A SEPA hub", "IT-02", "Payments",
     "No failed SEPA files during cut-over weekend; test run passed", "Planned"),
    ("R-03", "Card scheme rules", "Migrated cards must keep working until reissued",
     "Map Bank B card ranges to the Bank A card switch", "IT-03", "Cards",
     "Test transactions approved for every migrated card range", "Planned"),
    ("R-04", "Internal fraud policy", "Fraud monitoring must cover migrated customers from day 1",
     "Load Bank B card and account data into the fraud monitoring rules", "IT-04", "Cards",
     "Fraud alerts generated for test transactions of migrated customers", "Not started"),
    ("R-05", "PSD2 (strong customer authentication)", "Online banking logins and payments of migrated users need strong customer authentication",
     "Enrol Bank B users in app-based authentication before switch-off of SMS-TAN", "IT-05", "Digital channels",
     "All active Bank B online users enrolled or offered a fallback", "In progress"),
    ("R-06", "Merger law / customer information", "Customers must be informed in time about the merger and changes to their accounts",
     "Generate personalised customer letters from migrated master data", "IT-06", "Legal merger",
     "Letters produced for all Bank B customers; sample check passed", "Not started"),
    ("R-07", "Supervisory reporting", "Reporting must switch from two legal entities to one on the merger date",
     "Configure merged entity in reporting tool R1 and migrate Bank B history", "IT-07", "Regulatory reporting",
     "Parallel run of one reporting period matches within tolerance", "Not started"),
    ("R-08", "GDPR", "Only necessary personal data is migrated and data is processed lawfully",
     "Define data mapping and exclude obsolete fields; document in migration specification", "IT-08", "Data migration",
     "Mapping approved by data protection officer", "In progress"),
]

# RAID log: Risks, Assumptions, Issues, Dependencies.
RAID = [
    # id, type, workstream, description, owner, raised, due, probability(1-5), impact(1-5), mitigation, status
    ("RA-01", "Risk", "Data migration", "Bank B master data quality lower than expected", "Data Migration Lead", date(2026, 11, 10), date(2027, 3, 31), 4, 5, "Run data quality checks in every test migration; clean data at source", "Open"),
    ("RA-02", "Risk", "Digital channels", "Many Bank B users do not enrol in app-based authentication before switch-off", "Digital Lead", date(2026, 11, 20), date(2027, 4, 30), 3, 4, "Reminder campaign; branch support; fallback hardware token", "Open"),
    ("RA-03", "Dependency", "Cards", "Card switch vendor must deliver range mapping before test phase 2", "Cards Lead", date(2026, 12, 1), date(2027, 2, 15), 3, 4, "Weekly vendor call; escalation path agreed", "Open"),
    ("RA-04", "Issue", "Regulatory reporting", "Reporting tool R1 licence does not yet cover the merged entity", "Regulatory Reporting", date(2027, 1, 12), date(2027, 2, 10), 5, 3, "Procurement request raised", "Open"),
    ("RA-05", "Assumption", "Legal merger", "Legal merger date remains as planned", "Legal", date(2026, 10, 1), date(2027, 6, 30), 2, 5, "Track approvals in steering committee", "Open"),
    ("RA-06", "Risk", "Payments", "Cut-over weekend overlaps with month-end payment peak", "Payments Lead", date(2026, 12, 5), date(2027, 3, 1), 2, 4, "Move cut-over by one week if peak forecast is high", "Mitigated"),
    ("RA-07", "Issue", "Core banking", "Test environment unavailable for 5 days", "IT Infrastructure", date(2027, 1, 20), date(2027, 1, 31), 5, 2, "Shared environment booked; plan adjusted", "Closed"),
    ("RA-08", "Dependency", "Legal merger", "Customer letters depend on final migrated master data (IT-08)", "Communications", date(2026, 12, 15), date(2027, 4, 15), 3, 3, "Use test extract for letter layout approval", "Open"),
]

DECISIONS = [
    # id, date, body, decision, rationale, linked
    ("D-01", date(2026, 11, 5), "Steering committee", "Bank A core system is the target platform", "Newer release, larger customer base, lower migration effort", "G-01"),
    ("D-02", date(2026, 12, 3), "Steering committee", "SMS-TAN is switched off three months after migration", "Gives customers time to enrol; reduces fraud risk", "G-06, RA-02"),
    ("D-03", date(2027, 1, 14), "Project board", "Payment exception handling is centralised", "Faster resolution and fewer manual steps", "G-03"),
]

MILESTONES = [
    # id, workstream, milestone, planned, forecast, depends_on, status
    ("M-01", "Legal merger", "Gap analysis signed off", date(2027, 1, 31), date(2027, 2, 14), "", "In progress"),
    ("M-02", "Data migration", "Test migration 1 completed", date(2027, 2, 28), date(2027, 3, 14), "M-01", "Not started"),
    ("M-03", "Cards", "Card range mapping tested", date(2027, 3, 15), date(2027, 3, 15), "RA-03", "Not started"),
    ("M-04", "Digital channels", "Authentication enrolment campaign launched", date(2027, 2, 15), date(2027, 2, 15), "", "In progress"),
    ("M-05", "Regulatory reporting", "Parallel reporting run passed", date(2027, 5, 31), date(2027, 6, 15), "M-02", "Not started"),
    ("M-06", "Legal merger", "Customer letters sent", date(2027, 4, 30), date(2027, 4, 30), "M-02", "Not started"),
    ("M-07", "Core banking", "Test environment ready", date(2027, 1, 15), date(2027, 1, 25), "", "Done"),
]

ACTIONS = [
    # id, meeting, date, action, owner, due, status
    ("A-01", "Weekly IMO jour fixe", date(2027, 1, 18), "Send updated gap list to Payments workstream", "IMO", date(2027, 1, 22), "Done"),
    ("A-02", "Weekly IMO jour fixe", date(2027, 1, 25), "Clarify licence extension for reporting tool R1", "Regulatory Reporting", date(2027, 1, 29), "Open"),
    ("A-03", "Vendor call cards", date(2027, 1, 26), "Confirm delivery date of card range mapping", "Cards Lead", date(2027, 2, 5), "Open"),
    ("A-04", "Steering committee prep", date(2027, 1, 27), "Prepare decision paper on cut-over date", "IMO", date(2027, 2, 3), "Open"),
    ("A-05", "Weekly IMO jour fixe", date(2027, 1, 25), "Collect data-quality results of test extract", "Data Migration Lead", date(2027, 1, 28), "Open"),
]
