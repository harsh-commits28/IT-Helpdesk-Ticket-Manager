"""
app.py
======
Streamlit frontend for the IT Helpdesk Ticket Manager.

This file contains NO direct database access. It only talks to the
Flask REST API (api.py) over HTTP. A Flask server is started
automatically in a background thread when the app is launched with::

    streamlit run app.py

Alternatively, run ``python api.py`` in a separate terminal first; the
frontend will detect the running API and reuse it.
"""

import html
import threading
import time
from datetime import date

import pandas as pd
import requests
import streamlit as st

from api import app as flask_app

API_BASE = "http://127.0.0.1:5000"
STATUSES = ["Open", "Assigned", "Closed"]
STUDENT = "HARSH VARDHAN CHAUHAN"
USN = "1BY25CS123"

st.set_page_config(
    page_title="IT Helpdesk Ticket Manager",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
:root {
  --ink: #0f172a;
  --muted: #64748b;
  --blue: #3b82f6;
  --amber: #f59e0b;
  --green: #10b981;
}
.stApp {
  background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 55%, #fdf2f8 100%);
}
.block-container { padding: 2.2rem 3rem 3rem; max-width: 1280px; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0b1220 0%, #172554 100%);
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stRadio label {
  padding: .55rem .8rem;
  border-radius: 10px;
  font-weight: 600;
}
[data-testid="stSidebar"] .stRadio label:hover { background: rgba(255,255,255,.08); }
.side-brand {
  background: rgba(255,255,255,.08);
  border: 1px solid rgba(255,255,255,.16);
  border-radius: 14px;
  padding: .9rem 1rem;
  margin-bottom: 1.2rem;
}
.side-brand b { color: #fff; font-size: 1rem; }
.side-brand small { color: #bfdbfe; font-size: .75rem; }
.hero {
  display: flex;
  align-items: center;
  gap: 1.1rem;
  padding: 1.4rem 1.6rem;
  border-radius: 18px;
  background: linear-gradient(120deg, #1d4ed8, #7c3aed);
  color: #fff;
  box-shadow: 0 12px 30px rgba(29,78,216,.25);
  margin-bottom: 1.5rem;
}
.hero-icon { font-size: 2.6rem; line-height: 1; }
.hero-title { font-size: 1.6rem; font-weight: 800; letter-spacing: -.02em; }
.hero-sub { color: #dbeafe; font-size: .95rem; margin-top: .2rem; }
.hero-badge {
  margin-left: auto;
  background: rgba(255,255,255,.18);
  border: 1px solid rgba(255,255,255,.35);
  padding: .45rem .8rem;
  border-radius: 999px;
  font-size: .8rem;
  font-weight: 700;
}
.mcard {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-left: 5px solid var(--blue);
  border-radius: 14px;
  padding: 1.1rem 1.2rem;
  box-shadow: 0 6px 18px rgba(15,23,42,.06);
  height: 100%;
  min-height: 175px;
}
.mcard-icon { font-size: 1.3rem; }
.mcard-label {
  color: var(--muted);
  font-size: .78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: .06em;
  margin-top: .35rem;
}
.mcard-value { font-size: 1.5rem; font-weight: 800; margin: .2rem 0; word-break: break-word; }
.mcard-sub { color: var(--muted); font-size: .8rem; }
.badge { display: inline-block; padding: .25rem .65rem; border-radius: 999px; font-size: .78rem; font-weight: 700; }
.badge-open { background: #dbeafe; color: #1d4ed8; }
.badge-assigned { background: #fef3c7; color: #b45309; }
.badge-closed { background: #d1fae5; color: #047857; }
.donut {
  width: 170px; height: 170px; border-radius: 50%;
  display: grid; place-items: center; margin: 0 auto;
}
.donut-hole {
  width: 120px; height: 120px; background: #fff; border-radius: 50%;
  display: grid; place-items: center; text-align: center;
  box-shadow: inset 0 0 0 1px #e2e8f0;
}
.donut-value { font-size: 2rem; font-weight: 800; color: var(--ink); line-height: 1; }
.donut-label { font-size: .7rem; color: var(--muted); text-transform: uppercase; letter-spacing: .08em; }
.section-title { font-size: 1.2rem; font-weight: 800; color: var(--ink); margin: 1.4rem 0 .8rem; }
.empty-state {
  background: #fff; border: 1px dashed #cbd5e1; border-radius: 14px;
  padding: 2rem; text-align: center; color: var(--muted);
}
.ticket-table {
  width: 100%; border-collapse: collapse; background: #fff;
  border-radius: 12px; overflow: hidden;
  box-shadow: 0 6px 18px rgba(15,23,42,.06);
}
.ticket-table th {
  background: #f1f5f9; color: #475569; font-size: .75rem;
  text-transform: uppercase; letter-spacing: .05em; text-align: left;
  padding: .7rem .9rem;
}
.ticket-table td { padding: .7rem .9rem; border-top: 1px solid #eef2f7; font-size: .9rem; }
.footer {
  margin-top: 2.5rem; text-align: center; color: var(--muted);
  font-size: .8rem; border-top: 1px solid #e2e8f0; padding-top: 1rem;
}
div.stButton > button { border-radius: 10px; font-weight: 700; }
[data-testid="stMetric"] {
  background: #fff; border: 1px solid #e2e8f0;
  border-radius: 12px; padding: .8rem 1rem;
}
.stVegaLiteChart svg { background-color: transparent !important; }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# API plumbing
# ---------------------------------------------------------------------------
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


def api_request(method, path, payload=None):
    url = f"{API_BASE}{path}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=5)
        elif method == "POST":
            response = requests.post(url, json=payload, timeout=5)
        elif method == "PUT":
            response = requests.put(url, json=payload, timeout=5)
        else:
            response = requests.delete(url, timeout=5)
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the API: {exc}")
        return None


# ---------------------------------------------------------------------------
# Presentation helpers
# ---------------------------------------------------------------------------
def hero(subtitle="College IT requests, tracked and organized."):
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-icon">🎫</div>
          <div>
            <div class="hero-title">IT Helpdesk Ticket Manager</div>
            <div class="hero-sub">{subtitle}</div>
          </div>
          <div class="hero-badge">USN {USN}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def footer():
    st.markdown(
        f'<div class="footer">IT Helpdesk Ticket Manager · {STUDENT} · {USN} · '
        '1BCSK307 – AI Assisted Software Development</div>',
        unsafe_allow_html=True,
    )


def metric_card(icon, label, value, accent, sub=""):
    st.markdown(
        f"""
        <div class="mcard" style="border-left-color:{accent}">
          <div class="mcard-icon">{icon}</div>
          <div class="mcard-label">{html.escape(str(label))}</div>
          <div class="mcard-value" style="color:{accent}">{html.escape(str(value))}</div>
          <div class="mcard-sub">{html.escape(str(sub))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status):
    css = {
        "Open": "badge-open",
        "Assigned": "badge-assigned",
        "Closed": "badge-closed",
    }.get(status, "badge-open")
    return f'<span class="badge {css}">{html.escape(str(status))}</span>'


def donut(summary, total):
    if total == 0:
        gradient = "#e2e8f0 0 100%"
    else:
        a = summary.get("Open", 0) / total * 100
        b = summary.get("Assigned", 0) / total * 100
        gradient = (
            f"conic-gradient(#3b82f6 0 {a}%, "
            f"#f59e0b {a}% {a + b}%, "
            f"#10b981 {a + b}% 100%)"
        )
    st.markdown(
        f"""
        <div class="donut" style="background:{gradient}">
          <div class="donut-hole">
            <div>
              <div class="donut-value">{total}</div>
              <div class="donut-label">Tickets</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def ticket_table(rows):
    header = (
        "<tr><th>Ticket</th><th>Raised By</th><th>Issue Type</th>"
        "<th>Raised Date</th><th>Status</th></tr>"
    )
    body = "".join(
        "<tr>"
        f"<td>#{r['ticket_id']}</td>"
        f"<td>{html.escape(str(r['raised_by']))}</td>"
        f"<td>{html.escape(str(r['issue_type']))}</td>"
        f"<td>{html.escape(str(r['raised_date']))}</td>"
        f"<td>{status_badge(r['status'])}</td>"
        "</tr>"
        for r in rows
    )
    st.markdown(
        f'<table class="ticket-table">{header}{body}</table>',
        unsafe_allow_html=True,
    )


def empty_state(message):
    st.markdown(
        f'<div class="empty-state">🎉 {html.escape(message)}</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Startup and layout
# ---------------------------------------------------------------------------
ensure_api_running()

st.sidebar.markdown(
    '<div class="side-brand"><b>🎫 Helpdesk Portal</b><br>'
    f'<small>{STUDENT} · {USN}</small></div>',
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Overview",
        "➕ Add Record",
        "📋 View Records",
        "✏️ Manage Tickets",
        "🔢 Total Tickets Raised",
        "🔥 Most Common Issue Type",
        "📈 Status-wise Summary",
    ],
)


# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------
if page == "🏠 Overview":
    hero("Everything your IT team needs, in one view.")
    total_data = api_request("GET", "/stats/total") or {}
    common_data = api_request("GET", "/stats/most-common-issue") or {}
    summary_data = api_request("GET", "/stats/status-summary") or {}
    tickets_data = api_request("GET", "/tickets") or {}

    total = total_data.get("total_tickets", 0)
    issue = common_data.get("issue_type")
    issue_count = common_data.get("count", 0)
    summary = summary_data.get("summary", {})
    tickets = tickets_data.get("tickets", [])

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("🎟️", "Total Tickets Raised", total, "#2563eb", "Live from helpdesk.db")
    with c2:
        metric_card(
            "🔥", "Most Common Issue", issue or "—", "#7c3aed",
            f"{issue_count} ticket(s)" if issue else "No tickets yet",
        )
    with c3:
        metric_card("🟦", "Open Tickets", summary.get("Open", 0), "#2563eb", "Need attention")

    st.markdown('<div class="section-title">📊 Status breakdown</div>', unsafe_allow_html=True)
    left, right = st.columns([2, 1])
    with left:
        status_df = pd.DataFrame(
            {"Status": STATUSES,
             "Tickets": [summary.get(s, 0) for s in STATUSES]}
        ).set_index("Status")
        st.bar_chart(status_df, color="#6366f1", height=260)
    with right:
        donut(summary, total)
        st.markdown(
            "<div style='text-align:center'>"
            f"{status_badge('Open')} {summary.get('Open', 0)} &nbsp; "
            f"{status_badge('Assigned')} {summary.get('Assigned', 0)} &nbsp; "
            f"{status_badge('Closed')} {summary.get('Closed', 0)}"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">🕒 Recent tickets</div>', unsafe_allow_html=True)
    if tickets:
        ticket_table(list(reversed(tickets))[:5])
    else:
        empty_state("No tickets yet — add your first one from the Add Record page.")


# ---------------------------------------------------------------------------
# Add Record
# ---------------------------------------------------------------------------
elif page == "➕ Add Record":
    hero("Raise a new ticket for the IT team.")
    st.markdown('<div class="section-title">Ticket details</div>', unsafe_allow_html=True)

    with st.container(border=True):
        with st.form("add_ticket_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                raised_by = st.text_input("Raised By", placeholder="e.g. Ananya")
                issue_type = st.text_input("Issue Type", placeholder="e.g. Wi-Fi issue")
            with col2:
                raised_date = st.date_input("Raised Date", value=date.today())
                status = st.selectbox("Status", STATUSES)
            submitted = st.form_submit_button("➕ Add Ticket", type="primary", width="stretch")

        st.caption("Examples: Wi-Fi issue · Software install · Printer issue")

    if submitted:
        if not raised_by.strip():
            st.error("Raised By must not be empty.")
        elif not issue_type.strip():
            st.error("Issue Type must not be empty.")
        else:
            result = api_request(
                "POST",
                "/tickets",
                {
                    "raised_by": raised_by.strip(),
                    "issue_type": issue_type.strip(),
                    "raised_date": raised_date.isoformat(),
                    "status": status,
                },
            )
            if result and result.get("success"):
                st.toast("Ticket added successfully!")
                st.success(result.get("message", "Ticket added successfully."))
                st.write(f"**Ticket ID:** #{result['ticket']['ticket_id']}")
            elif result:
                st.error(result.get("error", "Invalid input."))


# ---------------------------------------------------------------------------
# View Records
# ---------------------------------------------------------------------------
elif page == "📋 View Records":
    hero("Browse every ticket stored in the database.")
    data = api_request("GET", "/tickets") or {}
    tickets = data.get("tickets", [])

    if not tickets:
        empty_state("No tickets yet — add your first one from the Add Record page.")
    else:
        col1, col2 = st.columns([3, 1])
        with col1:
            query = st.text_input("🔍 Search tickets", placeholder="Name, issue, date or status")
        with col2:
            status_filter = st.selectbox("Filter by status", ["All"] + STATUSES)

        filtered = [
            t for t in tickets
            if (status_filter == "All" or t["status"] == status_filter)
            and (not query or query.lower() in " ".join(str(v) for v in t.values()).lower())
        ]

        st.markdown(
            '<div class="section-title">📋 Tickets '
            f'({len(filtered)} of {len(tickets)})</div>',
            unsafe_allow_html=True,
        )
        if filtered:
            df = pd.DataFrame(filtered)
            st.dataframe(
                df,
                hide_index=True,
                width="stretch",
                column_config={
                    "ticket_id": st.column_config.NumberColumn("ticket_id", width=90),
                    "raised_by": st.column_config.TextColumn("raised_by", width=130),
                    "issue_type": st.column_config.TextColumn("issue_type", width=150),
                    "raised_date": st.column_config.TextColumn("raised_date", width=125),
                    "status": st.column_config.TextColumn("status", width=95),
                },
            )
            st.download_button(
                "⬇️ Download CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="tickets.csv",
                mime="text/csv",
            )
        else:
            empty_state("No tickets match your search or filter.")


# ---------------------------------------------------------------------------
# Manage Tickets (CRUD through the API)
# ---------------------------------------------------------------------------
elif page == "✏️ Manage Tickets":
    hero("Update or remove an existing ticket.")
    data = api_request("GET", "/tickets") or {}
    tickets = data.get("tickets", [])

    if not tickets:
        empty_state("No tickets to manage yet.")
    else:
        options = {
            f"#{t['ticket_id']} · {t['raised_by']} · {t['issue_type']}": t
            for t in tickets
        }
        choice = st.selectbox("Choose a ticket", list(options))
        ticket = options[choice]
        ticket_id = ticket["ticket_id"]

        st.markdown('<div class="section-title">✏️ Edit ticket</div>', unsafe_allow_html=True)
        with st.container(border=True):
            with st.form("edit_ticket_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_name = st.text_input(
                        "Raised By", value=ticket["raised_by"], key=f"name_{ticket_id}"
                    )
                    new_issue = st.text_input(
                        "Issue Type", value=ticket["issue_type"], key=f"issue_{ticket_id}"
                    )
                with col2:
                    new_date = st.date_input(
                        "Raised Date",
                        value=date.fromisoformat(ticket["raised_date"]),
                        key=f"date_{ticket_id}",
                    )
                    new_status = st.selectbox(
                        "Status", STATUSES,
                        index=STATUSES.index(ticket["status"]),
                        key=f"status_{ticket_id}",
                    )
                update = st.form_submit_button("💾 Save changes", type="primary")

            if update:
                if not new_name.strip() or not new_issue.strip():
                    st.error("Raised By and Issue Type must not be empty.")
                else:
                    result = api_request(
                        "PUT",
                        f"/tickets/{ticket_id}",
                        {
                            "raised_by": new_name.strip(),
                            "issue_type": new_issue.strip(),
                            "raised_date": new_date.isoformat(),
                            "status": new_status,
                        },
                    )
                    if result and result.get("success"):
                        st.toast("Ticket updated!")
                        st.success(result["message"])
                    elif result:
                        st.error(result.get("error", "Could not update ticket."))

        st.markdown('<div class="section-title">🗑️ Delete ticket</div>', unsafe_allow_html=True)
        with st.container(border=True):
            confirm = st.checkbox("Yes, I want to delete this ticket", key=f"del_{ticket_id}")
            if st.button("Delete ticket", type="primary", disabled=not confirm):
                result = api_request("DELETE", f"/tickets/{ticket_id}")
                if result and result.get("success"):
                    st.toast("Ticket deleted!")
                    st.success(result["message"])
                elif result:
                    st.error(result.get("error", "Could not delete ticket."))


# ---------------------------------------------------------------------------
# Feature 3 - Total Tickets Raised
# ---------------------------------------------------------------------------
elif page == "🔢 Total Tickets Raised":
    hero("A live count of every ticket in the database.")
    data = api_request("GET", "/stats/total") or {}
    st.metric("Total Tickets Raised", data.get("total_tickets", 0))
    st.caption("Calculated from the tickets table in helpdesk.db — not hardcoded.")


# ---------------------------------------------------------------------------
# Feature 4 - Most Common Issue Type
# ---------------------------------------------------------------------------
elif page == "🔥 Most Common Issue Type":
    hero("Which issue does the IT team see most often?")
    common = api_request("GET", "/stats/most-common-issue") or {}
    distribution = api_request("GET", "/stats/issue-distribution") or {}
    issue, count = common.get("issue_type"), common.get("count", 0)

    st.metric("Most Common Issue Type", issue or "—")
    if issue:
        st.write(f"**{issue}** appears in **{count}** ticket(s).")
    else:
        empty_state("No tickets yet, so there is no common issue type.")

    rows = distribution.get("distribution", [])
    if rows:
        st.markdown('<div class="section-title">All issue types</div>', unsafe_allow_html=True)
        dist_df = pd.DataFrame(rows).rename(
            columns={"issue_type": "Issue Type", "count": "Tickets"}
        ).set_index("Issue Type")
        st.bar_chart(dist_df, color="#8b5cf6", height=280)
    st.caption("Calculated from the tickets table in helpdesk.db — not hardcoded.")


# ---------------------------------------------------------------------------
# Feature 5 - Status-wise Summary
# ---------------------------------------------------------------------------
elif page == "📈 Status-wise Summary":
    hero("Where do things stand right now?")
    data = api_request("GET", "/stats/status-summary") or {}
    summary = data.get("summary", {})

    col1, col2, col3 = st.columns(3)
    col1.metric("🟦 Open", summary.get("Open", 0))
    col2.metric("🟨 Assigned", summary.get("Assigned", 0))
    col3.metric("🟩 Closed", summary.get("Closed", 0))

    total = sum(summary.values())
    st.markdown('<div class="section-title">Distribution</div>', unsafe_allow_html=True)
    left, right = st.columns([2, 1])
    with left:
        status_df = pd.DataFrame(
            {"Status": STATUSES,
             "Tickets": [summary.get(s, 0) for s in STATUSES]}
        ).set_index("Status")
        st.bar_chart(status_df, color="#10b981", height=280)
    with right:
        donut(summary, total)
    st.caption("Calculated from the tickets table in helpdesk.db — not hardcoded.")


footer()
