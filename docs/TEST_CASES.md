# Test Cases and Results

Automated suite: `python -m unittest discover -s tests -v`
Coverage: `coverage run -m unittest discover -s tests` then `coverage report -m`
(see `docs/coverage.txt`).

## Automated test cases

| ID | Test | Feature covered | Expected | Result |
|---|---|---|---|---|
| TC-01 | `test_01_database_created_with_exact_schema` | Database | DB file created; columns exactly `ticket_id, raised_by, issue_type, raised_date, status` | Pass |
| TC-02 | `test_02_insert_and_retrieve_records` | Add / View | Inserted ticket retrieved with all five fields | Pass |
| TC-03 | `test_03_total_tickets_raised_from_database` | Total count | Count changes from 0 to 3 after inserts | Pass |
| TC-04 | `test_04_most_common_issue_type_from_database` | Most common issue | Returns `Wi-Fi issue`, count 2 | Pass |
| TC-05 | `test_05_status_summary_from_database` | Status summary | Open 2 / Assigned 1 / Closed 1 | Pass |
| TC-06 | `test_06_status_summary_changes_after_insert` | Status summary | Closed count rises from 1 to 2 after insert | Pass |
| TC-07 | `test_07_validation` | Validation | Empty fields, bad date and invalid status rejected | Pass |
| TC-08 | `test_08_parameterized_insert_is_safe` | SQL safety | Quoted/injection-style string stored literally; table intact | Pass |
| TC-09 | `test_09_update_and_delete_crud` | CRUD | Update changes status; delete removes row | Pass |
| TC-10 | `test_10_health_endpoint` | API health | `GET /health` returns 200 and `{"status":"ok"}` | Pass |
| TC-11 | `test_11_api_add_ticket` | API create | `POST /tickets` returns 201 and created ticket | Pass |
| TC-12 | `test_12_api_rejects_invalid_ticket` | API validation | Empty `raised_by` returns 400; no row inserted | Pass |
| TC-13 | `test_13_api_view_and_stats` | API read + stats | Ticket list, total, common issue and status summary correct | Pass |
| TC-14 | `test_14_api_update_delete_and_not_found` | API CRUD | PUT/DELETE succeed; missing ticket returns 404 | Pass |
| TC-15 | `test_15_issue_distribution_from_database_and_api` | Issue analytics | SQL grouping and `/stats/issue-distribution` agree | Pass |
| TC-16 | `test_16_performance_indexes_exist` | Database performance | All three indexes exist | Pass |

**Result: 16/16 passed.**

## Manual / functional checks (live browser)

| ID | Action | Expected | Result |
|---|---|---|---|
| UI-01 | Open Dashboard | Live banner, KPI cards, donut, issue bars, recent tickets show database values | Pass |
| UI-02 | Click KPI `View open →` | Tickets screen opens filtered to Open status | Pass |
| UI-03 | Click a status filter button | Ticket list updates to that status | Pass |
| UI-04 | Type in top-bar global search and press Enter | Tickets screen opens with the term applied | Pass |
| UI-05 | Use issue-type filter and search box | Results narrow correctly | Pass |
| UI-06 | Create a ticket through `+ New ticket` | Success banner, new row visible, counts increase | Pass |
| UI-07 | Edit and delete a ticket in Manage a ticket | Database and dashboard update | Pass |
| UI-08 | Open Analytics screen | Status percentages, issue distribution and date trend are live | Pass |
| UI-09 | Click a row in Open queue / Recently closed snapshots | Exact ticket opens filtered in Tickets | Pass |
| UI-10 | Launch with an empty database | Intentional empty state with Create action | Pass |

## Coverage summary

Backend coverage (from `docs/coverage.txt`): **93% total**

| Module | Statements | Missed | Coverage |
|---|---|---|---|
| `api.py` | 78 | 9 | 88% |
| `database.py` | 91 | 2 | 98% |

Uncovered lines are mostly defensive database-error branches and 404 handling
paths. No core requirement logic is uncovered.
