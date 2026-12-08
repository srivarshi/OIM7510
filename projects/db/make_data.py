"""
Generate synthetic data for BabsonAI Labs database project.
Writes CSV files to projects/db/data/.

Run with:  uv run python projects/db/make_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

TODAY = date(2024, 11, 1)   # reference "today" for data generation
COMPANY_START = date(2022, 1, 15)


def rand_date(start: date, end: date) -> date:
    """Return a random date in [start, end]."""
    if end < start:
        return start
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


# ---------------------------------------------------------------------------
# 1. PEOPLE  (25 rows, ordered so every manager precedes their reports)
# ---------------------------------------------------------------------------

people = [
    # id, first_name, last_name, email, title, start_date, manager_id
    # Founders — no manager
    (1,  "Alex",    "Chen",      "alex.chen@babsonailabs.com",      "CEO & Co-Founder",        COMPANY_START,        None),
    (2,  "Sam",     "Rivera",    "sam.rivera@babsonailabs.com",      "CTO & Co-Founder",        COMPANY_START,        None),
    # Leads — report to founders (inserted after founders)
    (3,  "Jordan",  "Patel",     "jordan.patel@babsonailabs.com",   "Director of Engineering", date(2022, 3, 7),     1),
    (4,  "Taylor",  "Kim",       "taylor.kim@babsonailabs.com",     "Head of AI Research",     date(2022, 4, 1),     2),
    (5,  "Morgan",  "Okonkwo",   "morgan.okonkwo@babsonailabs.com", "Director of Product",     date(2022, 5, 2),     1),
    (6,  "Casey",   "Reyes",     "casey.reyes@babsonailabs.com",    "Engineering Manager",     date(2022, 6, 1),     2),
    (7,  "Riley",   "Nakamura",  "riley.nakamura@babsonailabs.com", "Engineering Manager",     date(2022, 7, 11),    2),
    # Individual contributors — report to leads
    (8,  "Drew",    "Singh",     "drew.singh@babsonailabs.com",     "ML Engineer",             date(2022, 9, 1),     4),
    (9,  "Avery",   "Kowalski",  "avery.kowalski@babsonailabs.com", "ML Engineer",             date(2022, 10, 3),    4),
    (10, "Quinn",   "Osei",      "quinn.osei@babsonailabs.com",     "Software Engineer",       date(2022, 11, 7),    6),
    (11, "Blake",   "Fernandez", "blake.fernandez@babsonailabs.com","Software Engineer",       date(2023, 1, 9),     7),
    (12, "Jamie",   "Leung",     "jamie.leung@babsonailabs.com",    "Data Engineer",           date(2023, 1, 16),    6),
    (13, "Reese",   "Mbeki",     "reese.mbeki@babsonailabs.com",    "Senior Software Engineer",date(2023, 2, 6),     3),
    (14, "Skylar",  "Johansson", "skylar.johansson@babsonailabs.com","Data Scientist",         date(2023, 3, 20),    4),
    (15, "Peyton",  "Desai",     "peyton.desai@babsonailabs.com",   "ML Engineer",             date(2023, 5, 1),     7),
    (16, "Dakota",  "Nguyen",    "dakota.nguyen@babsonailabs.com",  "DevOps Engineer",         date(2023, 6, 12),    7),
    (17, "Hayden",  "Okafor",    "hayden.okafor@babsonailabs.com",  "Software Engineer",       date(2023, 7, 3),     7),
    (18, "Emery",   "Martinez",  "emery.martinez@babsonailabs.com", "Data Engineer",           date(2023, 8, 14),    6),
    (19, "Rowan",   "Tanaka",    "rowan.tanaka@babsonailabs.com",   "Senior Software Engineer",date(2023, 9, 4),     3),
    (20, "Sage",    "Brennan",   "sage.brennan@babsonailabs.com",   "Business Analyst",        date(2023, 10, 2),    5),
    (21, "Finley",  "Molina",    "finley.molina@babsonailabs.com",  "UX Designer",             date(2023, 11, 6),    5),
    (22, "Harper",  "Park",      "harper.park@babsonailabs.com",    "Product Manager",         date(2024, 1, 8),     5),
    (23, "Logan",   "Sharma",    "logan.sharma@babsonailabs.com",   "ML Engineer",             date(2024, 2, 5),     4),
    (24, "Kendall", "Walsh",     "kendall.walsh@babsonailabs.com",  "Data Scientist",          date(2024, 4, 1),     4),
    (25, "Addison", "Huang",     "addison.huang@babsonailabs.com",  "Software Engineer",       date(2024, 5, 13),    6),
]

# Verify ordering: every manager_id that is not None must appear before the row that references it
_seen_ids: set[int] = set()
for row in people:
    pid, *_, manager_id = row
    if manager_id is not None:
        assert manager_id in _seen_ids, f"Person {pid} references unseen manager {manager_id}"
    _seen_ids.add(pid)

with open(DATA_DIR / "people.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "first_name", "last_name", "email", "title", "start_date", "manager_id"])
    for pid, fn, ln, email, title, start, mgr in people:
        w.writerow([pid, fn, ln, email, title, start, mgr if mgr is not None else ""])

print(f"people:      {len(people):>4} rows")

# Quick lookup: person start dates
person_start: dict[int, date] = {pid: start for pid, *_, start, _ in people}


# ---------------------------------------------------------------------------
# 2. PROJECTS  (15 rows)
# ---------------------------------------------------------------------------

projects = [
    # id, name, client_name (None=internal), category, budget, start_date, status
    (1,  "SmartChat for Retail",        "Meridian Retail Co.",   "LLM app",       95000,  date(2022, 6, 1),  "done"),
    (2,  "Invoice Extractor",           "Summit Financial",      "LLM app",       75000,  date(2022, 9, 1),  "done"),
    (3,  "Internal HR Chatbot",         None,                    "internal tool", 30000,  date(2023, 1, 1),  "done"),
    (4,  "Customer Churn Pipeline",     "Bluewater Analytics",   "data pipeline", 60000,  date(2023, 3, 1),  "done"),
    (5,  "Contract Reviewer",           "Nexus Legal Group",     "LLM app",      110000,  date(2023, 6, 1),  "active"),
    (6,  "Sales Forecasting Pipeline",  "Apex Commerce",         "data pipeline", 80000,  date(2023, 9, 1),  "active"),
    (7,  "Knowledge Base Builder",      "Crestview University",  "LLM app",       90000,  date(2024, 1, 1),  "active"),
    (8,  "Data Quality Monitor",        None,                    "internal tool", 25000,  date(2024, 2, 1),  "active"),
    (9,  "Medical Records Summarizer",  "PineCrest Health",      "LLM app",      150000,  date(2024, 3, 1),  "active"),
    (10, "Logistics ETL Pipeline",      "Harbor Shipping Ltd.",  "data pipeline", 70000,  date(2024, 4, 1),  "active"),
    (11, "AI Code Review Tool",         None,                    "internal tool", 20000,  date(2024, 5, 1),  "active"),
    (12, "Sentiment Dashboard",         "Vantage Media Group",   "data pipeline", 55000,  date(2024, 6, 1),  "active"),
    (13, "Resume Screener",             "TalentBridge Inc.",     "LLM app",       65000,  date(2024, 7, 1),  "planned"),
    (14, "Real-Time Fraud Detector",    "Keystone Credit Union", "data pipeline", 85000,  date(2024, 8, 1),  "planned"),
    (15, "Internal Analytics Platform", None,                    "internal tool", 40000,  date(2024, 9, 1),  "paused"),
]

with open(DATA_DIR / "projects.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "name", "client_name", "category", "budget", "start_date", "status"])
    for pid, name, client, cat, budget, start, status in projects:
        w.writerow([pid, name, client if client else "", cat, budget, start, status])

print(f"projects:    {len(projects):>4} rows")

# Quick lookup
project_start: dict[int, date] = {pid: start for pid, *_, start, _ in projects}


# ---------------------------------------------------------------------------
# 3. ASSIGNMENTS  (project_id -> list of person_ids)
# ---------------------------------------------------------------------------

ROLES = [
    "Tech Lead", "ML Engineer", "Backend Engineer", "Data Engineer",
    "DevOps", "Analyst", "Product Manager", "Researcher", "Designer",
]

project_teams: dict[int, list[int]] = {
    1:  [1, 2, 8, 10, 20],
    2:  [2, 9, 12, 20],
    3:  [5, 11, 21, 22],
    4:  [6, 12, 18, 24],
    5:  [3, 8, 9, 13, 23],
    6:  [6, 12, 16, 18, 25],
    7:  [4, 14, 15, 22, 23],
    8:  [7, 10, 16, 17],
    9:  [4, 8, 14, 15, 24],
    10: [6, 12, 16, 18],
    11: [2, 7, 10, 11, 17],
    12: [5, 18, 20, 24],
    13: [3, 9, 23, 25],
    14: [6, 12, 16, 18, 25],
    15: [1, 5, 11, 22],
}

assignments: list[tuple] = []
for proj_id, team in project_teams.items():
    proj_s = project_start[proj_id]
    for i, person_id in enumerate(team):
        role = ROLES[i % len(ROLES)]
        hours = random.randint(5, 20)
        earliest = max(proj_s, person_start[person_id])
        joined = rand_date(earliest, min(earliest + timedelta(days=30), TODAY))
        assignments.append((person_id, proj_id, role, hours, joined))

with open(DATA_DIR / "assignments.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["person_id", "project_id", "role", "hours_per_week", "joined_date"])
    w.writerows(assignments)

print(f"assignments: {len(assignments):>4} rows")


# ---------------------------------------------------------------------------
# 4. TASKS  (target: 250+)
# ---------------------------------------------------------------------------

TASK_VERBS = [
    "Set up", "Implement", "Write", "Build", "Design",
    "Review", "Test", "Deploy", "Refactor", "Document",
    "Integrate", "Debug", "Optimize", "Configure", "Validate",
]
TASK_OBJECTS = [
    "CI/CD pipeline", "data schema", "REST API endpoints", "unit tests",
    "model training loop", "prompt templates", "vector database",
    "evaluation harness", "monitoring alerts", "admin dashboard",
    "API documentation", "caching layer", "auth middleware",
    "data ingestion module", "embedding pipeline", "feedback widget",
    "staging deployment", "load-test suite", "runbook", "data lineage graph",
    "rate-limiting logic", "retry/backoff logic", "batch inference job",
    "model versioning", "A/B test framework", "RBAC permissions",
    "webhook handlers", "data quality checks", "cost dashboard",
    "technical specification",
]

tasks: list[tuple] = []
task_id = 1

for proj_id, team in project_teams.items():
    _, _, _, _, _, proj_s, proj_status = next(p for p in projects if p[0] == proj_id)
    n = random.randint(17, 25)   # tasks per project → 255-375 total

    for _ in range(n):
        desc = f"{random.choice(TASK_VERBS)} {random.choice(TASK_OBJECTS)}"
        created = rand_date(proj_s, min(proj_s + timedelta(days=200), TODAY - timedelta(days=15)))
        due = created + timedelta(days=random.randint(7, 60))

        # 90 % of tasks are assigned; always to a team member
        if random.random() < 0.90:
            assignee: int | None = random.choice(team)
            # Task must not be created before the assignee joined the company
            if created < person_start[assignee]:
                created = rand_date(
                    person_start[assignee],
                    min(person_start[assignee] + timedelta(days=120), TODAY - timedelta(days=15)),
                )
                due = created + timedelta(days=random.randint(7, 60))
        else:
            assignee = None

        # Completed date — only for plausible statuses
        completed: date | None = None
        if proj_status == "done" and random.random() < 0.95:
            completed = rand_date(created, min(due + timedelta(days=10), TODAY))
        elif proj_status == "active" and random.random() < 0.55:
            completed = rand_date(created, min(due, TODAY))

        tasks.append((task_id, proj_id, desc, created,
                      assignee if assignee is not None else "",
                      due,
                      completed if completed is not None else ""))
        task_id += 1

with open(DATA_DIR / "tasks.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "project_id", "description", "created_date",
                "assigned_to", "due_date", "completed_date"])
    w.writerows(tasks)

print(f"tasks:       {len(tasks):>4} rows")


# ---------------------------------------------------------------------------
# 5. EXPENSES  (target: 150+)
# ---------------------------------------------------------------------------

EXP_CATEGORIES = ["GPU cloud", "data labeling", "software", "travel"]
EXP_NOTES: dict[str, list[str]] = {
    "GPU cloud":    ["AWS EC2 training run", "GCP A100 cluster", "Azure ML compute",
                     "Lambda Labs GPU rental", "CoreWeave batch job"],
    "data labeling":["Scale AI annotation batch", "Labelbox project", "MTurk HIT batch",
                     "Appen data collection", "Internal labeling sprint"],
    "software":     ["GitHub Copilot seats", "OpenAI API credits", "Anthropic API credits",
                     "Datadog monitoring", "Weights & Biases Pro"],
    "travel":       ["Client on-site visit", "NeurIPS conference", "ICLR registration",
                     "Team offsite travel", "Sales demo trip"],
}
EXP_RANGE: dict[str, tuple[float, float]] = {
    "GPU cloud":    (500, 8000),
    "data labeling":(300, 5000),
    "software":     (50, 2000),
    "travel":       (200, 3000),
}

expenses: list[tuple] = []
expense_id = 1

NO_EXPENSE_PROJECTS = {13, 14}   # planned projects have no expenses yet

for proj_id, team in project_teams.items():
    if proj_id in NO_EXPENSE_PROJECTS:
        continue   # leave these projects with no expenses so Q5 returns results
    _, _, _, _, _, proj_s, _ = next(p for p in projects if p[0] == proj_id)
    n = random.randint(9, 18)   # expenses per project → 135-270 total

    for _ in range(n):
        cat = random.choice(EXP_CATEGORIES)
        note = random.choice(EXP_NOTES[cat])
        exp_date = rand_date(proj_s, TODAY)
        lo, hi = EXP_RANGE[cat]
        amount = round(random.uniform(lo, hi), 2)
        expenses.append((expense_id, proj_id, exp_date, amount, cat, note))
        expense_id += 1

with open(DATA_DIR / "expenses.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "project_id", "date", "amount", "category", "note"])
    w.writerows(expenses)

print(f"expenses:    {len(expenses):>4} rows")
print(f"\nAll CSV files written to {DATA_DIR}/")
