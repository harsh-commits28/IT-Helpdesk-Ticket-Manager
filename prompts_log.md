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

## Errors encountered and fixes

| # | Error / problem | Fix |
|---|-----------------|-----|
| 1 | The PDF could not be read directly by the model (`does not support pdf input`). | Extracted its text with Python `pypdf` using a small helper script. |
| 2 | Initial attempt to print PDF pages with a Python list comprehension of `print()` calls raised `SyntaxError: invalid syntax`. | Rewrote the extraction as a normal `for` loop in a script file. |
| 3 | Ambiguity: the PDF required a REST API and CRUD while the project spec demanded the simple mandatory stack. | Resolved with the user: Streamlit frontend + Flask REST API + SQLite, exposing exactly the five required features. |
| 4 | Risk of multiple Flask servers when Streamlit reruns the script on every interaction. | Added a `st.session_state` flag plus an HTTP `/health` check so the API thread is started only once. |
| 5 | Unit tests could have polluted the real `helpdesk.db`. | Tests patch `database.DB_PATH` to a temporary file created with `tempfile.mkdtemp()`. |

## Result

All five required features work against real SQLite data through the REST API,
and the automated test suite passes.
