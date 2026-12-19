"""
app.py
======
Streamlit frontend for the IT Helpdesk Ticket Manager.

Presentation only: every ticket and statistic is fetched from the Flask REST
API (api.py) over HTTP. No direct database access lives in this module.

The interface is a small internal product with three screens:

    Dashboard  ->  live queue overview, KPIs, analytics, recent tickets
    Tickets    ->  searchable / filterable "All Tickets" record view
    New ticket ->  focused create form

Navigation and deep-links use native Streamlit buttons that update URL query
parameters (Streamlit intercepts plain HTML anchors).
"""

import html
import threading
import time
from datetime import date
from urllib.parse import quote

import pandas as pd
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
# Design system - dark, restrained, single accent colour
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
:root{
  --bg:#0a101c; --surface:#111b2c; --surface2:#162339; --line:#22314a;
  --ink:#e8eef8; --muted:#90a1b9; --accent:#5b8cff; --accent-soft:#1a2b4a;
  --open:#5b8cff; --assigned:#e3a13a; --closed:#3ecf8e;
}
*{box-sizing:border-box;}
@keyframes riseIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes livePulse{0%,100%{box-shadow:0 0 0 0 rgba(62,207,142,.45)}50%{box-shadow:0 0 0 6px rgba(62,207,142,0)}}
.kpi,.panel,.snap-card,.queuestrip{animation:riseIn .5s cubic-bezier(.2,.7,.3,1) both;}
.kpi{transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease;}
.kpi:hover{transform:perspective(900px) rotateX(2deg) rotateY(-2deg) translateY(-4px);box-shadow:0 16px 30px rgba(0,0,0,.35);border-color:#3c5276;}
.snap-card{transition:transform .2s ease,box-shadow .2s ease;}
.snap-card:hover{transform:perspective(900px) rotateX(1.5deg) translateY(-3px);box-shadow:0 14px 26px rgba(0,0,0,.3);}
.livedot{animation:livePulse 2.2s ease-out infinite;}
.stApp{background:var(--bg);color:var(--ink);}
.block-container{padding:0 2.4rem 3rem!important;max-width:1460px;}
[data-testid="stSidebar"],[data-testid="stToolbar"]{display:none!important;}
[data-testid="stHeader"]{height:0!important;min-height:0!important;background:transparent!important;}
h1,h2,h3{color:var(--ink)!important;margin:0;}
.stMarkdown a.anchor-link,.stMarkdown h1 a,.stMarkdown h2 a{display:none!important;}

/* buttons */
div.stButton>button,div.stDownloadButton>button{
  border-radius:8px;border:1px solid var(--line);background:var(--surface2);
  color:var(--ink);font-weight:700;font-size:.82rem;padding:.45rem .75rem;
}
div.stButton>button:hover,div.stDownloadButton>button:hover{
  border-color:#3c5276;background:#1c2b44;
}
div.stButton>button[kind="primary"],div.stDownloadButton>button[kind="primary"]{
  background:var(--accent);border-color:var(--accent);color:#fff;
}
div.stButton>button[kind="primary"]:hover{background:#4479f0;border-color:#4479f0;}
div.stTextInput>div>div>input,div.stSelectbox>div>div{
  background:var(--surface2)!important;color:var(--ink)!important;
  border-color:var(--line)!important;border-radius:8px!important;
}
[data-testid="stExpander"]{background:var(--surface)!important;border:1px solid var(--line)!important;border-radius:10px!important;}

/* brand bar */
.brandbar{
  display:flex;align-items:center;gap:12px;
  background:#0c1524;padding:13px 18px;margin:0 -2.4rem 18px;
  border-bottom:1px solid var(--line);
}
.brandmark{
  display:grid;place-items:center;width:32px;height:32px;border-radius:8px;
  background:var(--accent);color:#fff;font-size:.72rem;font-weight:800;letter-spacing:.02em;
}
.brandname{font-size:.92rem;font-weight:800;letter-spacing:.09em;color:var(--ink);}
.brandname small{display:block;color:var(--muted);font-size:.68rem;font-weight:500;letter-spacing:0;margin-top:2px;}
.brandmeta{margin-left:auto;display:flex;align-items:center;gap:12px;color:var(--muted);font-size:.73rem;}
.livepill{
  display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:99px;
  background:rgba(62,207,142,.1);border:1px solid rgba(62,207,142,.28);
  color:#7ee0b1;font-size:.68rem;font-weight:800;letter-spacing:.08em;
}
.livedot{width:6px;height:6px;border-radius:50%;background:#3ecf8e;}

/* live operations strip */
.opsbanner{
  display:flex;align-items:center;gap:10px;flex-wrap:wrap;
  margin:0 -2.4rem 0;padding:9px 2.4rem;
  background:linear-gradient(90deg,rgba(91,140,255,.14),rgba(91,140,255,.03));
  border-bottom:1px solid rgba(91,140,255,.22);
  color:#bcd0f5;font-size:.75rem;letter-spacing:.02em;
}
.opsbanner b{color:#fff;}
.opsbanner .sep{color:#5f7699;}

/* snapshot mini lists */
.snap-card{border-radius:12px;padding:16px 18px 14px;border:1px solid var(--line);height:100%;}
.snap-card.open{
  background:linear-gradient(135deg,rgba(91,140,255,.13),var(--surface) 62%);
  border-top:3px solid var(--open);
}
.snap-card.closed{
  background:linear-gradient(135deg,rgba(62,207,142,.11),var(--surface) 62%);
  border-top:3px solid var(--closed);
}
.snap-head{display:flex;align-items:center;gap:12px;margin-bottom:14px;}
.snap-icon{width:38px;height:38px;border-radius:10px;display:grid;place-items:center;font-size:1.05rem;background:rgba(91,140,255,.18);}
.snap-card.closed .snap-icon{background:rgba(62,207,142,.16);}
.snap-title{font-size:.98rem;font-weight:750;color:var(--ink);}
.snap-sub{font-size:.72rem;color:var(--muted);margin-top:2px;}
.snap-count{margin-left:auto;text-align:right;font-size:1.7rem;font-weight:750;line-height:1;color:var(--open);}
.snap-card.closed .snap-count{color:var(--closed);}
.snap-count span{display:block;font-size:.63rem;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.09em;margin-top:5px;}
.snapshot-row{margin-bottom:7px;}
.snapshot-row div.stButton>button{
  text-align:left;white-space:normal;font-size:.79rem;
  background:var(--surface2);border-color:var(--line);padding:.55rem .75rem;
  border-left:3px solid var(--open);
}
div.stElementContainer:has(.snap-card.closed) ~ div.stElementContainer div.stButton>button{border-left-color:var(--closed);}
.snapshot-row div.stButton>button:hover{border-color:var(--accent);background:#1b2b45;}

/* hero */
.hero{
  display:flex;align-items:flex-end;justify-content:space-between;gap:2rem;
  margin:6px 0 22px;
}
.eyebrow{color:var(--accent);font-size:.7rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;margin-bottom:8px;}
.hero h1{font-size:2.05rem;letter-spacing:-.03em;}
.hero p{color:var(--muted);font-size:.95rem;margin:8px 0 0;}
.hero-stamp{text-align:right;color:var(--muted);font-size:.74rem;line-height:1.7;white-space:nowrap;}
.hero-stamp b{color:var(--ink);}

/* queue strip */
.queuestrip{
  display:flex;align-items:center;gap:0;flex-wrap:wrap;
  background:var(--surface);border:1px solid var(--line);border-radius:10px;
  margin-bottom:18px;overflow:hidden;
}
.qitem{padding:12px 18px;border-right:1px solid var(--line);flex:1;min-width:170px;}
.qitem:last-child{border-right:0;}
.qitem .k{color:var(--muted);font-size:.68rem;text-transform:uppercase;letter-spacing:.1em;font-weight:700;}
.qitem .v{color:var(--ink);font-size:1.05rem;font-weight:700;margin-top:4px;}
.qitem .v.accent{color:var(--accent);}

/* kpi cards */
.kpi-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-bottom:18px;}
@media(max-width:1150px){.kpi-grid{grid-template-columns:repeat(3,minmax(0,1fr));}}
@media(max-width:780px){.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
.kpi{
  background:var(--surface);border:1px solid var(--line);border-top:3px solid var(--accent);
  border-radius:11px;padding:15px 16px 13px;min-height:142px;
}
.kpi.total{border-top-color:var(--accent);}
.kpi.open{border-top-color:var(--open);}
.kpi.assigned{border-top-color:var(--assigned);}
.kpi.closed{border-top-color:var(--closed);}
.kpi.issue{border-top-color:#a78bfa;}
.kpi-label{color:var(--muted);font-size:.69rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;}
.kpi-value{font-size:2.15rem;font-weight:750;letter-spacing:-.03em;margin:8px 0 2px;color:var(--ink);line-height:1.1;}
.kpi-value.small{font-size:1.2rem;letter-spacing:-.01em;}
.kpi-sub{color:var(--muted);font-size:.75rem;min-height:18px;}

/* panels */
.panel{background:var(--surface);border:1px solid var(--line);border-radius:11px;padding:16px 18px;height:100%;}
.panel-head{display:flex;align-items:center;justify-content:space-between;gap:1rem;margin-bottom:14px;}
.panel-head h2{font-size:1rem;font-weight:750;}
.panel-head span{color:var(--muted);font-size:.73rem;}
.status-body{display:flex;align-items:center;gap:22px;flex-wrap:wrap;}
.donut{width:148px;height:148px;border-radius:50%;display:grid;place-items:center;flex:none;}
.donut-hole{width:104px;height:104px;background:var(--surface);border-radius:50%;display:grid;place-items:center;text-align:center;box-shadow:inset 0 0 0 1px var(--line);}
.donut-value{font-size:1.9rem;font-weight:750;color:var(--ink);line-height:1;}
.donut-label{font-size:.64rem;color:var(--muted);text-transform:uppercase;letter-spacing:.09em;}
.status-list{flex:1;min-width:170px;}
.status-row{display:flex;align-items:center;gap:9px;padding:8px 2px;border-bottom:1px solid #1c2a41;color:var(--ink);font-size:.85rem;}
.status-row:last-child{border-bottom:0;}
.status-row b{margin-left:auto;font-size:.95rem;}
.dot{width:8px;height:8px;border-radius:50%;flex:none;display:inline-block;}
.dot.open{background:var(--open);}.dot.assigned{background:var(--assigned);}.dot.closed{background:var(--closed);}
.stackbar{display:flex;height:7px;border-radius:99px;overflow:hidden;background:#1b2940;margin-top:12px;}
.stackbar span{display:block;height:100%;}
.issue-row{padding:7px 2px;}
.issue-top{display:flex;justify-content:space-between;gap:1rem;font-size:.82rem;margin-bottom:6px;}
.issue-top b{font-variant-numeric:tabular-nums;}
.issue-top .top-label{color:var(--accent);font-size:.62rem;font-weight:800;letter-spacing:.08em;margin-left:8px;}
.bar{height:6px;background:#1b2940;border-radius:99px;overflow:hidden;}
.fill{height:100%;background:var(--accent);border-radius:99px;}
.quick-label{color:var(--muted);font-size:.7rem;text-transform:uppercase;letter-spacing:.11em;font-weight:800;margin:14px 0 7px;}

/* tables */
.table-wrap{overflow-x:auto;}
.tickets-table{width:100%;border-collapse:collapse;font-size:.84rem;min-width:620px;}
.tickets-table th{text-align:left;color:var(--muted);font-size:.67rem;text-transform:uppercase;letter-spacing:.09em;padding:10px 12px;border-bottom:1px solid var(--line);}
.tickets-table td{padding:11px 12px;border-bottom:1px solid #1b2940;white-space:nowrap;}
.tickets-table tbody tr:hover{background:#16233a;}
.tickets-table tr:last-child td{border-bottom:0;}
.tid{font-variant-numeric:tabular-nums;color:var(--accent);font-weight:750;}
.chip{display:inline-block;padding:3px 9px;border-radius:99px;font-size:.71rem;font-weight:750;}
.chip.open{background:rgba(91,140,255,.14);color:#9bb8ff;}
.chip.assigned{background:rgba(227,161,58,.14);color:#f0bd70;}
.chip.closed{background:rgba(62,207,142,.14);color:#79dfae;}
.result-line{color:var(--muted);font-size:.8rem;margin:2px 0 10px;}
.result-line b{color:var(--ink);}
.empty{background:var(--surface);border:1px dashed var(--line);border-radius:11px;padding:34px;text-align:center;color:var(--muted);}
.empty h3{color:var(--ink);margin-bottom:6px;}
.footnote{color:#6f819c;font-size:.72rem;text-align:center;margin-top:28px;border-top:1px solid var(--line);padding-top:14px;}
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
        st.error(f"Could not reach the helpdesk service: {exc}")
        return None


ensure_api_running()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def goto(target, status=None, issue=None):
    st.query_params.clear()
    st.query_params["view"] = target
    if status:
        st.query_params["status"] = status
    if issue:
        st.query_params["issue"] = issue


def open_ticket(ticket_id, status):
    """Deep-link from a snapshot card into the matching filtered ticket."""
    st.query_params.clear()
    st.query_params["view"] = "tickets"
    st.query_params["status"] = status
    st.query_params["q"] = str(ticket_id)


def apply_global_search():
    """Top-bar search jumps to the ticket list with the term pre-applied."""
    term = st.session_state.get("global_search", "").strip()
    if not term:
        return
    st.query_params.clear()
    st.query_params["view"] = "tickets"
    st.query_params["q"] = term


def ops_banner(summary, total, all_tickets):
    """Compact live operations strip (the helpdesk equivalent of a promo bar)."""
    oldest = min(
        (t["raised_date"] for t in all_tickets if t["status"] == "Open"),
        default="—",
    )
    st.markdown(
        '<div class="opsbanner">'
        '<span class="livepill"><span class="livedot"></span>LIVE QUEUE</span>'
        f'<span><b>{summary.get("Open", 0)}</b> open</span><span class="sep">·</span>'
        f'<span><b>{summary.get("Assigned", 0)}</b> assigned</span><span class="sep">·</span>'
        f'<span><b>{summary.get("Closed", 0)}</b> closed</span><span class="sep">·</span>'
        f'<span>oldest open <b>{html.escape(str(oldest))}</b></span>'
        f'<span style="margin-left:auto">tracking <b>{total}</b> tickets</span>'
        "</div>",
        unsafe_allow_html=True,
    )


def snapshot_cards(all_tickets):
    """Two visually distinct, clickable queue snapshots driven by real records."""
    open_all = [t for t in all_tickets if t["status"] == "Open"]
    closed_all = [t for t in all_tickets if t["status"] == "Closed"]
    opened = sorted(open_all, key=lambda t: (t["raised_date"], t["ticket_id"]))[:3]
    closed = sorted(closed_all, key=lambda t: (t["raised_date"], t["ticket_id"]),
                    reverse=True)[:3]
    oldest = min((t["raised_date"] for t in open_all), default=None)
    age = (date.today() - date.fromisoformat(oldest)).days if oldest else 0

    cards = [
        (open_all, opened, "open", "◷", "Open queue",
         f"Oldest first · waiting {age} days", "open tickets"),
        (closed_all, closed, "closed", "✓", "Recently closed",
         "Latest resolved requests", "closed tickets"),
    ]

    snap_left, snap_right = st.columns([1, 1], gap="medium")
    for column, (group, rows, kind, icon, title, sub, count_label) in zip(
        [snap_left, snap_right], cards
    ):
        with column:
            st.markdown(
                f'<div class="snap-card {kind}">'
                f'<div class="snap-head"><span class="snap-icon">{icon}</span>'
                f'<div><div class="snap-title">{title}</div>'
                f'<div class="snap-sub">{html.escape(sub)}</div></div>'
                f'<div class="snap-count">{len(group)}'
                f"<span>{html.escape(count_label)}</span></div></div></div>",
                unsafe_allow_html=True,
            )
            if not rows:
                st.caption("No tickets in this view yet.")
                continue
            for ticket in rows:
                label = (
                    f"#{ticket['ticket_id']}  ·  {ticket['raised_by']}  ·  "
                    f"{ticket['issue_type']}"
                )
                st.button(
                    label,
                    on_click=open_ticket,
                    args=(ticket["ticket_id"], ticket["status"]),
                    use_container_width=True,
                    key=f"snapshot_{kind}_{ticket['ticket_id']}",
                )
                st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)


def href(target, status=None, issue=None):
    parts = [f"view={target}"]
    if status:
        parts.append(f"status={quote(str(status))}")
    if issue:
        parts.append(f"issue={quote(str(issue))}")
    return "?" + "&".join(parts)


def load_data():
    tickets = api_request("GET", "/tickets") or {}
    summary = api_request("GET", "/stats/status-summary") or {}
    common = api_request("GET", "/stats/most-common-issue") or {}
    distribution = api_request("GET", "/stats/issue-distribution") or {}
    rows = tickets.get("tickets", [])
    return {
        "tickets": rows,
        "summary": summary.get("summary", {s: 0 for s in STATUSES}),
        "total": len(rows),
        "issue": common.get("issue_type"),
        "issue_count": common.get("count", 0),
        "distribution": distribution.get("distribution", []),
    }


def brand_bar():
    st.markdown(
        '<div class="brandbar">'
        '<span class="brandmark">IT</span>'
        '<span class="brandname">IT HELPDESK<small>Campus Support Desk</small></span>'
        '<span class="brandmeta">'
        f'<span class="livepill"><span class="livedot"></span>LIVE DATA</span>'
        f'<span>{STUDENT} · {USN}</span></span></div>',
        unsafe_allow_html=True,
    )


def nav_bar(view):
    nav_area, search_area = st.columns([4.2, 1.8])
    with nav_area:
        a, b, c, d = st.columns([1.1, 1.1, 1, 1.5])
        with a:
            st.button("Dashboard", on_click=goto, args=("dashboard",),
                      type="primary" if view == "dashboard" else "secondary",
                      use_container_width=True, key="nav_dash")
        with b:
            st.button("Tickets", on_click=goto, args=("tickets",),
                      type="primary" if view == "tickets" else "secondary",
                      use_container_width=True, key="nav_tickets")
        with c:
            st.button("Analytics", on_click=goto, args=("analytics",),
                      type="primary" if view == "analytics" else "secondary",
                      use_container_width=True, key="nav_analytics")
        with d:
            st.button("+ New ticket", on_click=goto, args=("create",),
                      type="primary", use_container_width=True, key="nav_new")
    with search_area:
        st.text_input("Search tickets", placeholder="Search all tickets…",
                      key="global_search", on_change=apply_global_search,
                      label_visibility="collapsed")


def page_head(eyebrow, title, subtitle, stamp="", actions=None):
    st.markdown(
        f'<div class="hero"><div><div class="eyebrow">{html.escape(eyebrow)}</div>'
        f"<h1>{html.escape(title)}</h1>"
        f"<p>{html.escape(subtitle)}</p></div>"
        f'<div class="hero-stamp">{stamp}</div></div>',
        unsafe_allow_html=True,
    )
    if actions:
        first, second, spacer = st.columns([1, 1, 3])
        with first:
            label, target, status, primary = actions[0]
            st.button(label, on_click=goto, args=(target, status),
                      type="primary" if primary else "secondary",
                      use_container_width=True, key=f"hero_{target}_primary")
        with second:
            label, target, status, primary = actions[1]
            st.button(label, on_click=goto, args=(target, status),
                      type="primary" if primary else "secondary",
                      use_container_width=True, key=f"hero_{target}_secondary")
        st.write("")


def show_flash():
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def queue_strip(tickets, summary):
    open_tickets = [t for t in tickets if t["status"] == "Open"]
    oldest = min((t["raised_date"] for t in open_tickets), default="—")
    closed = summary.get("Closed", 0)
    rate = f"{closed / len(tickets) * 100:.0f}%" if tickets else "—"
    items = [
        ("Open queue", f"{summary.get('Open', 0)} tickets", "accent"),
        ("Oldest open ticket", str(oldest), ""),
        ("Resolution rate", rate, ""),
        ("Total in system", f"{len(tickets)} tickets", ""),
    ]
    parts = "".join(
        f'<div class="qitem"><div class="k">{html.escape(k)}</div>'
        f'<div class="v {cls}">{html.escape(str(v))}</div></div>'
        for k, v, cls in items
    )
    st.markdown(f'<div class="queuestrip">{parts}</div>', unsafe_allow_html=True)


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
        gradient = "conic-gradient(#22314a 0 100%)"
    return (
        f'<div class="donut" style="background:{gradient}">'
        '<div class="donut-hole"><div>'
        f'<div class="donut-value">{total}</div>'
        '<div class="donut-label">Tickets</div></div></div></div>'
    )


def status_legend(summary, total):
    rows = "".join(
        f'<div class="status-row"><span class="dot {s.lower()}"></span>'
        f"<span>{s}</span><b>{summary.get(s, 0)}</b></div>"
        for s in STATUSES
    )
    bar = ""
    if total:
        spans = "".join(
            f'<span style="width:{summary.get(s, 0) / total * 100:.2f}%;'
            f'background:var(--{s.lower()})"></span>'
            for s in STATUSES
        )
        bar = f'<div class="stackbar">{spans}</div>'
    return rows + bar


def issue_bars(distribution):
    rows = distribution[:6]
    max_count = max((d["count"] for d in rows), default=1) or 1
    return "".join(
        '<div class="issue-row">'
        f'<div class="issue-top"><span>{html.escape(d["issue_type"])}'
        + ('<span class="top-label">TOP</span>' if i == 0 else "")
        + f"</span><b>{d['count']}</b></div>"
        f'<div class="bar"><div class="fill" style="width:{d["count"] / max_count * 100:.0f}%"></div></div>'
        "</div>"
        for i, d in enumerate(rows)
    )


def ticket_table_html(rows):
    if not rows:
        return '<div class="empty"><h3>No tickets found</h3><p>Try adjusting your search or filters.</p></div>'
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


def footnote():
    st.markdown(
        f'<div class="footnote">IT Helpdesk · {STUDENT} · {USN} · '
        "1BCSK307 – AI Assisted Software Development</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Routing / shared data
# ---------------------------------------------------------------------------
params = st.query_params
view = params.get("view", "dashboard")
if view not in ("dashboard", "tickets", "analytics", "create"):
    view = "dashboard"

data = load_data()
tickets = data["tickets"]
summary = data["summary"]
total = data["total"]

ops_banner(data["summary"], total, tickets)
brand_bar()
nav_bar(view)
show_flash()


# ---------------------------------------------------------------------------
# Dashboard landing page
# ---------------------------------------------------------------------------
if view == "dashboard":
    page_head(
        "Overview · Live queue",
        "IT Helpdesk",
        "Track, manage and resolve campus IT support requests.",
        f"<b>{total}</b> tickets in <b>helpdesk.db</b><br>Updated on every interaction",
        actions=[
            ("+ New ticket", "create", None, True),
            ("View open queue", "tickets", "Open", False),
        ],
    )

    if total == 0:
        st.markdown(
            '<div class="empty"><h3>No tickets yet</h3>'
            "<p>Create your first helpdesk ticket to start tracking support requests.</p></div>",
            unsafe_allow_html=True,
        )
        st.button("+ Create Ticket", on_click=goto, args=("create",), type="primary")
    else:
        queue_strip(tickets, summary)

        kpis = [
            ("total", "Total Tickets", total, "", "All recorded requests", "View all", "kpi_total", ("tickets", None, None)),
            ("open", "Open", summary.get("Open", 0), "", "Awaiting action", "View open", "kpi_open", ("tickets", "Open", None)),
            ("assigned", "Assigned", summary.get("Assigned", 0), "", "In progress", "View assigned", "kpi_assigned", ("tickets", "Assigned", None)),
            ("closed", "Closed", summary.get("Closed", 0), "", "Resolved requests", "View closed", "kpi_closed", ("tickets", "Closed", None)),
            ("issue", "Top Issue", data["issue"] or "—", "small" if data["issue"] else "", f"{data['issue_count']} ticket(s)", "View tickets", "kpi_issue", ("tickets", None, data["issue"])),
        ]
        for col, (cls, label, value, value_cls, sub, action, key, args) in zip(st.columns(5), kpis):
            with col:
                st.markdown(
                    f'<div class="kpi {cls}"><div class="kpi-label">{html.escape(label)}</div>'
                    f'<div class="kpi-value {value_cls}">{html.escape(str(value))}</div>'
                    f'<div class="kpi-sub">{html.escape(str(sub))}</div></div>',
                    unsafe_allow_html=True,
                )
                st.button(f"{action} →", on_click=goto, args=args,
                          use_container_width=True, key=key)

        left, right = st.columns([1, 1], gap="medium")
        with left:
            st.markdown(
                '<div class="panel"><div class="panel-head">'
                "<h2>Ticket Status</h2><span>Live distribution</span></div>"
                '<div class="status-body">'
                f"{donut_html(summary, total)}"
                f'<div class="status-list">{status_legend(summary, total)}</div>'
                "</div></div>",
                unsafe_allow_html=True,
            )
            st.markdown('<div class="quick-label">Filter the queue</div>', unsafe_allow_html=True)
            for col, s in zip(st.columns(3), STATUSES):
                with col:
                    st.button(f"{s} ({summary.get(s, 0)})", on_click=goto,
                              args=("tickets", s), use_container_width=True,
                              key=f"quick_{s}")
        with right:
            st.markdown(
                '<div class="panel"><div class="panel-head">'
                "<h2>Common Issues</h2><span>By ticket volume</span></div>"
                f"{issue_bars(data['distribution'])}</div>",
                unsafe_allow_html=True,
            )
            if data["issue"]:
                st.button(f"View {data['issue']} tickets →", on_click=goto,
                          args=("tickets", None, data["issue"]),
                          use_container_width=True, key="quick_issue")

        st.markdown('<div class="quick-label">Queue snapshots</div>', unsafe_allow_html=True)
        snapshot_cards(tickets)

        st.markdown(
            '<div class="panel" style="margin-top:18px">'
            '<div class="panel-head"><h2>Recent Tickets</h2>'
            "<span>Newest first</span></div>"
            f"{ticket_table_html(list(reversed(tickets))[:6])}</div>",
            unsafe_allow_html=True,
        )
        st.button("View all tickets →", on_click=goto, args=("tickets",),
                  key="view_all_dashboard")


# ---------------------------------------------------------------------------
# Tickets - the "View Records" requirement presented as All Tickets
# ---------------------------------------------------------------------------
elif view == "tickets":
    page_head(
        "Ticket management", "All Tickets",
        "Search and filter the complete helpdesk queue.",
        f"<b>{total}</b> total tickets",
    )

    status_param = params.get("status", "All")
    if status_param not in STATUSES:
        status_param = "All"

    for col, s in zip(st.columns(4), ["All"] + STATUSES):
        with col:
            label = s if s == "All" else f"{s} ({summary.get(s, 0)})"
            st.button(label, on_click=goto,
                      args=("tickets", None if s == "All" else s),
                      use_container_width=True,
                      type="primary" if status_param == s else "secondary",
                      key=f"filter_{s}")

    initial_q = params.get("q", "")
    search_col, issue_col = st.columns([2, 1])
    with search_col:
        query = st.text_input("Search tickets", placeholder="Ticket ID, name, issue or date",
                              value=initial_q, key=f"ticket_search_{initial_q}")
    with issue_col:
        issue_options = ["All issues"] + [d["issue_type"] for d in data["distribution"]]
        initial_issue = params.get("issue")
        issue_index = issue_options.index(initial_issue) if initial_issue in issue_options else 0
        selected_issue = st.selectbox("Issue type", issue_options, index=issue_index,
                                      key=f"issue_filter_{initial_issue}")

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
    st.markdown(f'<div class="panel">{ticket_table_html(filtered)}</div>',
                unsafe_allow_html=True)

    if filtered:
        st.download_button(
            "Download CSV",
            data=pd.DataFrame(filtered).to_csv(index=False).encode("utf-8"),
            file_name="tickets.csv", mime="text/csv",
        )

    with st.expander("Manage a ticket — edit or delete", expanded=False):
        if not tickets:
            st.info("No tickets to manage yet.")
        else:
            options = {f"#{t['ticket_id']} · {t['raised_by']} · {t['issue_type']}": t
                       for t in tickets}
            choice = st.selectbox("Choose a ticket", list(options))
            ticket = options[choice]
            tid = ticket["ticket_id"]
            c1, c2 = st.columns(2)
            with st.form("edit_ticket_form"):
                with c1:
                    new_name = st.text_input("Raised By", value=ticket["raised_by"], key=f"name_{tid}")
                    new_issue = st.text_input("Issue Type", value=ticket["issue_type"], key=f"issue_{tid}")
                with c2:
                    new_date = st.date_input("Raised Date", value=date.fromisoformat(ticket["raised_date"]), key=f"date_{tid}")
                    new_status = st.selectbox("Status", STATUSES,
                                              index=STATUSES.index(ticket["status"]), key=f"status_{tid}")
                if st.form_submit_button("Save changes", type="primary"):
                    if not new_name.strip() or not new_issue.strip():
                        st.error("Raised By and Issue Type must not be empty.")
                    else:
                        result = api_request("PUT", f"/tickets/{tid}", {
                            "raised_by": new_name.strip(), "issue_type": new_issue.strip(),
                            "raised_date": new_date.isoformat(), "status": new_status,
                        })
                        if result and result.get("success"):
                            st.session_state["flash"] = result["message"]
                            st.rerun()
                        elif result:
                            st.error(result.get("error", "Could not update ticket."))

            confirm = st.checkbox("Confirm deletion of this ticket", key=f"del_{tid}")
            if st.button("Delete ticket", disabled=not confirm, key=f"delete_{tid}"):
                result = api_request("DELETE", f"/tickets/{tid}")
                if result and result.get("success"):
                    st.session_state["flash"] = result["message"]
                    st.rerun()
                elif result:
                    st.error(result.get("error", "Could not delete ticket."))


# ---------------------------------------------------------------------------
# Analytics - a distinct, data-driven view (instead of a duplicate Create tab)
# ---------------------------------------------------------------------------
elif view == "analytics":
    page_head(
        "Insights", "Analytics",
        "Live ticket intelligence computed from the SQLite database.",
        f"<b>{total}</b> tickets analysed",
    )

    if total == 0:
        st.markdown(
            '<div class="empty"><h3>Nothing to analyse yet</h3>'
            "<p>Create a ticket and its analytics will appear here.</p></div>",
            unsafe_allow_html=True,
        )
        st.button("+ New ticket", on_click=goto, args=("create",), type="primary")
    else:
        analytic_cards = [("total", "Total Tickets", total, "100% of queue")]
        for s in STATUSES:
            pct = summary.get(s, 0) / total * 100
            analytic_cards.append((s.lower(), s, summary.get(s, 0), f"{pct:.0f}% of queue"))
        for col, (cls, label, value, sub) in zip(st.columns(4), analytic_cards):
            with col:
                st.markdown(
                    f'<div class="kpi {cls}"><div class="kpi-label">{html.escape(label)}</div>'
                    f'<div class="kpi-value">{value}</div>'
                    f'<div class="kpi-sub">{html.escape(sub)}</div></div>',
                    unsafe_allow_html=True,
                )

        left, right = st.columns([1, 1], gap="medium")
        with left:
            st.markdown(
                '<div class="panel"><div class="panel-head">'
                "<h2>Status breakdown</h2><span>Live distribution</span></div>"
                '<div class="status-body">'
                f"{donut_html(summary, total)}"
                f'<div class="status-list">{status_legend(summary, total)}</div>'
                "</div></div>",
                unsafe_allow_html=True,
            )
        with right:
            max_count = max((d["count"] for d in data["distribution"]), default=1) or 1
            st.markdown(
                '<div class="panel"><div class="panel-head">'
                "<h2>Issue distribution</h2><span>By volume</span></div>"
                + "".join(
                    '<div class="issue-row">'
                    f'<div class="issue-top"><span>{html.escape(d["issue_type"])}</span>'
                    f'<b>{d["count"]} · {d["count"] / total * 100:.0f}%</b></div>'
                    f'<div class="bar"><div class="fill" style="width:{d["count"] / max_count * 100:.0f}%"></div></div>'
                    "</div>"
                    for d in data["distribution"]
                )
                + "</div>",
                unsafe_allow_html=True,
            )

        by_date = {}
        for t in tickets:
            by_date[t["raised_date"]] = by_date.get(t["raised_date"], 0) + 1
        dates = sorted(by_date.items())[-8:]
        peak = max(by_date.values())
        st.markdown(
            '<div class="panel" style="margin-top:18px">'
            '<div class="panel-head"><h2>Requests by raised date</h2>'
            "<span>Last 8 active dates</span></div>"
            + "".join(
                '<div class="issue-row">'
                f'<div class="issue-top"><span>{html.escape(str(day))}</span>'
                f"<b>{count}</b></div>"
                f'<div class="bar"><div class="fill" style="width:{count / peak * 100:.0f}%"></div></div>'
                "</div>"
                for day, count in dates
            )
            + "</div>",
            unsafe_allow_html=True,
        )
        st.caption("All figures are calculated from the tickets table in helpdesk.db.")


# ---------------------------------------------------------------------------
# Create ticket
# ---------------------------------------------------------------------------
elif view == "create":
    page_head("New request", "Create Ticket", "Log a campus IT support request.")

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
                    result = api_request("POST", "/tickets", {
                        "raised_by": raised_by.strip(),
                        "issue_type": issue_type.strip(),
                        "raised_date": raised_date.isoformat(),
                        "status": status,
                    })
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
