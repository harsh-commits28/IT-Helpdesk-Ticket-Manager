"""
api.py
======
Flask REST API for the IT Helpdesk Ticket Manager.

Every database operation is performed here (through database.py).
The Streamlit frontend (app.py) communicates with this API over HTTP only.

Endpoints
---------
GET    /health                  - health / startup check (creates the DB)
GET    /tickets                 - list all tickets
GET    /tickets/<id>            - get one ticket
POST   /tickets                 - add a ticket
PUT    /tickets/<id>            - update a ticket
DELETE /tickets/<id>            - delete a ticket
GET    /stats/total             - total tickets raised
GET    /stats/most-common-issue - most common issue type
GET    /stats/status-summary    - Open / Assigned / Closed counts
"""

import sqlite3

from flask import Flask, jsonify, request

import database

app = Flask(__name__)
# Preserve the column order defined by the database layer so the Streamlit
# table shows: ticket_id, raised_by, issue_type, raised_date, status.
app.json.sort_keys = False


def _error(message, code=400):
    return jsonify({"success": False, "error": message}), code


@app.after_request
def _no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/health")
def health():
    database.init_db()
    return jsonify({"status": "ok"})


@app.get("/tickets")
def list_tickets():
    return jsonify({"success": True, "tickets": database.fetch_all_tickets()})


@app.get("/tickets/<int:ticket_id>")
def get_one_ticket(ticket_id):
    ticket = database.get_ticket(ticket_id)
    if ticket is None:
        return _error("Ticket not found.", 404)
    return jsonify({"success": True, "ticket": ticket})


@app.post("/tickets")
def add_ticket():
    data = request.get_json(silent=True) or {}
    raised_by = data.get("raised_by", "")
    issue_type = data.get("issue_type", "")
    raised_date = data.get("raised_date", "")
    status = data.get("status", "")

    valid, message = database.validate_ticket(raised_by, issue_type, raised_date, status)
    if not valid:
        return _error(message, 400)

    try:
        ticket_id = database.insert_ticket(raised_by, issue_type, raised_date, status)
    except sqlite3.Error as exc:
        return _error(f"Database error: {exc}", 500)

    return jsonify(
        {
            "success": True,
            "message": "Ticket added successfully.",
            "ticket": database.get_ticket(ticket_id),
        }
    ), 201


@app.put("/tickets/<int:ticket_id>")
def edit_ticket(ticket_id):
    if database.get_ticket(ticket_id) is None:
        return _error("Ticket not found.", 404)

    data = request.get_json(silent=True) or {}
    raised_by = data.get("raised_by", "")
    issue_type = data.get("issue_type", "")
    raised_date = data.get("raised_date", "")
    status = data.get("status", "")

    valid, message = database.validate_ticket(raised_by, issue_type, raised_date, status)
    if not valid:
        return _error(message, 400)

    try:
        database.update_ticket(ticket_id, raised_by, issue_type, raised_date, status)
    except sqlite3.Error as exc:
        return _error(f"Database error: {exc}", 500)

    return jsonify(
        {
            "success": True,
            "message": "Ticket updated successfully.",
            "ticket": database.get_ticket(ticket_id),
        }
    )


@app.delete("/tickets/<int:ticket_id>")
def remove_ticket(ticket_id):
    if database.get_ticket(ticket_id) is None:
        return _error("Ticket not found.", 404)
    database.delete_ticket(ticket_id)
    return jsonify({"success": True, "message": "Ticket deleted successfully."})


@app.get("/stats/total")
def total_tickets():
    return jsonify({"success": True, "total_tickets": database.get_total_tickets()})


@app.get("/stats/most-common-issue")
def most_common_issue():
    issue, count = database.get_most_common_issue()
    return jsonify({"success": True, "issue_type": issue, "count": count})


@app.get("/stats/issue-distribution")
def issue_distribution():
    return jsonify({"success": True, "distribution": database.get_issue_distribution()})


@app.get("/stats/status-summary")
def status_summary():
    return jsonify({"success": True, "summary": database.get_status_summary()})


if __name__ == "__main__":
    database.init_db()
    app.run(host="127.0.0.1", port=5000, debug=False)
