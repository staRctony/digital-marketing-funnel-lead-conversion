
import csv
import random
import argparse
from pathlib import Path
from datetime import datetime, timedelta

parser = argparse.ArgumentParser()
parser.add_argument("--visitors", type=int, default=10000)
parser.add_argument("--seed", type=int, default=42)
args = parser.parse_args()

random.seed(args.seed)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def write_csv(filename, rows):
    if not rows:
        return
    with open(DATA_DIR / filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def random_date(start, end):
    days = (end - start).days
    return start + timedelta(days=random.randint(0, days))

start_date = datetime(2026, 1, 1)
end_date = datetime(2026, 6, 30)

# 1. Campaigns
channels = {
    "Google Ads": ("google", "cpc"),
    "LinkedIn": ("linkedin", "paid_social"),
    "Email": ("newsletter", "email"),
    "Webinar": ("webinar", "referral"),
    "Organic Search": ("google", "organic")
}

campaigns = []
for i, channel in enumerate(channels, 1):
    source, medium = channels[channel]
    campaigns.append({
        "campaign_id": f"C{i:03}",
        "campaign_name": f"{channel} Campaign",
        "channel": channel,
        "source": source,
        "medium": medium,
        "start_date": "2026-01-01",
        "end_date": "2026-06-30",
        "budget": random.randint(3000, 15000)
    })

write_csv("campaigns.csv", campaigns)

# 2. Website sessions
visitors = [f"V{i:05}" for i in range(1, args.visitors + 1)]
sessions = []
visitor_first_session = {}

for i, visitor in enumerate(visitors, 1):
    campaign = random.choice(campaigns)
    date = random_date(start_date, end_date)
    visitor_first_session[visitor] = date

    sessions.append({
        "session_id": f"S{i:06}",
        "visitor_id": visitor,
        "campaign_id": campaign["campaign_id"],
        "session_datetime": date.strftime("%Y-%m-%d %H:%M:%S"),
        "source": campaign["source"],
        "medium": campaign["medium"],
        "landing_page": random.choice([
            "/home", "/pricing", "/product", "/demo"
        ]),
        "device": random.choice(["Desktop", "Mobile", "Tablet"]),
        "country": random.choice(["USA", "UK", "India", "Canada"])
    })

# Returning sessions
for i in range(args.visitors // 5):
    visitor = random.choice(visitors)
    campaign = random.choice(campaigns)
    date = random_date(visitor_first_session[visitor], end_date)

    sessions.append({
        "session_id": f"S{len(sessions)+1:06}",
        "visitor_id": visitor,
        "campaign_id": campaign["campaign_id"],
        "session_datetime": date.strftime("%Y-%m-%d %H:%M:%S"),
        "source": campaign["source"],
        "medium": campaign["medium"],
        "landing_page": random.choice([
            "/home", "/pricing", "/product", "/demo"
        ]),
        "device": random.choice(["Desktop", "Mobile", "Tablet"]),
        "country": random.choice(["USA", "UK", "India", "Canada"])
    })

write_csv("web_sessions.csv", sessions)

# 3. Leads
leads = []
visitor_to_lead = {}

lead_counter = 1
for session in sessions:
    if session["visitor_id"] in visitor_to_lead:
        continue

    if random.random() > 0.15:
        continue

    lead_id = f"L{lead_counter:05}"
    lead_counter += 1

    visitor_to_lead[session["visitor_id"]] = lead_id

    leads.append({
        "lead_id": lead_id,
        "visitor_id": session["visitor_id"],
        "campaign_id": session["campaign_id"],
        "lead_created_date": session["session_datetime"][:10],
        "source": session["source"],
        "medium": session["medium"],
        "job_title": random.choice([
            "Marketing Manager", "IT Director",
            "Business Analyst", "CEO", "Sales Manager"
        ]),
        "company_size": random.choice([
            "1-50", "51-200", "201-500", "500+"
        ]),
        "industry": random.choice([
            "Technology", "Finance", "Healthcare",
            "Retail", "Manufacturing"
        ]),
        "region": session["country"]
    })

write_csv("leads.csv", leads)

# 4. Lead stage history
stage_history = []
history_counter = 1
lead_stages = {}

for lead in leads:
    lead_date = datetime.strptime(
        lead["lead_created_date"], "%Y-%m-%d"
    )

    lead_id = lead["lead_id"]
    stages = [{"stage": "Lead", "date": lead_date}]
    current_date = lead_date

    if random.random() < 0.55:
        current_date += timedelta(days=random.randint(1, 15))
        stages.append({"stage": "MQL", "date": current_date})

        if random.random() < 0.60:
            current_date += timedelta(days=random.randint(1, 20))
            stages.append({"stage": "SQL", "date": current_date})

    lead_stages[lead_id] = stages

    for stage in stages:
        stage_history.append({
            "history_id": f"H{history_counter:06}",
            "lead_id": lead_id,
            "stage": stage["stage"],
            "stage_date": stage["date"].strftime("%Y-%m-%d")
        })
        history_counter += 1

write_csv("lead_stage_history.csv", stage_history)

# 5. Opportunities
opportunities = []
sql_leads = [
    lead for lead in leads
    if any(s["stage"] == "SQL" for s in lead_stages[lead["lead_id"]])
]

for i, lead in enumerate(sql_leads, 1):
    if random.random() < 0.48:
        sql_date = next(
            s["date"] for s in lead_stages[lead["lead_id"]]
            if s["stage"] == "SQL"
        )

        opportunities.append({
            "opportunity_id": f"O{i:05}",
            "lead_id": lead["lead_id"],
            "account_id": f"A{i:05}",
            "created_date": (
                sql_date + timedelta(days=random.randint(1, 10))
            ).strftime("%Y-%m-%d"),
            "expected_close_date": (
                sql_date + timedelta(days=random.randint(30, 90))
            ).strftime("%Y-%m-%d"),
            "deal_amount": random.choice([10000, 15000, 25000, 40000, 50000]),
            "stage": random.choice([
                "Qualification", "Proposal", "Negotiation", "Closed Won"
            ]),
            "status": random.choice(["Open", "Open", "Closed Won"])
        })

write_csv("opportunities.csv", opportunities)

# 6. Marketing touchpoints
touchpoints = []
touch_counter = 1

for session in sessions:
    visitor = session["visitor_id"]
    lead_id = visitor_to_lead.get(visitor, "")

    touchpoints.append({
        "touchpoint_id": f"T{touch_counter:06}",
        "visitor_id": visitor,
        "lead_id": lead_id,
        "campaign_id": session["campaign_id"],
        "channel": next(
            c["channel"] for c in campaigns
            if c["campaign_id"] == session["campaign_id"]
        ),
        "interaction_date": session["session_datetime"]
    })
    touch_counter += 1

write_csv("marketing_touchpoints.csv", touchpoints)

print("DATA GENERATION COMPLETED")
for filename in [
    "campaigns.csv",
    "web_sessions.csv",
    "leads.csv",
    "lead_stage_history.csv",
    "opportunities.csv",
    "marketing_touchpoints.csv"
]:
    with open(DATA_DIR / filename, encoding="utf-8") as f:
        print(f"{filename}: {sum(1 for _ in f) - 1} records")

print(f"\nFiles saved to: {DATA_DIR}")
