import os
from datetime import date

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("LEAVE_API_URL", "http://127.0.0.1:8000").rstrip("/")
LEAVE_TYPES = {"Sick Leave": 1, "Casual Leave": 2, "Earned Leave": 3, "Unpaid Leave": 4}
LEAVE_TYPE_NAMES = {value: key for key, value in LEAVE_TYPES.items()}

WARM_CSS = """
<style>
:root { --ink:#352c2a; --muted:#786965; --terracotta:#b85c3f; --line:#ead9cd; }
.stApp { background:radial-gradient(circle at 85% 8%,rgba(239,174,122,.22),transparent 28%),linear-gradient(145deg,#fffaf2 0%,#f8eee4 58%,#f4e3d7 100%); color:var(--ink); }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stMainBlockContainer"] { max-width:1180px; padding-top:2.2rem; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#56372f 0%,#724838 100%); border-right:1px solid rgba(255,255,255,.12); }
[data-testid="stSidebar"] * { color:#fff8ef; }
[data-testid="stSidebar"] input { color:#352c2a !important; -webkit-text-fill-color:#352c2a !important; }
[data-testid="stSidebar"] [data-testid="stNumberInput"] button { color:#6f4a3d; }
[data-testid="stSidebar"] [role="radiogroup"] label { background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.12); border-radius:10px; padding:.45rem .7rem; margin-bottom:.3rem; }
h1,h2,h3 { color:var(--ink); letter-spacing:-.025em; }
.hero { padding:2rem 2.2rem; margin-bottom:1.25rem; border-radius:24px; background:linear-gradient(125deg,#673f32 0%,#a85a40 60%,#d1845e 100%); color:#fffaf2; box-shadow:0 18px 50px rgba(90,52,39,.18); }
.hero-kicker { font-size:.75rem; font-weight:700; letter-spacing:.13em; text-transform:uppercase; opacity:.75; }
.hero h1 { color:#fffaf2; margin:.35rem 0 .45rem; font-size:clamp(2rem,4vw,3.3rem); }
.hero p { margin:0; max-width:650px; color:#ffeadd; font-size:1.05rem; }
.section-card,[data-testid="stForm"] { background:rgba(255,252,247,.9); border:1px solid var(--line); border-radius:18px; padding:1.1rem 1.25rem; box-shadow:0 8px 28px rgba(82,54,43,.07); }
.section-card { margin:.75rem 0 1rem; }
.section-title { font-size:1.05rem; font-weight:750; color:var(--ink); }
.section-copy { color:var(--muted); font-size:.88rem; margin-top:.15rem; }
.request-card { background:#fffaf4; border:1px solid var(--line); border-left:4px solid #cf7a55; border-radius:14px; padding:1rem 1.1rem; margin:.8rem 0 .45rem; }
.request-card strong { color:#583b32; } .request-meta { color:var(--muted); font-size:.88rem; line-height:1.7; }
.stButton>button,[data-testid="stFormSubmitButton"] button { border-radius:11px; border:1px solid #a95238; background:#b85c3f; color:white; font-weight:700; min-height:2.6rem; transition:all .18s ease; }
.stButton>button:hover,[data-testid="stFormSubmitButton"] button:hover { border-color:#8f422d; background:#9f4c34; color:white; transform:translateY(-1px); box-shadow:0 8px 18px rgba(132,67,46,.2); }
[data-testid="stMetric"] { background:rgba(255,250,244,.9); border:1px solid var(--line); border-radius:15px; padding:.85rem 1rem; box-shadow:0 6px 20px rgba(82,54,43,.05); }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
div[data-baseweb="select"]>div,[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea,[data-testid="stDateInput"] input { background:#fffdf9; border-color:#dec8ba; }
hr { border-color:var(--line); }
@media (max-width:640px) { [data-testid="stMainBlockContainer"] { padding-top:1rem; } .hero { padding:1.4rem; border-radius:18px; } }
</style>
"""

st.set_page_config(page_title="Leave Management", page_icon="🌿", layout="wide")
st.markdown(WARM_CSS, unsafe_allow_html=True)
st.markdown('<div class="hero"><div class="hero-kicker">People & time away</div><h1>Leave, made simple.</h1><p>Request time off, follow its progress, and help your team plan with clarity.</p></div>', unsafe_allow_html=True)


def api_request(method: str, path: str, **kwargs):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=5, **kwargs)
        response.raise_for_status()
        return response
    except requests.ConnectionError:
        st.error("The leave service is unavailable. Start the API and try again.")
    except requests.Timeout:
        st.error("The leave service took too long to respond. Please try again.")
    except requests.HTTPError as exc:
        detail = "The request could not be completed."
        try:
            detail = exc.response.json().get("detail", detail)
        except ValueError:
            pass
        st.error(detail)
    return None


def api_json(path: str, params: dict | None = None):
    response = api_request("GET", path, params=params)
    return response.json() if response is not None else None


def section(title: str, copy: str):
    st.markdown(f'<div class="section-card"><div class="section-title">{title}</div><div class="section-copy">{copy}</div></div>', unsafe_allow_html=True)


def leave_frame(records: list[dict]) -> pd.DataFrame:
    frame = pd.DataFrame(records)
    if "leave_type_id" in frame:
        frame["leave_type_id"] = frame["leave_type_id"].map(LEAVE_TYPE_NAMES).fillna("Other")
    columns = ["id", "start_date", "end_date", "leave_type_id", "reason", "status", "approved_by", "created_at"]
    frame = frame[[column for column in columns if column in frame.columns]]
    return frame.rename(columns={"id":"Request", "start_date":"Start", "end_date":"End", "leave_type_id":"Leave type", "reason":"Reason", "status":"Status", "approved_by":"Reviewed by", "created_at":"Requested at"})


with st.sidebar:
    st.title("🌿 Willow")
    st.caption("Leave management workspace")
    st.divider()
    role = st.radio("Choose your workspace", ("Employee", "Manager"))
    user_id = st.number_input("Employee ID" if role == "Employee" else "Manager employee ID", min_value=1, step=1, value=1)
    st.divider()
    st.caption("Demo mode · ID-based access")

if role == "Employee":
    st.subheader("Your time away")
    section("New leave request", "Share the dates and a little context for your manager.")
    with st.form("apply_leave_form", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            leave_type = st.selectbox("Leave type", list(LEAVE_TYPES))
            start_dt = st.date_input("Start date", value=date.today())
        with right:
            end_dt = st.date_input("End date", value=date.today())
            reason = st.text_area("Reason", placeholder="Add a short note…", height=105)
        submitted = st.form_submit_button("Send request", use_container_width=True)
    if submitted:
        if start_dt > end_dt:
            st.error("The end date must be on or after the start date.")
        elif not reason.strip():
            st.warning("Please add a reason before sending your request.")
        else:
            response = api_request("POST", "/leaves", json={"employee_id":int(user_id), "leave_type_id":LEAVE_TYPES[leave_type], "start_date":str(start_dt), "end_date":str(end_dt), "reason":reason.strip()})
            if response is not None:
                st.success("Request sent — it is now waiting for review.")
    section("Request history", "A clear view of your previous and current requests.")
    leaves = api_json("/leaves", {"employee_id": int(user_id)})
    if leaves == []:
        st.info("No requests yet. Your first one will appear here.")
    elif leaves:
        st.dataframe(leave_frame(leaves), use_container_width=True, hide_index=True)
else:
    st.subheader("Team overview")
    all_leaves = api_json("/leaves")
    if all_leaves is not None:
        counts = {"Total requests":len(all_leaves), "Waiting":sum(x.get("status") == "pending" for x in all_leaves), "Approved":sum(x.get("status") == "approved" for x in all_leaves), "Declined":sum(x.get("status") == "rejected" for x in all_leaves)}
        for column, (label, value) in zip(st.columns(4), counts.items()):
            column.metric(label, value)
    section("Pending approvals", "Review requests that need your attention.")
    pending = api_json("/leaves", {"status_filter": "pending"})
    if pending == []:
        st.success("Nothing waiting — your queue is clear.")
    elif pending:
        for leave in pending:
            st.markdown(f'<div class="request-card"><strong>Request #{leave["id"]}</strong> · Employee {leave["employee_id"]}<div class="request-meta">{leave["start_date"]} → {leave["end_date"]}<br>{leave.get("reason") or "No reason provided"}</div></div>', unsafe_allow_html=True)
            approve, reject, _ = st.columns([1, 1, 3])
            if approve.button("Approve", key=f'approve_{leave["id"]}', use_container_width=True):
                if api_request("PUT", f'/leaves/{leave["id"]}', json={"status":"approved", "approved_by":int(user_id)}):
                    st.rerun()
            if reject.button("Decline", key=f'reject_{leave["id"]}', use_container_width=True):
                if api_request("PUT", f'/leaves/{leave["id"]}', json={"status":"rejected", "approved_by":int(user_id)}):
                    st.rerun()
    section("Employee history", "Select a teammate to understand their time-away pattern.")
    employees = api_json("/employees")
    if employees == []:
        st.info("No employees are available yet.")
    elif employees:
        options = {f'{employee["name"]} · {employee["position"]}': employee["id"] for employee in employees}
        selected = st.selectbox("Employee", options)
        history = api_json("/leaves", {"employee_id": options[selected]})
        if history == []:
            st.info("This employee has no leave history.")
        elif history:
            st.dataframe(leave_frame(history), use_container_width=True, hide_index=True)
