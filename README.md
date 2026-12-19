# IT Helpdesk Ticket Manager

**Subject:** 1BCSK307 – AI Assisted Software Development
**Semester:** III [O]
**Student:** HARSH VARDHAN CHAUHAN
**USN:** 1BY25CS123

---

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
| 1 | Add Record | Sidebar → **➕ Add Record** form |
| 2 | View Records | Sidebar → **📋 View Records** table |
| 3 | Total Tickets Raised | Sidebar → **🔢 Total Tickets Raised** |
| 4 | Most Common Issue Type | Sidebar → **🔥 Most Common Issue Type** |
| 5 | Status-wise Summary (Open / Assigned / Closed) | Sidebar → **📈 Status-wise Summary** |

All five features are also summarized visually on the **🏠 Overview** dashboard.

**Input validation:** Raised By and Issue Type cannot be empty; Raised Date must be a valid date; Status must be one of Open / Assigned / Closed. Validation is performed in the Streamlit form and again in the API.

### Presentation and supporting features

- **🏠 Overview** – metric cards, a status bar chart, a CSS donut chart and a recent-tickets table.
- **📋 View Records** – live search, status filter and CSV download, with the exact five database columns shown.
- **✏️ Manage Tickets** – update and delete tickets through the API (complete CRUD as required by the assessment brief).
- **🔥 Most Common Issue Type** – also shows a bar chart of all issue types, computed with SQL `GROUP BY`.
- Custom CSS theme, gradient hero, status badges, empty states and toast feedback — no extra UI library is used.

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
├── .streamlit/
│   └── config.toml   # Light theme configuration
├── helpdesk.db       # SQLite database (auto-created)
├── seed_demo.py      # Loads sample tickets for the demonstration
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

`requirements.txt` contains Streamlit, Flask and requests only. SQLite is part of the Python standard library.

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
git remote add origin <repository-url>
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

Manual check in the browser:

1. Add a ticket with Status = Open, then another with Status = Assigned and one with Closed.
2. **📋 View Records** – confirm all five columns are shown; try the search box, status filter and CSV download.
3. **🔢 Total Tickets Raised** – confirm the count matches.
4. **🔥 Most Common Issue Type** – add several tickets with the same issue type and confirm it appears in both the metric and the chart.
5. **📈 Status-wise Summary** – confirm Open / Assigned / Closed counts change after adding tickets.
6. **🏠 Overview** – confirm the cards, charts and recent tickets reflect the same data.
7. **✏️ Manage Tickets** – edit a ticket's status and delete a ticket, then re-check the statistics.

## 17. Demo Data

For the Skill Laboratory demonstration, `helpdesk.db` is preloaded with
**15 realistic college IT tickets** (Wi-Fi issues, software installs, printer
issues, etc.). These are ordinary records inserted through `POST /tickets`, so
every dashboard statistic is calculated from real database rows — nothing is
hardcoded.

Current demo figures: **Total 15 · Most common: Wi-Fi issue (7) ·
Open 6 / Assigned 5 / Closed 4**.

To restore the sample set after clearing it (works with or without Streamlit
running):

```bash
python seed_demo.py            # adds samples only when the table is empty
python seed_demo.py --force    # adds samples even if tickets already exist
```

You can delete individual tickets from **✏️ Manage Tickets**, or start fresh by
deleting `helpdesk.db` (the app recreates it automatically).

A record of the AI prompts used and the errors fixed is kept in `prompts_log.md`.
