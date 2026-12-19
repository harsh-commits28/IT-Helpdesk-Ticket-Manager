# IT Helpdesk Ticket Manager

**Subject:** 1BCSK307 – AI Assisted Software Development
**Semester:** III [O]
**Student:** HARSH VARDHAN CHAUHAN
**USN:** 1BY25CS123

**GitHub repository:** https://github.com/harsh-commits28/IT-Helpdesk-Ticket-Manager

---

![IT Helpdesk dashboard](docs/dashboard.png)

*Dashboard screenshot. Every figure shown is read live from `helpdesk.db`.*

## 1. Project Title

**IT Helpdesk Ticket Manager**

## 2. Student Name

HARSH VARDHAN CHAUHAN

## 3. USN

1BY25CS123

## 4. Problem Statement

Build an **IT Helpdesk Ticket Manager** application with five features:

1. **Add Record** – add a helpdesk ticket using Raised By, Issue Type, Raised Date and Status.
2. **View Records** – view the records stored in the `tickets` table.
3. **Total Tickets Raised** – total number of tickets, calculated from the actual SQLite records.
4. **Most Common Issue Type** – the most frequent issue type, calculated from the actual records (not hardcoded).
5. **Status-wise Summary** – counts for **Open**, **Assigned** and **Closed**, based on the actual database records.

All statistics are computed from the real database at runtime.

## 5. Business Scenario

The college IT team handles requests such as Wi-Fi issues and software installs and needs a way to track them. This application records each request as a ticket and provides a small dashboard to see how many tickets were raised, which issue is most common, and how many tickets are Open, Assigned or Closed.

## 6. Technology Stack (Mandatory)

- **Python** 3
- **Streamlit** – web frontend
- **SQLite** – database (part of the Python standard library)
- **Flask** – REST API backend; every database operation goes through this API
- **Virtual Environment** – isolated dependency environment (`venv/`)
- **Git** – version control

> No alternative database, UI framework or programming language is used.

## 7. Database Details

- **Database file:** `helpdesk.db`
- Created automatically in the project folder when the application starts.
- All access goes through `database.py`, which is called only by the Flask API.
- Three non-structural indexes (`status`, `issue_type`, `raised_date`) are created automatically for faster status, issue and date queries. They do not change the table or its five required columns.

## 8. Table Details

**Table:** `tickets`

| Column        | Type    | Description                                  |
|---------------|---------|----------------------------------------------|
| `ticket_id`   | INTEGER | Primary key, auto-incremented                 |
| `raised_by`   | TEXT    | Person who raised the ticket (required)       |
| `issue_type`  | TEXT    | Type of issue, e.g. "Wi-Fi issue" (required)  |
| `raised_date` | TEXT    | Date raised in `YYYY-MM-DD` format (required) |
| `status`      | TEXT    | One of `Open`, `Assigned`, `Closed`           |

## 9. Functional Requirements

| # | Feature | Where in the app |
|---|---------|------------------|
| 1 | Add Record | Top bar → **+ New ticket** form |
| 2 | View Records | Top bar → **Tickets** → All Tickets table |
| 3 | Total Tickets Raised | Dashboard → **Total Tickets** KPI card (also shown on the Tickets screen) |
| 4 | Most Common Issue Type | Dashboard → **Top Issue** KPI and **Common Issues** ranked bars |
| 5 | Status-wise Summary (Open / Assigned / Closed) | Dashboard → **Ticket Status** donut and legend; Tickets → status filter buttons |

The five features are embedded in the product flow rather than shown as a
sidebar menu. The Streamlit sidebar is hidden; navigation lives in the top bar
and in the dashboard's clickable metric cards.

**Input validation:** Raised By and Issue Type cannot be empty; Raised Date must be a valid date; Status must be one of Open / Assigned / Closed. Validation is performed in the Streamlit form and again in the API.

### Presentation and supporting features

- **Dashboard** – a live operations banner (status counts and oldest open ticket), a top-bar global search, prominent hero actions (`+ New ticket`, `View open queue`), a live queue strip, five clickable KPI cards, a status donut with distribution bar, a ranked issue-volume panel, clickable **Queue Snapshots** (oldest open / recently closed tickets), and a compact Recent Tickets table.
- **Tickets** – status filter buttons, issue-type filter, live search, CSV download and the exact five database columns in a clean table.
- **Manage a ticket** – edit/delete controls inside the Tickets screen, through the API (complete CRUD as required by the assessment brief).
- **New ticket** – focused two-column form; on success the app shows a confirmation and returns to the refreshed ticket list.
- **Analytics** – a distinct top-bar screen (replacing a duplicate Create tab) with status/issue percentages, a donut, distribution bars and requests by raised date. Ticket creation is available from the single **+ New ticket** action.
- Navigation and deep-links use native Streamlit buttons with URL query parameters (`?view=...&status=...&issue=...&q=...`), because Streamlit intercepts plain HTML anchors.
- Restrained dark enterprise theme (configured in `.streamlit/config.toml`): deep navy surfaces, one blue accent colour, consistent status chips and clear empty states — no extra UI library.

## 10. Project Structure

```
IT-Helpdesk-Ticket-Manager/
│
├── app.py            # Streamlit frontend (HTTP client only)
├── api.py            # Flask REST API (owns all database operations)
├── database.py       # SQLite helpers and validation
├── requirements.txt  # Python dependencies
├── README.md         # This documentation
├── prompts_log.md    # AI prompts, errors and fixes log
├── .gitignore        # Git exclusions
├── .coveragerc       # Coverage configuration
├── .streamlit/
│   └── config.toml   # Dark theme configuration
├── helpdesk.db       # SQLite database (auto-created)
├── seed_demo.py      # Loads sample tickets for the demonstration
├── docs/
│   ├── dashboard.png   # Dashboard screenshot used in this README
│   ├── API.md          # REST API documentation
│   ├── DESIGN.md       # UML / architecture diagrams
│   ├── TEST_CASES.md   # Test-case table and results
│   └── coverage.txt    # Backend coverage report
└── tests/
    └── test_manager.py  # Unit / API tests
```

A local `venv/` may be created for development; it is excluded from Git.

## 11. Setup Instructions

```bash
# 1. Download / extract the project and open a terminal in this folder
cd IT-Helpdesk-Ticket-Manager

# 2. Create a virtual environment
python -m venv venv
```

## 12. Virtual Environment Instructions

**Windows (PowerShell):**
```powershell
venv\Scripts\activate
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

Deactivate when finished with `deactivate`.

## 13. Dependency Installation

```bash
pip install -r requirements.txt
```

`requirements.txt` contains Streamlit, Flask, requests and pandas. SQLite is part of the Python standard library.

## 14. How to Run the Streamlit Application

```bash
streamlit run app.py
```

The Flask API is started automatically in the background by `app.py`, so one command is enough.
Open the URL printed by Streamlit (usually `http://localhost:8501`).

**Alternative (two terminals):**
```bash
# Terminal 1 – API
python api.py

# Terminal 2 – Frontend
streamlit run app.py
```

## 15. Git Instructions

```bash
git init
git add .
git commit -m "Initial project setup"
```

Additional useful commands:

```bash
git status                 # see changed files
git add .
git commit -m "Descriptive message"
git log --oneline          # view commit history
git remote add origin https://github.com/harsh-commits28/IT-Helpdesk-Ticket-Manager.git
git push -u origin main
```

`.gitignore` excludes `venv/`, `__pycache__/`, `*.pyc` and the runtime `helpdesk.db`.

## 16. Testing Information

Run the automated test suite from the project folder:

```bash
python -m unittest discover -s tests -v
```

The suite verifies: database creation and exact schema, insertion and retrieval,
total count, most common issue type, issue-type distribution, status summary for
Open / Assigned / Closed, input validation, safe parameterized inserts,
update/delete (CRUD), and every API endpoint. Tests use a temporary database so
the real `helpdesk.db` is untouched.

Supporting evidence for the report:

- `docs/API.md` – REST API reference with request/response examples
- `docs/DESIGN.md` – use-case, class, sequence, ER and deployment diagrams (Mermaid)
- `docs/TEST_CASES.md` – automated and manual test-case table with results
- `docs/coverage.txt` – backend coverage report (93% total)

Manual check in the browser:

1. **Dashboard** – confirm the KPI cards, status donut, issue bars and Recent Tickets all show live values.
2. Click a KPI card's action button (for example **View open →**) – confirm the Tickets screen opens filtered to that status.
3. **Tickets** – confirm all five columns are shown; try the status buttons, issue-type filter, search box and CSV download.
4. **+ New ticket** – create a ticket; confirm the success banner appears, the new row is shown, and the counts update.
5. Add several tickets with the same issue type and confirm it becomes/stays the Top Issue on the dashboard.
6. Open **Manage a ticket** on the Tickets screen – edit a status and delete a ticket, then re-check the dashboard.

## 17. Demo Data

For the Skill Laboratory demonstration, `helpdesk.db` is preloaded with
**45 realistic college IT tickets** (Wi-Fi issues, software installs, printer
issues, etc.). These are ordinary records inserted through `POST /tickets`, so
every dashboard statistic is calculated from real database rows — nothing is
hardcoded.

Current demo figures: **Total 45 · Most common: Wi-Fi issue (14) ·
Open 17 / Assigned 15 / Closed 13**.

To restore the sample set after clearing it (works with or without Streamlit
running):

```bash
python seed_demo.py            # adds samples only when the table is empty
python seed_demo.py --force    # adds samples even if tickets already exist
```

You can delete individual tickets from **Manage a ticket** on the Tickets
screen, or start fresh by deleting `helpdesk.db` (the app recreates it
automatically).

A record of the AI prompts used and the errors fixed is kept in `prompts_log.md`.
