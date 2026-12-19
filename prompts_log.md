# AI-Assisted Development Log

Project: **IT Helpdesk Ticket Manager** – HARSH VARDHAN CHAUHAN (1BY25CS123)

This file records representative prompts given to the AI assistant, the errors
that appeared, and how they were fixed, as required by the assessment brief.

## Prompts used

1. *"Read the attached instructions PDF and inspect the workspace. Build the project assigned to USN 1BY25CS123 without changing the title, database, table, columns, features or stack."*
2. *"Create the SQLite layer with database helpdesk.db and table tickets having exactly ticket_id, raised_by, issue_type, raised_date and status. Use parameterized inserts and compute all statistics from real records."*
3. *"Create a Flask REST API so that every database operation goes through the API, with validation and complete CRUD endpoints."*
4. *"Create a Streamlit frontend with navigation for exactly the five required features and clear success/error feedback."*
5. *"Write unit tests that verify database creation, schema, insertion, retrieval, all statistics, validation and every API endpoint using a temporary database."*
6. *"Write a README covering all sixteen required documentation sections."*
7. *"The Streamlit app looks too basic. Improve the overall visual quality and add useful features, but keep the exact database, five required features and technology stack unchanged."*
8. *"Add an SQL-computed issue-distribution endpoint so the new chart comes from real database records, and cover it with tests."*
9. *"The frontend looks empty with 0/0 everywhere. Add specific sample data so the demonstration looks populated, while keeping every statistic calculated from the database."*
10. *"Significantly improve the frontend/UI/UX. Do not rebuild the backend. Replace the sidebar-first CRUD layout with a real IT Helpdesk product: dashboard home, clickable KPI cards, status and issue analytics, recent tickets, prominent create action, and a proper All Tickets screen. Keep every value live from SQLite."*
11. *"Make the landing page much more complete and redesign it so it looks more presentable and impressive; you may change the theme. Keep the backend and assignment features intact."*
12. *"Scan expokit.in and integrate the four most relevant patterns: a live operations banner, top-bar global search, clickable queue snapshot cards, and stronger hero CTAs."*
13. *"The Open queue / Recently closed snapshot bars look bland, and Create and + New ticket do the same thing. Make the snapshots eye-catching and replace the Create tab with something unique and meaningful."*
14. *"Include more data than 15 tickets, fix the misalignment under Open queue / Recently closed, add some good animation or 3D design to the landing page, and is it possible to add a login page?"*
15. *"Would implementing all the scalability items make the project too complex?" — resolved by adding only non-structural indexes and documenting the rest as future work.*
16. *"Generate the coverage.py report, API documentation, UML diagrams and a test-case table for the evaluation report."*

## Errors encountered and fixes

| # | Error / problem | Fix |
|---|-----------------|-----|
| 1 | The PDF could not be read directly by the model (`does not support pdf input`). | Extracted its text with Python `pypdf` using a small helper script. |
| 2 | Initial attempt to print PDF pages with a Python list comprehension of `print()` calls raised `SyntaxError: invalid syntax`. | Rewrote the extraction as a normal `for` loop in a script file. |
| 3 | Ambiguity: the PDF required a REST API and CRUD while the project spec demanded the simple mandatory stack. | Resolved with the user: Streamlit frontend + Flask REST API + SQLite, exposing exactly the five required features. |
| 4 | Risk of multiple Flask servers when Streamlit reruns the script on every interaction. | Added a `st.session_state` flag plus an HTTP `/health` check so the API thread is started only once. |
| 5 | Unit tests could have polluted the real `helpdesk.db`. | Tests patch `database.DB_PATH` to a temporary file created with `tempfile.mkdtemp()`. |
| 6 | `ResourceWarning: unclosed database` because sqlite3's `with` block commits but does not close. | Added a `_connection()` context manager that closes the connection in `finally`. |
| 7 | Flask `jsonify` sorted keys alphabetically, so the table columns lost their required order. | Set `app.json.sort_keys = False`. |
| 8 | Streamlit deprecated `use_container_width`. | A development build switched to `width="stretch"`; the current UI uses `use_container_width=True` on its native navigation/filter buttons, so no layout change is needed for submission. |
| 9 | Windows console (`cp1252`) failed to print the emoji title during the live AppTest check. | Reconfigured the temporary check script's stdout to UTF-8. |
| 10 | Streamlit intercepts plain HTML anchor clicks inside `st.markdown`, so `<a href="?view=tickets">` links did not navigate. | Replaced all navigation/deep-links with native `st.button` callbacks that set `st.query_params`. |
| 11 | Streamlit's own `.stMarkdown a` styles overrode the custom link styling (underlined blue links, heading anchors). | Added higher-specificity CSS overrides; later removed anchors entirely in the button-based redesign. |
| 12 | The KPI card row wrapped from five cards to 3+2 at ~1150px. | Used an explicit five-column grid with responsive breakpoints. |

## Result

All five required features work against real SQLite data through the REST API,
and the automated test suite passes.
