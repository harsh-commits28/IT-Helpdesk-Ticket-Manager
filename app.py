"""
app.py
======
Streamlit frontend for the IT Helpdesk Ticket Manager.

This file contains NO direct database access. It only talks to the
Flask REST API (api.py) over HTTP. A Flask server is started automatically
in a background thread when the app is launched with::

    streamlit run app.py

Alternatively, run ``python api.py`` in a separate terminal first; the
frontend will detect the running API and reuse it.
"""

import threading
import time

import requests
import streamlit as st

from api import app as flask_app

API_BASE = "http://127.0.0.1:5000"

st.set_page_config(
    page_title="IT Helpdesk Ticket Manager",
    page_icon="🎫",
    layout="centered",
)


def _health():
    try:
        return requests.get(f"{API_BASE}/health", timeout=1).status_code == 200
    except requests.RequestException:
        return False


def _run_api():
    flask_app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


def ensure_api_running():
    """Start the Flask API in a background thread if it is not already up."""
    if _health():
        return
    if not st.session_state.get("_api_started"):
        st.session_state["_api_started"] = True
        threading.Thread(target=_run_api, daemon=True).start()
    for _ in range(50):
        if _health():
            return
        time.sleep(0.1)


def safe_get(path):
    try:
        return requests.get(f"{API_BASE}{path}", timeout=5).json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the API: {exc}")
        return None


def safe_post(path, payload):
    try:
        return requests.post(f"{API_BASE}{path}", json=payload, timeout=5).json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the API: {exc}")
        return None


ensure_api_running()

st.title("🎫 IT Helpdesk Ticket Manager")
st.caption(
    "1BCSK307 – AI Assisted Software Development  |  "
    "HARSH VARDHAN CHAUHAN (1BY25CS123)"
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Add Record",
        "View Records",
        "Total Tickets Raised",
        "Most Common Issue Type",
        "Status-wise Summary",
    ],
)

if page == "Add Record":
    st.header("Add Record")
    st.write("Enter the details of the new helpdesk ticket.")

    with st.form("add_ticket_form", clear_on_submit=True):
        raised_by = st.text_input("Raised By", placeholder="e.g. Ananya")
        issue_type = st.text_input("Issue Type", placeholder="e.g. Wi-Fi issue")
        raised_date = st.date_input("Raised Date")
        status = st.selectbox("Status", ["Open", "Assigned", "Closed"])
        submitted = st.form_submit_button("Add Ticket")

    if submitted:
        if not raised_by.strip():
            st.error("Raised By must not be empty.")
        elif not issue_type.strip():
            st.error("Issue Type must not be empty.")
        else:
            result = safe_post(
                "/tickets",
                {
                    "raised_by": raised_by,
                    "issue_type": issue_type,
                    "raised_date": raised_date.isoformat(),
                    "status": status,
                },
            )
            if result and result.get("success"):
                st.success(result.get("message", "Ticket added successfully."))
                st.write(f"**Ticket ID:** {result['ticket']['ticket_id']}")
            elif result:
                st.error(result.get("error", "Invalid input."))

elif page == "View Records":
    st.header("View Records")
    data = safe_get("/tickets")
    if data is not None:
        tickets = data.get("tickets", [])
        if tickets:
            st.dataframe(tickets, width="stretch", hide_index=True)
            st.caption(f"Showing {len(tickets)} ticket(s) from the tickets table.")
        else:
            st.info("No tickets yet. Add one from the 'Add Record' page.")

elif page == "Total Tickets Raised":
    st.header("Total Tickets Raised")
    data = safe_get("/stats/total")
    if data is not None:
        st.metric("Total Tickets Raised", data.get("total_tickets", 0))
    st.caption("Calculated from the tickets table in helpdesk.db.")

elif page == "Most Common Issue Type":
    st.header("Most Common Issue Type")
    data = safe_get("/stats/most-common-issue")
    if data is not None:
        issue = data.get("issue_type")
        count = data.get("count", 0)
        if issue:
            st.metric("Most Common Issue Type", issue)
            st.write(f"**{issue}** appears in {count} ticket(s).")
        else:
            st.info("No tickets yet, so there is no common issue type.")
    st.caption("Calculated from the tickets table in helpdesk.db.")

elif page == "Status-wise Summary":
    st.header("Status-wise Summary")
    data = safe_get("/stats/status-summary")
    if data is not None:
        summary = data.get("summary", {})
        col1, col2, col3 = st.columns(3)
        col1.metric("Open", summary.get("Open", 0))
        col2.metric("Assigned", summary.get("Assigned", 0))
        col3.metric("Closed", summary.get("Closed", 0))
    st.caption("Calculated from the tickets table in helpdesk.db.")
