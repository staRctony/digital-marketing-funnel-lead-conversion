
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

def load_csv(filename):
    path = DATA_DIR / filename
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def unique_ids(rows, field):
    values = [r[field] for r in rows]
    return len(values) == len(set(values))

def report(condition, message):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {message}")
    return condition

print("\nDATA VALIDATION STARTED\n")

campaigns = load_csv("campaigns.csv")
sessions = load_csv("web_sessions.csv")
leads = load_csv("leads.csv")
history = load_csv("lead_stage_history.csv")
opportunities = load_csv("opportunities.csv")
touchpoints = load_csv("marketing_touchpoints.csv")

checks = []

# 1. Record counts
for name, rows in [
    ("Campaigns", campaigns),
    ("Sessions", sessions),
    ("Leads", leads),
    ("Stage history", history),
    ("Opportunities", opportunities),
    ("Touchpoints", touchpoints)
]:
    checks.append(report(len(rows) > 0, f"{name} contains records"))
    print(f"    Records: {len(rows)}")

# 2. Unique IDs
for name, rows, field in [
    ("Campaign IDs", campaigns, "campaign_id"),
    ("Session IDs", sessions, "session_id"),
    ("Lead IDs", leads, "lead_id"),
    ("History IDs", history, "history_id"),
    ("Opportunity IDs", opportunities, "opportunity_id"),
    ("Touchpoint IDs", touchpoints, "touchpoint_id")
]:
    checks.append(report(
        unique_ids(rows, field),
        f"{name} are unique"
    ))

# 3. Foreign key-like relationships
campaign_ids = {r["campaign_id"] for r in campaigns}
session_ids = {r["session_id"] for r in sessions}
lead_ids = {r["lead_id"] for r in leads}

visitor_ids = {r["visitor_id"] for r in sessions}

checks.append(report(
    all(r["campaign_id"] in campaign_ids for r in sessions),
    "Every session references a valid campaign"
))

checks.append(report(
    all(r["campaign_id"] in campaign_ids for r in leads),
    "Every lead references a valid campaign"
))

checks.append(report(
    all(r["visitor_id"] in visitor_ids for r in leads),
    "Every lead references a known visitor"
))

checks.append(report(
    all(r["lead_id"] in lead_ids for r in history),
    "Every stage event references a valid lead"
))

checks.append(report(
    all(r["lead_id"] in lead_ids for r in opportunities),
    "Every opportunity references a valid lead"
))

checks.append(report(
    all(r["campaign_id"] in campaign_ids for r in touchpoints),
    "Every touchpoint references a valid campaign"
))

checks.append(report(
    all(
        not r["lead_id"] or r["lead_id"] in lead_ids
        for r in touchpoints
    ),
    "Touchpoint lead references are valid"
))

# 4. Lead-stage chronology
stages_by_lead = defaultdict(list)

for row in history:
    stages_by_lead[row["lead_id"]].append(row)

stage_order = {"Lead": 1, "MQL": 2, "SQL": 3}

for lead_id, events in stages_by_lead.items():
    events.sort(key=lambda x: x["stage_date"])

    dates = [e["stage_date"] for e in events]
    stages = [e["stage"] for e in events]

    if len(dates) != len(set(dates)):
        checks.append(report(
            False, f"{lead_id} has duplicate stage dates"
        ))
        continue

    if any(s not in stage_order for s in stages):
        checks.append(report(
            False, f"{lead_id} has an unknown stage"
        ))
        continue

    if stages[0] != "Lead" or any(
        stage_order[stages[i]] >= stage_order[stages[i + 1]]
        for i in range(len(stages) - 1)
    ):
        checks.append(report(
            False, f"{lead_id} has invalid stage progression"
        ))

# 5. Opportunity chronology and SQL qualification
sql_dates = {}

for lead_id, events in stages_by_lead.items():
    for event in events:
        if event["stage"] == "SQL":
            sql_dates[lead_id] = event["stage_date"]

for opportunity in opportunities:
    lead_id = opportunity["lead_id"]

    if lead_id not in sql_dates:
        checks.append(report(
            False, f"{opportunity['opportunity_id']} has no SQL history"
        ))
    elif opportunity["created_date"] < sql_dates[lead_id]:
        checks.append(report(
            False, f"{opportunity['opportunity_id']} predates SQL"
        ))

# 6. Lead visitor uniqueness in this simplified model
lead_visitors = [r["visitor_id"] for r in leads]

checks.append(report(
    len(lead_visitors) == len(set(lead_visitors)),
    "Each visitor has at most one lead"
))

# Final result
print("\n------------------------------")
passed = sum(checks)
failed = len(checks) - passed

print(f"Checks passed: {passed}")
print(f"Checks failed: {failed}")

if failed:
    raise SystemExit("DATA VALIDATION FAILED")

print("\nALL DATA VALIDATION CHECKS PASSED")
