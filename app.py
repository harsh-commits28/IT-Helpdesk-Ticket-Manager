"""
app.py
======
Streamlit frontend for the IT Helpdesk Ticket Manager.

This module is presentation-only. It never touches SQLite directly: every
record and statistic is read from the Flask REST API (api.py) over HTTP.

The interface is organised as a small internal product:

    Dashboard  ->  live KPIs, status and issue analytics, recent tickets
    Tickets    ->  searchable / filterable "All Tickets" record view
    New ticket ->  focused create form

Navigation uses Streamlit buttons that update URL query parameters. This
keeps dashboard metrics able to deep-link into a filtered ticket list while
staying fully native (Streamlit intercepts plain HTML anchors).
"""

import html
import threading
import time
from datetime import date

import requests
import streamlit as st

from api import app as flask_app

API_BASE = "http://127.0.0.1:5000"
STATUSES = ["Open", "Assigned", "Closed"]
STUDENT = "HARSH VARDHAN CHAUHAN"
USN = "1BY25CS123"

st.set_page_config(
    page_title="IT Helpdesk",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Design system - neutral, enterprise, single accent colour
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
:root{
  --bg:#f5f7fa; --surface:#ffffff; --line:#e4e8ee; --ink:#101828;
  --muted:#667085; --accent:#1d4ed8; --accent-soft:#eef2ff;
  --open:#2563eb; --assigned:#b45309; --closed:#047857;
}
*{box-sizing:border-box;}
.stApp{background:var(--bg);}
.block-container{padding:0 2.4rem 3rem!important;max-width:1440px;}
[data-testid="stSidebar"],[data-testid="stToolbar"]{display:none!important;}
[data-testid="stHeader"]{height:0!important;min-height:0!important;background:transparent!important;}
h1,h2,h3{color:var(--ink);margin:0;}

/* brand bar */
.topbar{
  display:flex;align-items:center;gap:.7rem;
  background:#101828;padding:.8rem 1.4rem;margin:0 -2.4rem 1rem;
  border-bottom:1px solid #1d2939;
}
.brand{display:flex;align-items:center;gap:.7rem;}
.brand .logo{
  display:grid;place-items:center;width:30px;height:30px;border-radius:7px;
  background:#2563eb;color:#fff;font-size:.72rem;font-weight:800;
}
.brand-name{color:#fff;font-weight:700;letter-spacing:.06em;font-size:.9rem;}
.brand-name small{display:block;color:#98a2b3;font-size:.68rem;font-weight:500;letter-spacing:0;margin-top:1px}
.brand-meta{margin-left:auto;color:#98a2b3;font-size:.72rem;}

/* buttons as navigation / chips */
div.stButton > button{
  border-radius:8px;font-weight:700;font-size:.82rem;
  border:1px solid var(--line);background:#fff;color:var(--ink);
  padding:.45rem .7rem;
}
div.stButton > button:hover{border-color:#b9c6d8;background:#f8fafc;}
div.stButton > button[kind="primary"]{
  background:var(--accent);border-color:var(--accent);color:#fff;
}
div.stButton > button[kind="primary"]:hover{background:#1d4ed8;border-color:#1d4ed8;}

/* page heading */
.pagehead{display:flex;align-items:flex-end;justify-content:space-between;gap:1rem;margin:.6rem 0 1.3rem;}
.eyebrow{color:var(--accent);font-size:.7rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin-bottom:.35rem;}
.pagehead h1{font-size:1.85rem;letter-spacing:-.02em;}
.pagehead p{color:var(--muted);font-size:.92rem;margin:.35rem 0 0;}
.asof{color:var(--muted);font-size:.75rem;white-space:nowrap;}
.asof b{color:var(--ink);}

/* kpi cards */
.kpi-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:.9rem;margin-bottom:1.4rem;}
@media(max-width:1150px){.kpi-grid{grid-template-columns:repeat(3,minmax(0,1fr));}}
@media(max-width:780px){.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
.kpi{
  background:var(--surface);border:1px solid var(--line);border-radius:12px;
  padding:1rem 1.1rem .8rem;min-height:158px;
  box-shadow:0 1px 2px rgba(16,24,40,.04);
}
.kpi .label{color:var(--muted);font-size:.7rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;}
.kpi .value{font-size:2.1rem;font-weight:700;letter-spacing:-.03em;margin:.4rem 0 .25rem;color:var(--ink);}
.kpi .value.small{font-size:1.25rem;line-height:1.3;}
.kpi .sub{color:var(--muted);font-size:.75rem;margin-bottom:.55rem;}
.kpi.accent-open{border-top:3px solid var(--open);}
.kpi.accent-assigned{border-top:3px solid var(--assigned);}
.kpi.accent-closed{border-top:3px solid var(--closed);}
.kpi.accent-total{border-top:3px solid var(--accent);}
.kpi.accent-issue{border-top:3px solid #7c3aed;}

/* panels */
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:1.1rem 1.25rem;box-shadow:0 1px 2px rgba(16,24,40,.04);height:100%;}
.panel-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:1rem;}
.panel-head h2{font-size:.95rem;font-weight:700;}
.panel-head span{color:var(--muted);font-size:.75rem;}
.status-body{display:flex;align-items:center;gap:1.5rem;flex-wrap:wrap;}
.donut{width:150px;height:150px;border-radius:50%;display:grid;place-items:center;flex:none;}
.donut-hole{width:104px;height:104px;background:#fff;border-radius:50%;display:grid;place-items:center;text-align:center;box-shadow:inset 0 0 0 1px var(--line);}
.donut-value{font-size:1.8rem;font-weight:700;color:var(--ink);line-height:1;}
.donut-label{font-size:.65rem;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;}
.status-list{flex:1;min-width:180px;}
.status-row{display:flex;align-items:center;gap:.6rem;padding:.42rem .1rem;border-bottom:1px solid #f0f2f5;color:var(--ink);font-size:.85rem;}
.status-row:last-child{border-bottom:0;}
.status-row b{margin-left:auto;font-size:.95rem;}
.dot{width:9px;height:9px;border-radius:50%;flex:none;}
.dot.open{background:var(--open);} .dot.assigned{background:var(--assigned);} .dot.closed{background:var(--closed);}
.issue-row{display:block;padding:.42rem .15rem;border-radius:6px;}
.issue-top{display:flex;justify-content:space-between;font-size:.82rem;margin-bottom:.35rem;color:var(--ink);}
.issue-top b{font-size:.8rem;}
.bar{height:6px;background:#eef1f5;border-radius:99px;overflow:hidden;}
.fill{height:100%;background:var(--accent);border-radius:99px;}
.issue-row:nth-child(1) .fill{background:#2563eb;}
.issue-row:nth-child(2) .fill{background:#6366f1;}
.issue-row:nth-child(3) .fill{background:#818cf8;}
.quick-label{color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;font-weight:700;margin:.9rem 0 .45rem;}

/* tables */
.table-wrap{overflow-x:auto;}
.tickets-table{width:100%;border-collapse:collapse;font-size:.84rem;min-width:620px;}
.tickets-table th{text-align:left;color:var(--muted);font-size:.68rem;text-transform:uppercase;letter-spacing:.08em;padding:.6rem .7rem;border-bottom:1px solid var(--line);}
.tickets-table td{padding:.65rem .7rem;border-bottom:1px solid #f0f2f5;white-space:nowrap;}
.tickets-table tr:last-child td{border-bottom:0;}
.tickets-table tbody tr:hover{background:#f8fafc;}
.tid{font-variant-numeric:tabular-nums;color:var(--accent);font-weight:700;}
.chip{display:inline-block;padding:.2rem .55rem;border-radius:99px;font-size:.72rem;font-weight:700;}
.chip.open{background:#eff4ff;color:#1d4ed8;}
.chip.assigned{background:#fef4e6;color:#b45309;}
.chip.closed{background:#e9f7ef;color:#047857;}

.result-line{color:var(--muted);font-size:.8rem;margin:.4rem 0 .7rem;}
.result-line b{color:var(--ink);}
.empty{background:var(--surface);border:1px dashed #cbd5e1;border-radius:12px;padding:2.4rem;text-align:center;}
.empty h3{font-size:1.05rem;margin-bottom:.4rem;}
.empty p{color:var(--muted);font-size:.88rem;margin:0 0 1rem;}
.footnote{color:#98a2b3;font-size:.72rem;text-align:center;margin-top:2rem;border-top:1px solid var(--line);padding-top:1rem;}
.stMarkdown a.anchor-link,.stMarkdown h1 a,.stMarkdown h2 a{display:none!important;}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:10px;padding:.7rem 1rem;}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# API plumbing (unchanged behaviour)
# ---------------------------------------------------------------------------
def _health():
    try:
        return requests.get(f"{API_BASE}/health", timeout=1).status_code == 200
    except requests.RequestException:
        return False


def _run_api():
    flask_app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


def ensure_api_running():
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
    try:
        if method == "GET":
            response = requests.get(f"{API_BASE}{path}", timeout=5)
        elif method == "POST":
            response = requests.post(f"{API_BASE}{path}", json=payload, timeout=5)
        elif method == "PUT":
            response = requests.put(f"{API_BASE}{path}", json=payload, timeout=5)
        else:
            response = requests.delete(f"{API_BASE}{path}", timeout=5)
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the API: {exc}")
        return None


ensure_api_running()


# ---------------------------------------------------------------------------
# Navigation and presentation helpers
# ---------------------------------------------------------------------------
def goto(target, status=None, issue=None):
    """Native navigation: update query params; Streamlit reruns after the click."""
    st.query_params.clear()
    st.query_params["view"] = target
    if status:
        st.query_params["status"] = status
    if issue:
        st.query_params["issue"] = issue


def load_data():
    tickets = api_request("GET", "/tickets") or {}
    summary = api_request("GET", "/stats/status-summary") or {}
    common = api_request("GET", "/stats/most-common-issue") or {}
    distribution = api_request("GET", "/stats/issue-distribution") or {}
    rows = tickets.get("tickets", [])
    return {
        "tickets": rows,
        "summary": summary.get("summary", {}),
        "total": len(rows),
        "issue": common.get("issue_type"),
        "issue_count": common.get("count", 0),
        "distribution": distribution.get("distribution", []),
    }


def brand_bar():
    st.markdown(
        '<div class="topbar">'
        '<div class="brand"><span class="logo">IT</span>'
        '<span class="brand-name">IT HELPDESK<small>Campus Support Desk</small></span></div>'
        f'<span class="brand-meta">{STUDENT} · {USN}</span></div>',
        unsafe_allow_html=True,
    )


def nav_bar(view):
    a, b, c, d = st.columns([1, 1, 1, 1.4])
    with a:
        st.button(
            ("• Dashboard" if view == "dashboard" else "Dashboard"),
            on_click=goto, args=("dashboard",),
            use_container_width=True, key="nav_dashboard",
        )
    with b:
        st.button(
            ("• Tickets" if view == "tickets" else "Tickets"),
            on_click=goto, args=("tickets",),
            use_container_width=True, key="nav_tickets",
        )
    with c:
        st.button(
            ("• Create" if view == "create" else "Create"),
            on_click=goto, args=("create",),
            use_container_width=True, key="nav_create",
        )
    with d:
        st.button(
            "+ New ticket", on_click=goto, args=("create",),
            use_container_width=True, type="primary", key="nav_new",
        )


def page_head(eyebrow, title, subtitle, asof=""):
    st.markdown(
        f'<div class="pagehead"><div>'
        f'<div class="eyebrow">{html.escape(eyebrow)}</div>'
        f"<h1>{html.escape(title)}</h1>"
        f"<p>{html.escape(subtitle)}</p></div>"
        f'<div class="asof">{asof}</div></div>',
        unsafe_allow_html=True,
    )


def footnote():
    st.markdown(
        f'<div class="footnote">IT Helpdesk · {STUDENT} · {USN} · '
        "1BCSK307 – AI Assisted Software Development</div>",
        unsafe_allow_html=True,
    )


def show_flash():
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def donut_html(summary, total):
    if total:
        a = summary.get("Open", 0) / total * 100
        b = summary.get("Assigned", 0) / total * 100
        gradient = (
            f"conic-gradient(var(--open) 0 {a}%, "
            f"var(--assigned) {a}% {a + b}%, "
            f"var(--closed) {a + b}% 100%)"
        )
    else:
        gradient = "conic-gradient(#e4e8ee 0 100%)"
    return (
        f'<div class="donut" style="background:{gradient}">'
        '<div class="donut-hole"><div>'
        f'<div class="donut-value">{total}</div>'
        '<div class="donut-label">Tickets</div>'
        "</div></div></div>"
    )


def status_legend(summary):
    return "".join(
        f'<div class="status-row"><span class="dot {s.lower()}"></span>'
        f"<span>{s}</span><b>{summary.get(s, 0)}</b></div>"
        for s in STATUSES
    )


def issue_bars(distribution):
    rows = distribution[:6]
    max_count = max((d["count"] for d in rows), default=1) or 1
    return "".join(
        '<div class="issue-row">'
        f'<div class="issue-top"><span>{html.escape(d["issue_type"])}</span>'
        f"<b>{d['count']}</b></div>"
        f'<div class="bar"><div class="fill" style="width:{d["count"] / max_count * 100:.0f}%"></div></div>'
        "</div>"
        for d in rows
    )


def ticket_table_html(rows):
    if not rows:
        return (
            '<div class="empty"><h3>No tickets found</h3>'
            "<p>Try changing your search or filters.</p></div>"
        )
    head = (
        "<thead><tr><th>Ticket</th><th>Raised By</th><th>Issue Type</th>"
        "<th>Raised Date</th><th>Status</th></tr></thead>"
    )
    body = "".join(
        "<tr>"
        f'<td class="tid">#{r["ticket_id"]}</td>'
        f"<td>{html.escape(str(r['raised_by']))}</td>"
        f"<td>{html.escape(str(r['issue_type']))}</td>"
        f"<td>{html.escape(str(r['raised_date']))}</td>"
        f'<td><span class="chip {str(r["status"]).lower()}">{html.escape(str(r["status"]))}</span></td>'
        "</tr>"
        for r in rows
    )
    return (
        '<div class="table-wrap"><table class="tickets-table">'
        f"{head}<tbody>{body}</tbody></table></div>"
    )


# ---------------------------------------------------------------------------
# Routing
# ---------------------------------------------------------------------------
params = st.query_params
view = params.get("view", "dashboard")
if view not in ("dashboard", "tickets", "create"):
    view = "dashboard"

data = load_data()
tickets = data["tickets"]
summary = data["summary"]
total = data["total"]

brand_bar()
nav_bar(view)
show_flash()


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
if view == "dashboard":
    page_head(
        "Overview", "IT Helpdesk",
        "Track, manage and resolve campus IT support requests.",
        f"<b>{total}</b> tickets in <b>helpdesk.db</b>",
    )

    if total == 0:
        st.markdown(
            '<div class="empty"><h3>No tickets yet</h3>'
            "<p>Create your first helpdesk ticket to start tracking support requests.</p></div>",
            unsafe_allow_html=True,
        )
        st.button("+ Create Ticket", on_click=goto, args=("create",), type="primary")
    else:
        kpis = [
            ("accent-total", "Total Tickets", total, "", "All recorded requests", "View all", "dashboard_tickets", ("tickets", None, None)),
            ("accent-open", "Open", summary.get("Open", 0), "", "Awaiting action", "View open", "kpi_open", ("tickets", "Open", None)),
            ("accent-assigned", "Assigned", summary.get("Assigned", 0), "", "In progress", "View assigned", "kpi_assigned", ("tickets", "Assigned", None)),
            ("accent-closed", "Closed", summary.get("Closed", 0), "", "Resolved requests", "View closed", "kpi_closed", ("tickets", "Closed", None)),
            ("accent-issue", "Top Issue", data["issue"] or "—", "small" if data["issue"] else "", f"{data['issue_count']} ticket(s)", "View tickets", "kpi_issue", ("tickets", None, data["issue"])),
        ]
        cols = st.columns(5)
        for col, (accent, label, value, value_cls, sub, action, key, args) in zip(cols, kpis):
            with col:
                st.markdown(
                    f'<div class="kpi {accent}">'
                    f'<div class="label">{html.escape(label)}</div>'
                    f'<div class="value {value_cls}">{html.escape(str(value))}</div>'
                    f'<div class="sub">{html.escape(str(sub))}</div></div>',
                    unsafe_allow_html=True,
                )
                st.button(
                    f"{action} →", on_click=goto, args=args,
                    use_container_width=True, key=key,
                )

        left, right = st.columns([1, 1], gap="medium")
        with left:
            st.markdown(
                '<div class="panel"><div class="panel-head">'
                "<h2>Ticket Status</h2><span>Live distribution</span></div>"
                '<div class="status-body">'
                f"{donut_html(summary, total)}"
                f'<div class="status-list">{status_legend(summary)}</div>'
                "</div></div>",
                unsafe_allow_html=True,
            )
            st.markdown('<div class="quick-label">Filter tickets</div>', unsafe_allow_html=True)
            fcols = st.columns(3)
            for col, s in zip(fcols, STATUSES):
                with col:
                    st.button(
                        f"{s} ({summary.get(s, 0)})",
                        on_click=goto, args=("tickets", s),
                        use_container_width=True, key=f"quick_{s}",
                    )
        with right:
            st.markdown(
                '<div class="panel"><div class="panel-head">'
                "<h2>Common Issues</h2><span>By ticket volume</span></div>"
                f"{issue_bars(data['distribution'])}</div>",
                unsafe_allow_html=True,
            )
            if data["issue"]:
                st.button(
                    f"View {data['issue']} tickets →",
                    on_click=goto, args=("tickets", None, data["issue"]),
                    use_container_width=True, key="quick_issue",
                )

        st.markdown(
            '<div class="panel" style="margin-top:1rem">'
            '<div class="panel-head"><h2>Recent Tickets</h2>'
            "<span>Newest first</span></div>"
            f"{ticket_table_html(list(reversed(tickets))[:6])}</div>",
            unsafe_allow_html=True,
        )
        st.button(
            "View all tickets →", on_click=goto, args=("tickets",),
            key="view_all_dashboard",
        )


# ---------------------------------------------------------------------------
# Tickets (the "View Records" requirement, presented as All Tickets)
# ---------------------------------------------------------------------------
elif view == "tickets":
    page_head(
        "Ticket Management", "All Tickets",
        "Search and filter the complete helpdesk queue.",
        f"<b>{total}</b> total tickets",
    )

    status_param = params.get("status", "All")
    if status_param not in STATUSES:
        status_param = "All"

    filters = ["All"] + STATUSES
    fcols = st.columns(4)
    for col, s in zip(fcols, filters):
        with col:
            label = s if s == "All" else f"{s} ({summary.get(s, 0)})"
            st.button(
                label,
                on_click=goto,
                args=("tickets", None if s == "All" else s),
                use_container_width=True,
                key=f"filter_{s}",
                type="primary" if status_param == s else "secondary",
            )

    search_col, issue_col = st.columns([2, 1])
    with search_col:
        query = st.text_input("Search tickets", placeholder="Ticket ID, name, issue or date", key="ticket_search")
    with issue_col:
        issue_options = ["All issues"] + [d["issue_type"] for d in data["distribution"]]
        initial_issue = params.get("issue")
        issue_index = issue_options.index(initial_issue) if initial_issue in issue_options else 0
        selected_issue = st.selectbox(
            "Issue type", issue_options, index=issue_index, key=f"issue_filter_{initial_issue}"
        )

    q = query.strip().lower()
    filtered = [
        t for t in tickets
        if (status_param == "All" or t["status"] == status_param)
        and (selected_issue == "All issues" or t["issue_type"] == selected_issue)
        and (not q or q in " ".join(str(v) for v in t.values()).lower())
    ]

    st.markdown(
        f'<div class="result-line">Showing <b>{len(filtered)}</b> of <b>{total}</b> tickets</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="panel">{ticket_table_html(filtered)}</div>',
        unsafe_allow_html=True,
    )

    if filtered:
        import pandas as pd
        st.download_button(
            "Download CSV",
            data=pd.DataFrame(filtered).to_csv(index=False).encode("utf-8"),
            file_name="tickets.csv",
            mime="text/csv",
        )

    with st.expander("Manage a ticket — edit or delete", expanded=False):
        if not tickets:
            st.info("No tickets to manage yet.")
        else:
            options = {
                f"#{t['ticket_id']} · {t['raised_by']} · {t['issue_type']}": t
                for t in tickets
            }
            choice = st.selectbox("Choose a ticket", list(options))
            ticket = options[choice]
            tid = ticket["ticket_id"]
            c1, c2 = st.columns(2)
            with st.form("edit_ticket_form"):
                with c1:
                    new_name = st.text_input("Raised By", value=ticket["raised_by"], key=f"name_{tid}")
                    new_issue = st.text_input("Issue Type", value=ticket["issue_type"], key=f"issue_{tid}")
                with c2:
                    new_date = st.date_input(
                        "Raised Date", value=date.fromisoformat(ticket["raised_date"]), key=f"date_{tid}"
                    )
                    new_status = st.selectbox(
                        "Status", STATUSES, index=STATUSES.index(ticket["status"]), key=f"status_{tid}"
                    )
                if st.form_submit_button("Save changes", type="primary"):
                    if not new_name.strip() or not new_issue.strip():
                        st.error("Raised By and Issue Type must not be empty.")
                    else:
                        result = api_request(
                            "PUT", f"/tickets/{tid}",
                            {
                                "raised_by": new_name.strip(),
                                "issue_type": new_issue.strip(),
                                "raised_date": new_date.isoformat(),
                                "status": new_status,
                            },
                        )
                        if result and result.get("success"):
                            st.session_state["flash"] = result["message"]
                            st.rerun()
                        elif result:
                            st.error(result.get("error", "Could not update ticket."))

            confirm = st.checkbox("Confirm deletion of this ticket", key=f"del_{tid}")
            if st.button("Delete ticket", disabled=not confirm):
                result = api_request("DELETE", f"/tickets/{tid}")
                if result and result.get("success"):
                    st.session_state["flash"] = result["message"]
                    st.rerun()
                elif result:
                    st.error(result.get("error", "Could not delete ticket."))


# ---------------------------------------------------------------------------
# Create ticket
# ---------------------------------------------------------------------------
elif view == "create":
    page_head("New Request", "Create Ticket", "Log a campus IT support request.")

    form_col, info_col = st.columns([2, 1], gap="medium")
    with form_col:
        with st.container(border=True):
            with st.form("create_ticket_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    raised_by = st.text_input("Raised By", placeholder="Full name")
                    issue_type = st.text_input("Issue Type", placeholder="e.g. Wi-Fi issue")
                with c2:
                    raised_date = st.date_input("Raised Date", value=date.today())
                    status = st.selectbox("Status", STATUSES)
                submitted = st.form_submit_button("Create ticket", type="primary")

            if submitted:
                if not raised_by.strip():
                    st.error("Raised By must not be empty.")
                elif not issue_type.strip():
                    st.error("Issue Type must not be empty.")
                else:
                    result = api_request(
                        "POST", "/tickets",
                        {
                            "raised_by": raised_by.strip(),
                            "issue_type": issue_type.strip(),
                            "raised_date": raised_date.isoformat(),
                            "status": status,
                        },
                    )
                    if result and result.get("success"):
                        tid = result["ticket"]["ticket_id"]
                        st.session_state["flash"] = f"Ticket #{tid} created successfully."
                        st.query_params.clear()
                        st.query_params["view"] = "tickets"
                        st.rerun()
                    elif result:
                        st.error(result.get("error", "Invalid input."))

    with info_col:
        st.markdown(
            '<div class="panel"><div class="panel-head"><h2>Before you submit</h2></div>'
            '<div class="status-list">'
            '<div class="status-row"><span>Use the requester’s full name in <b>Raised By</b>.</span></div>'
            '<div class="status-row"><span>Be specific about the issue, e.g. <b>Wi-Fi issue</b>.</span></div>'
            '<div class="status-row"><span><b>Open</b> – new request awaiting action.</span></div>'
            '<div class="status-row"><span><b>Assigned</b> – handed to the IT team.</span></div>'
            '<div class="status-row"><span><b>Closed</b> – resolved request.</span></div>'
            "</div></div>",
            unsafe_allow_html=True,
        )

footnote()
