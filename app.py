 import sqlite3
import hashlib
import json
import random
from pathlib import Path
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Smart Food Waste | Sustainably",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB = Path(__file__).with_name("food_waste.db")

# ---------- Modern green / white visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root { --forest:#103d2a; --green:#23834b; --mint:#eaf6ed; --lime:#c8ed9a; --ink:#173326; --muted:#718176; --line:#e2eee5; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
.stApp { background:radial-gradient(ellipse at 82% 0%,#edf8ef 0%,#f8fbf8 38%,#f6faf7 100%); }
[data-testid="stHeader"] { background:rgba(248,251,248,.86); }
.block-container { padding-top:1.5rem; padding-bottom:3rem; max-width:1450px; }
h1,h2,h3 { font-family:'Manrope',sans-serif!important; color:var(--forest)!important; letter-spacing:-.04em; }
h1 { font-weight:800!important; } h2,h3 { font-weight:750!important; }
p,label { color:#52685a; }
[data-testid="stSidebar"] { background:linear-gradient(160deg,#0d3323 0%,#145536 55%,#1d7045 100%); }
[data-testid="stSidebar"] * { color:#f2fbf4!important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:.62rem .72rem; border-radius:12px; margin:.12rem 0; transition:.18s ease; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.13); }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.2); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#d4eadb!important; }
div[data-testid="stMetric"] { background:linear-gradient(145deg,#fff 0%,#f7fcf8 100%); border:1px solid #dfede3; border-radius:20px; padding:19px 20px; box-shadow:0 9px 25px rgba(16,61,42,.055); min-height:112px; }
div[data-testid="stMetricLabel"] { color:#718176; font-weight:700; }
div[data-testid="stMetricValue"] { color:#145536; font-family:'Manrope',sans-serif; font-weight:800; }
div[data-testid="stForm"] { background:#fff; border:1px solid var(--line); border-radius:20px; padding:1.35rem; box-shadow:0 8px 24px rgba(16,61,42,.035); }
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button { background:linear-gradient(100deg,#17683e,#29965a); color:white; border:0; border-radius:12px; padding:.62rem 1.15rem; font-weight:800; box-shadow:0 5px 14px rgba(35,131,75,.17); }
.stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover { background:linear-gradient(100deg,#105332,#21834c); color:white; border:0; transform:translateY(-1px); }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:15px; overflow:hidden; }
[data-baseweb="select"]>div,[data-baseweb="input"]>div,textarea { border-radius:11px!important; }
div[data-testid="stAlert"] { border-radius:14px; }
.hero {
 position:relative; overflow:hidden; min-height:235px; display:flex; align-items:center;
 background:linear-gradient(112deg,#0d3926 0%,#155a38 55%,#25834d 100%);
 border-radius:27px; padding:34px 38px; margin:4px 0 25px;
 box-shadow:0 18px 40px rgba(16,61,42,.14);
}
.hero:after { content:""; position:absolute; width:340px;height:340px;right:-72px;top:-160px;border-radius:50%;border:1px solid rgba(225,255,231,.22);box-shadow:0 0 0 28px rgba(225,255,231,.045),0 0 0 58px rgba(225,255,231,.035),0 0 0 90px rgba(225,255,231,.025); }
.hero-copy { position:relative;z-index:2;max-width:720px; }
.hero h1 { color:#fff!important;font-size:clamp(2rem,3.5vw,3.05rem);line-height:1.08;margin:5px 0 11px; }
.hero p { color:#d9f0df!important;font-size:1.04rem;max-width:650px;margin:0; }
.hero-kicker { color:#c9efa9;text-transform:uppercase;font-size:.72rem;letter-spacing:.18em;font-weight:800; }
.hero-art { position:absolute;right:8%;top:50%;transform:translateY(-50%);width:155px;height:155px;border-radius:50%;background:radial-gradient(circle at 35% 28%,#e1f8c5 0%,#a8dc8b 38%,#4aab68 72%,#1c7144 100%);display:flex;align-items:center;justify-content:center;font-size:4.3rem;box-shadow:0 18px 45px rgba(0,0,0,.16),inset 0 3px 12px rgba(255,255,255,.5);z-index:1; }
.section-kicker { color:#23834b;text-transform:uppercase;letter-spacing:.15em;font-size:.7rem;font-weight:800;margin-bottom:4px; }
.panel { background:rgba(255,255,255,.92);border:1px solid var(--line);border-radius:20px;padding:21px 23px;box-shadow:0 8px 24px rgba(16,61,42,.035); }
.workflow { display:flex;gap:9px;align-items:center;flex-wrap:wrap;margin:13px 0 25px; }
.workflow-step { background:#fff;color:#14532d;border:1px solid #d9ecdf;padding:10px 15px;border-radius:999px;font-weight:800;box-shadow:0 4px 12px rgba(16,61,42,.035); }
.workflow-arrow { color:#69a87c;font-weight:900; }
.small-note { color:#718176;font-size:.88rem; }
div[data-testid="stTabs"] button { font-weight:700; }
@media(max-width:800px){.hero{padding:26px 24px}.hero-art{opacity:.22;right:-22px;width:130px;height:130px}.hero-copy{max-width:100%}}
</style>
""", unsafe_allow_html=True)

# ---------- Database ----------
def get_connection():
    con = sqlite3.connect(DB, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with get_connection() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT NOT NULL,
            meal TEXT NOT NULL,
            prepared REAL NOT NULL,
            served REAL NOT NULL,
            leftovers REAL NOT NULL,
            donated REAL NOT NULL DEFAULT 0,
            compost REAL NOT NULL DEFAULT 0,
            recipient TEXT DEFAULT '',
            status TEXT DEFAULT 'Not listed',
            notes TEXT DEFAULT '',
            demo INTEGER DEFAULT 0
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            sensor_name TEXT NOT NULL,
            reading REAL NOT NULL,
            unit TEXT NOT NULL,
            simulation INTEGER NOT NULL DEFAULT 1
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS blockchain_transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            record_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            quantity REAL NOT NULL,
            recipient TEXT DEFAULT '',
            previous_hash TEXT NOT NULL,
            block_hash TEXT NOT NULL
        )""")
        count = con.execute("SELECT COUNT(*) FROM records").fetchone()[0]
        if count == 0:
            rows = [
                (str(date.today()-timedelta(days=5)), "Breakfast", 48, 42, 6, 4, 2, "Community Kitchen", "Collected", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=4)), "Lunch", 92, 78, 14, 8, 6, "Local NGO", "Collected", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=3)), "Dinner", 76, 69, 7, 0, 7, "", "Not listed", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=2)), "Breakfast", 52, 46, 6, 3, 3, "Community Kitchen", "Collected", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=1)), "Lunch", 105, 91, 14, 10, 4, "Food Recovery Group", "Scheduled", "Illustrative sample", 1),
            ]
            con.executemany("""
                INSERT INTO records
                (record_date,meal,prepared,served,leftovers,donated,compost,recipient,status,notes,demo)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)
            """, rows)

def load_records():
    with get_connection() as con:
        rows = con.execute("SELECT * FROM records ORDER BY record_date DESC, id DESC").fetchall()
    return pd.DataFrame([dict(r) for r in rows])

def add_record(values):
    with get_connection() as con:
        con.execute("""
            INSERT INTO records
            (record_date,meal,prepared,served,leftovers,donated,compost,recipient,status,notes,demo)
            VALUES(?,?,?,?,?,?,?,?,?,?,0)
        """, values)

def update_allocation(record_id, donated, compost, recipient, status):
    with get_connection() as con:
        con.execute("""
            UPDATE records SET donated=?, compost=?, recipient=?, status=? WHERE id=?
        """, (donated, compost, recipient, status, record_id))

def delete_record(record_id):
    with get_connection() as con:
        con.execute("DELETE FROM records WHERE id=?", (record_id,))

def save_sensor_readings(readings):
    """Store generated virtual sensor readings; these are not physical measurements."""
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with get_connection() as con:
        con.executemany(
            "INSERT INTO sensor_readings(created_at,sensor_name,reading,unit,simulation) VALUES(?,?,?,?,1)",
            [(stamp, name, float(value), unit) for name, value, unit in readings],
        )


def load_sensor_readings(limit=100):
    with get_connection() as con:
        rows = con.execute(
            "SELECT * FROM sensor_readings ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return pd.DataFrame([dict(r) for r in rows])


def add_blockchain_transaction(record_id, quantity, recipient, action="Food redistribution"):
    """Append a locally stored hash-linked demonstration record."""
    with get_connection() as con:
        last = con.execute(
            "SELECT block_hash FROM blockchain_transactions ORDER BY id DESC LIMIT 1"
        ).fetchone()
        previous_hash = last[0] if last else "GENESIS"
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        payload = {
            "created_at": created_at,
            "record_id": int(record_id),
            "action": str(action),
            "quantity": round(float(quantity), 3),
            "recipient": str(recipient or ""),
            "previous_hash": previous_hash,
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        block_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        con.execute(
            """INSERT INTO blockchain_transactions
               (created_at,record_id,action,quantity,recipient,previous_hash,block_hash)
               VALUES(?,?,?,?,?,?,?)""",
            (created_at, int(record_id), str(action), float(quantity), str(recipient or ""), previous_hash, block_hash),
        )


def load_blockchain_transactions():
    with get_connection() as con:
        rows = con.execute("SELECT * FROM blockchain_transactions ORDER BY id ASC").fetchall()
    return pd.DataFrame([dict(r) for r in rows])


def verify_blockchain(frame):
    """Check hash links and recompute each locally simulated block hash."""
    previous_hash = "GENESIS"
    for row in frame.to_dict("records"):
        if row["previous_hash"] != previous_hash:
            return False, f"Broken previous-hash link at transaction #{row['id']}"
        payload = {
            "created_at": row["created_at"],
            "record_id": int(row["record_id"]),
            "action": row["action"],
            "quantity": round(float(row["quantity"]), 3),
            "recipient": row["recipient"] or "",
            "previous_hash": row["previous_hash"],
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        expected_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if expected_hash != row["block_hash"]:
            return False, f"Hash mismatch at transaction #{row['id']}"
        previous_hash = row["block_hash"]
    return True, "All stored transaction hashes and links are valid."


def calculate_balance(frame):
    if frame.empty:
        return frame
    out = frame.copy()
    out["unaccounted"] = out["leftovers"] - out["donated"] - out["compost"]
    out["waste_rate_pct"] = (out["leftovers"] / out["prepared"].replace(0, pd.NA) * 100).fillna(0)
    out["flag"] = out.apply(
        lambda r: "Check quantities" if r["unaccounted"] < -0.0001 else
        ("Above 10% of prepared" if r["unaccounted"] > 0.10 * r["prepared"] else "OK"),
        axis=1
    )
    return out

# ---------- Shared UI helpers ----------
def hero(kicker, title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="hero-copy"><div class="hero-kicker">{kicker}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div><div class="hero-art">🌿</div></div>',
        unsafe_allow_html=True
    )

def section(label, title=None):
    st.markdown(f'<div class="section-kicker">{label}</div>', unsafe_allow_html=True)
    if title:
        st.subheader(title)

init_db()
df = load_records()

with st.sidebar:
    st.markdown("## ♻️ GreenPlate")
    st.markdown("<div style=\"background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:10px 12px;margin:4px 0 12px;font-size:.78rem;letter-spacing:.04em\">A smarter way to care for every meal 🌱</div>", unsafe_allow_html=True)
    st.markdown("<p style='font-size:.82rem;margin-top:-12px'>SMART FOOD WASTE SYSTEM</p>", unsafe_allow_html=True)
    st.divider()
    st.markdown("**WORKSPACE**")
    page = st.radio(
        "Navigation",
        ["Dashboard", "Record Meal", "Surplus Redistribution",
         "Compost Tracking", "Surplus Estimate", "IoT Sensor Monitoring",
         "AI Food Prediction", "Blockchain Ledger", "Data & Export", "About"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**PROJECT STATUS**")
    st.markdown("🟢 Prototype interface")
    st.markdown("🗄️ SQLite database")
    st.caption("Demonstration build • Use verified operational data for real decisions.")

if not df.empty and (df["demo"] == 1).any():
    st.info("ℹ️ This database contains illustrative sample records. Replace them with real operational data before using the dashboard for decisions.")

# ---------- Dashboard ----------
if page == "Dashboard":
    hero("SUSTAINABLE KITCHEN OPERATIONS", "Waste less. Nourish more.", "A simple way to measure kitchen surplus, track redistribution and account for organic waste.")
    st.markdown("""
    <div class="workflow">
      <span class="workflow-step">① Estimate surplus</span><span class="workflow-arrow">→</span>
      <span class="workflow-step">② Redistribute safe surplus</span><span class="workflow-arrow">→</span>
      <span class="workflow-step">③ Compost the remainder</span>
    </div>
    """, unsafe_allow_html=True)
    section("LIVE OVERVIEW", "Kitchen performance")
    if df.empty:
        st.warning("No meal records yet. Add a record from the Record Meal page.")
    else:
        bal = calculate_balance(df)
        prepared = float(df["prepared"].sum())
        served = float(df["served"].sum())
        leftovers = float(df["leftovers"].sum())
        donated = float(df["donated"].sum())
        compost = float(df["compost"].sum())
        unaccounted = leftovers - donated - compost
        rate = leftovers / prepared * 100 if prepared else 0

        a, b, c, d = st.columns(4)
        a.metric("🍲 Prepared", f"{prepared:,.1f} kg")
        b.metric("🍽️ Served / consumed", f"{served:,.1f} kg")
        c.metric("♻️ Leftovers", f"{leftovers:,.1f} kg")
        d.metric("🔎 Unaccounted", f"{unaccounted:,.1f} kg")
        e, f, g = st.columns(3)
        e.metric("🤝 Redistributed", f"{donated:,.1f} kg")
        f.metric("🌱 Composted", f"{compost:,.1f} kg")
        g.metric("📊 Leftover rate", f"{rate:.1f}%")

        st.write("")
        left, right = st.columns([1.05, 1])
        with left:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            section("WHERE FOOD GOES", "Food quantity breakdown")
            chart_data = pd.DataFrame({
                "Category": ["Served", "Redistributed", "Composted", "Unaccounted"],
                "Quantity (kg)": [served, donated, compost, unaccounted]
            })
            fig = px.pie(chart_data, names="Category", values="Quantity (kg)", hole=.62,
                         color="Category",
                         color_discrete_map={"Served":"#1f7a4a","Redistributed":"#65b879",
                                             "Composted":"#b8df9c","Unaccounted":"#e7b85c"})
            fig.update_traces(textposition="inside", textinfo="percent+label", marker=dict(line=dict(color="white", width=3)))
            fig.update_layout(showlegend=False, margin=dict(t=8,b=8,l=8,r=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=330)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with right:
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            section("ACCOUNTABILITY", "Mass-balance check")
            st.markdown("**Prepared = Served + Leftovers**")
            st.markdown("**Leftovers = Redistributed + Composted + Unaccounted**")
            st.markdown(f"<h2 style='color:#197344'>{'✓ Balanced' if abs(unaccounted) < .0001 else 'Review required'}</h2>", unsafe_allow_html=True)
            st.caption("Every kilogram should be accounted for. Negative unaccounted values or values above 10% of prepared food are flagged.")
            st.markdown('</div>', unsafe_allow_html=True)
            st.write("")
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            section("QUICK INSIGHT", "Leftover rate")
            st.markdown(f"<div style='font-size:2.4rem;font-weight:800;color:#197344'>{rate:.1f}%</div>", unsafe_allow_html=True)
            st.progress(min(max(rate / 100, 0.0), 1.0))
            st.caption("Share of prepared food recorded as leftovers.")
            st.markdown('</div>', unsafe_allow_html=True)

        st.write("")
        section("RECORD REVIEW", "Recent meal records")
        st.dataframe(bal[["record_date", "meal", "prepared", "served", "leftovers", "donated", "compost", "unaccounted", "flag"]],
                     use_container_width=True, hide_index=True)
        if (bal["flag"] != "OK").any():
            st.warning("Some records need attention. Check negative unaccounted quantities or unaccounted amounts above 10% of prepared food.")

# ---------- Record Meal ----------
elif page == "Record Meal":
    hero("DATA CAPTURE", "Record a meal", "Capture what was prepared, served and left over. Accurate records make better planning possible.")
    with st.form("meal_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        record_date = col1.date_input("Meal date", value=date.today())
        meal = col2.selectbox("Meal type", ["Breakfast", "Lunch", "Dinner", "Snacks"])
        col3, col4, col5 = st.columns(3)
        prepared = col3.number_input("Prepared (kg)", min_value=0.1, step=0.5)
        served = col4.number_input("Served / consumed (kg)", min_value=0.0, step=0.5)
        leftovers = col5.number_input("Leftovers (kg)", min_value=0.0, step=0.5)
        notes = st.text_area("Notes (optional)", placeholder="Add a short note about the meal...")
        submitted = st.form_submit_button("＋ Save meal record", type="primary", use_container_width=True)
        if submitted:
            if served + leftovers > prepared + 0.0001:
                st.error("Served + leftovers cannot be greater than prepared quantity.")
            elif served + leftovers < prepared - 0.0001:
                st.error("Please account for the full prepared quantity: served + leftovers must equal prepared.")
            else:
                add_record((str(record_date), meal, prepared, served, leftovers, 0, 0, "", "Not listed", notes))
                st.success("Meal record saved.")
                st.rerun()
    section("RECORD HISTORY", "Existing meal records")
    if not df.empty:
        st.dataframe(df[["id", "record_date", "meal", "prepared", "served", "leftovers", "notes"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No records yet.")

# ---------- Redistribution ----------
elif page == "Surplus Redistribution":
    hero("FOOD RECOVERY", "Redistribute surplus", "Record suitable surplus food that is being coordinated for redistribution.")
    st.warning("Only list food that has been handled safely and is suitable for redistribution under your institution's food-safety procedures.")
    if df.empty:
        st.info("Add meal records first.")
    else:
        choices = df[df["leftovers"] > 0]
        if choices.empty:
            st.info("No surplus records are available.")
        else:
            labels = {f'#{int(r.id)} · {r.record_date} · {r.meal} · {r.leftovers:g} kg': int(r.id) for r in choices.itertuples()}
            selected = st.selectbox("Choose meal record", list(labels.keys()))
            rid = labels[selected]
            row = df[df["id"] == rid].iloc[0]
            with st.form("redistribution_form"):
                st.markdown(f"**Available leftovers: {row['leftovers']:.1f} kg**")
                donated = st.number_input("Quantity redistributed (kg)", min_value=0.0, max_value=float(row["leftovers"]), value=float(row["donated"]), step=0.5)
                compost = st.number_input("Quantity composted (kg)", min_value=0.0, max_value=float(row["leftovers"]), value=float(row["compost"]), step=0.5)
                recipient = st.text_input("Recipient / organization", value=str(row["recipient"] or ""))
                statuses = ["Not listed", "Listed", "Scheduled", "Collected", "Cancelled"]
                status = st.selectbox("Status", statuses, index=statuses.index(row["status"]) if row["status"] in statuses else 0)
                safe = st.checkbox("I confirm handling and redistribution follow the institution's food-safety process.")
                saved = st.form_submit_button("Save allocation", type="primary", use_container_width=True)
                if saved:
                    if donated + compost > float(row["leftovers"]) + 0.0001:
                        st.error("Redistributed + composted quantity cannot exceed leftovers.")
                    elif donated > 0 and not safe:
                        st.error("Confirm the food-safety process before saving redistributed food.")
                    else:
                        update_allocation(rid, donated, compost, recipient, status)
                        if donated > 0:
                            add_blockchain_transaction(rid, donated, recipient)
                        st.success("Allocation updated. Donation transaction added to the local hash ledger when quantity was greater than zero.")
                        st.rerun()
        section("TRACKING", "Redistribution records")
        st.dataframe(df[["id", "record_date", "meal", "leftovers", "donated", "recipient", "status"]],
                     use_container_width=True, hide_index=True)

# ---------- Compost ----------
elif page == "Compost Tracking":
    hero("ORGANIC RECOVERY", "Compost tracking", "Keep a clear record of organic leftovers allocated for composting.")
    if df.empty:
        st.info("Add meal records first.")
    else:
        compost_df = df[df["compost"] > 0][["id", "record_date", "meal", "compost", "notes"]]
        st.metric("🌱 Total composted", f"{df['compost'].sum():.1f} kg")
        if compost_df.empty:
            st.info("No compost allocations recorded yet. Use Surplus Redistribution to allocate leftover quantity to compost.")
        else:
            st.dataframe(compost_df, use_container_width=True, hide_index=True)

# ---------- Estimate ----------
elif page == "Surplus Estimate":
    hero("PLANNING SUPPORT", "Surplus estimate", "Use past meal records as a simple reference when planning future food preparation.")
    st.caption("A simple historical average is used as a planning reference. It is not a guarantee or an automated decision.")
    if df.empty:
        st.info("Add meal records to build an estimate.")
    else:
        meal_choice = st.selectbox("Select meal type", sorted(df["meal"].dropna().unique()))
        history = df[df["meal"] == meal_choice].sort_values("record_date")
        if history.empty:
            st.info("Not enough history for this meal type.")
        else:
            avg_left = float(history["leftovers"].mean())
            std_left = float(history["leftovers"].std()) if len(history) > 1 else 0.0
            st.metric(f"Average leftovers · {meal_choice}", f"{avg_left:.1f} kg")
            st.markdown(f'<div class="panel"><div class="section-kicker">HISTORICAL REFERENCE RANGE</div><h2>{max(0, avg_left - std_left):.1f} – {avg_left + std_left:.1f} kg</h2><p class="small-note">Average ± one standard deviation. This is descriptive history, not a validated forecast.</p></div>', unsafe_allow_html=True)
            plot = history[["record_date", "leftovers"]].copy()
            fig = px.line(plot, x="record_date", y="leftovers", markers=True, title=f"Historical leftovers — {meal_choice}")
            fig.update_traces(line=dict(color="#23834b", width=3), marker=dict(size=9, color="#23834b"))
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white", margin=dict(t=50,b=10,l=10,r=10))
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Based on {len(history)} recorded meal(s). More consistent historical records improve usefulness.")

# ---------- Data and export ----------
elif page == "Data & Export":
    hero("DATA CONTROL", "Data & export", "Review your records and download a copy for reporting and analysis.")
    if df.empty:
        st.info("No records available to export.")
    else:
        st.download_button("⬇ Download records as CSV", df.to_csv(index=False).encode("utf-8"),
                           "food_waste_records.csv", "text/csv")
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.write("")
        section("DATA MANAGEMENT", "Delete a record")
        record_ids = df["id"].astype(int).tolist()
        rid = st.selectbox("Record ID to delete", record_ids)
        confirm = st.checkbox("I understand this permanently deletes the selected record.")
        if st.button("Delete selected record", disabled=not confirm):
            delete_record(int(rid))
            st.success("Record deleted.")
            st.rerun()

# ---------- Virtual IoT sensor monitoring ----------
elif page == "IoT Sensor Monitoring":
    hero("VIRTUAL IOT LAB", "IoT sensor monitoring", "Explore simulated kitchen sensors without connecting physical hardware.")
    st.warning("Simulation only: readings below are generated by software. They are not measurements from real sensors or food-safety instruments.")
    latest = df.iloc[0] if not df.empty else None
    base_prepared = float(latest["prepared"]) if latest is not None else 80.0
    base_leftovers = float(latest["leftovers"]) if latest is not None else 10.0
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    section("VIRTUAL DEVICE CONTROL", "Generate a new sensor reading")
    st.write("Generate a simulated set of readings for a smart kitchen weighing station, bin-level sensor and storage-temperature sensor.")
    if st.button("⚡ Generate simulated sensor readings", type="primary", use_container_width=True):
        readings = [
            ("Prepared-food scale", max(0.0, random.gauss(base_prepared, max(1.0, base_prepared * 0.04))), "kg"),
            ("Leftover-food scale", max(0.0, random.gauss(base_leftovers, max(0.5, base_leftovers * 0.08))), "kg"),
            ("Waste-bin fill sensor", min(100.0, max(0.0, random.gauss(62, 9))), "%"),
            ("Storage temperature sensor", min(8.0, max(1.0, random.gauss(4.0, 0.6))), "°C"),
        ]
        save_sensor_readings(readings)
        st.success("A new simulated sensor batch has been saved.")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    sensor_df = load_sensor_readings(100)
    if sensor_df.empty:
        st.info("No virtual readings yet. Select the button above to generate the first sensor batch.")
    else:
        latest_batch = sensor_df.iloc[0]["created_at"]
        batch = sensor_df[sensor_df["created_at"] == latest_batch]
        cols = st.columns(4)
        for col, sensor_name in zip(cols, ["Prepared-food scale", "Leftover-food scale", "Waste-bin fill sensor", "Storage temperature sensor"]):
            match = batch[batch["sensor_name"] == sensor_name]
            if not match.empty:
                r = match.iloc[0]
                col.metric(sensor_name, f"{r['reading']:.1f} {r['unit']}")
        section("SENSOR HISTORY", "Recent virtual readings")
        chart_df = sensor_df.sort_values("id")
        fig = px.line(chart_df, x="created_at", y="reading", color="sensor_name", markers=True, title="Simulated sensor readings (units differ by sensor)")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white", margin=dict(t=50,b=10,l=10,r=10))
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(sensor_df.drop(columns=["simulation"]), use_container_width=True, hide_index=True)

# ---------- AI / ML food prediction ----------
elif page == "AI Food Prediction":
    hero("MACHINE LEARNING LAB", "AI food prediction", "Use recorded meal history to estimate future food demand.")
    if df.empty:
        st.info("Add meal records first. The prediction model needs historical data.")
    else:
        st.warning("Predictions are decision-support estimates, not guarantees. Sample/demo records are illustrative and should not be treated as real operational evidence.")
        left, right = st.columns(2)
        meal_choice = left.selectbox("Meal to predict", ["Breakfast", "Lunch", "Dinner", "Snacks"])
        prediction_date = right.date_input("Date to estimate", value=date.today() + timedelta(days=1), key="ai_prediction_date")
        model_data = df.copy()
        meal_codes = {"Breakfast": 0, "Lunch": 1, "Dinner": 2, "Snacks": 3}
        model_data["meal_code"] = model_data["meal"].map(meal_codes).fillna(0).astype(int)
        model_data["weekday"] = pd.to_datetime(model_data["record_date"], errors="coerce").dt.weekday.fillna(0).astype(int)
        model_data["month"] = pd.to_datetime(model_data["record_date"], errors="coerce").dt.month.fillna(1).astype(int)
        model_data = model_data.dropna(subset=["served", "prepared"])
        selected_history = model_data[model_data["meal"] == meal_choice]
        features = ["meal_code", "weekday", "month"]
        future_row = pd.DataFrame([{
            "meal_code": meal_codes[meal_choice],
            "weekday": prediction_date.weekday(),
            "month": prediction_date.month,
        }])
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        section("MODEL OUTPUT", "Estimated food demand")
        if len(model_data) >= 5 and model_data["meal"].nunique() >= 2:
            try:
                from sklearn.ensemble import RandomForestRegressor
                from sklearn.metrics import mean_absolute_error
                from sklearn.model_selection import train_test_split
                X = model_data[features]
                y = model_data["served"].astype(float)
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)
                model = RandomForestRegressor(n_estimators=120, random_state=42, min_samples_leaf=1)
                model.fit(X_train, y_train)
                prediction = max(0.0, float(model.predict(future_row[features])[0]))
                test_prediction = model.predict(X_test)
                mae = mean_absolute_error(y_test, test_prediction)
                st.metric("Predicted consumed quantity", f"{prediction:.1f} kg")
                st.caption(f"Model: Random Forest Regressor · Holdout MAE: {mae:.1f} kg · Training rows: {len(X_train)}")
                st.success("A machine-learning model was trained on the records currently in this database. Accuracy may change as more verified records are added.")
            except ImportError:
                st.error("Scikit-learn is not installed. Add scikit-learn to requirements.txt and redeploy.")
            except Exception as exc:
                st.error(f"The model could not be trained: {exc}")
        else:
            if not selected_history.empty:
                baseline = float(selected_history["served"].mean())
                st.metric("Historical average consumed quantity", f"{baseline:.1f} kg")
                st.info(f"There are {len(model_data)} total records. At least 5 records across 2 or more meal types are required before this page trains the Random Forest model. This is a historical baseline, not an ML prediction.")
            else:
                st.info("No history exists for this meal type yet. Add more meal records to build a useful estimate.")
        st.markdown('</div>', unsafe_allow_html=True)
        if not selected_history.empty:
            section("HISTORICAL DATA", f"Recorded consumption for {meal_choice}")
            hist = selected_history.sort_values("record_date")
            fig = px.line(hist, x="record_date", y="served", markers=True, title="Historical served quantity")
            fig.update_traces(line=dict(color="#23834b", width=3), marker=dict(size=8))
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white", margin=dict(t=50,b=10,l=10,r=10))
            st.plotly_chart(fig, use_container_width=True)

# ---------- Blockchain-style donation ledger ----------
elif page == "Blockchain Ledger":
    hero("TRACEABILITY LAB", "Blockchain donation ledger", "Review donation events stored in a locally simulated hash-linked ledger.")
    st.warning("Prototype limitation: this is a local SHA-256 hash-chain demonstration stored in SQLite. It is not a decentralized blockchain, and a database administrator could still alter the database and recompute the chain.")
    ledger = load_blockchain_transactions()
    if ledger.empty:
        st.info("No donation transactions have been added yet. Save a redistribution with a quantity greater than zero to create the first ledger entry.")
    else:
        valid, message = verify_blockchain(ledger)
        c1, c2, c3 = st.columns(3)
        c1.metric("Ledger transactions", len(ledger))
        c2.metric("Food recorded", f"{ledger['quantity'].sum():.1f} kg")
        c3.metric("Integrity check", "Valid" if valid else "Failed")
        if valid:
            st.success(message)
        else:
            st.error(message)
        section("AUDIT TRAIL", "Hash-linked donation records")
        st.dataframe(ledger, use_container_width=True, hide_index=True)
        st.download_button("⬇ Download ledger as CSV", ledger.to_csv(index=False).encode("utf-8"), "blockchain_demo_ledger.csv", "text/csv")
    if st.button("Verify ledger integrity", use_container_width=True):
        ledger = load_blockchain_transactions()
        if ledger.empty:
            st.info("The ledger is empty; there are no transactions to verify.")
        else:
            valid, message = verify_blockchain(ledger)
            (st.success if valid else st.error)(message)

# ---------- About ----------
elif page == "About":
    hero("PROJECT INFORMATION", "About the prototype", "A digital concept for improving food-waste visibility in institutional kitchens.")
    st.markdown("""
    <div class="panel">
      <div class="section-kicker">CORE WORKFLOW</div>
      <h3>Estimate → Redistribute → Compost</h3>
      <p>Record meal quantities, account for leftovers, track redistribution allocations and monitor organic waste sent for composting.</p>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    section("TECHNOLOGY", "Built with")
    x, y, z = st.columns(3)
    x.markdown('<div class="panel"><h3>🐍 Python</h3><p>Application logic and virtual device simulation</p></div>', unsafe_allow_html=True)
    y.markdown('<div class="panel"><h3>🗄️ SQLite</h3><p>Meal, sensor and hash-ledger storage</p></div>', unsafe_allow_html=True)
    z.markdown('<div class="panel"><h3>📊 Streamlit</h3><p>Interactive web interface</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="panel"><h3>🤖 AI / ML</h3><p>Random Forest model when sufficient historical records are available</p><h3>📡 Virtual IoT</h3><p>Software-generated sensor readings; no physical sensors connected</p><h3>🔗 Blockchain-style ledger</h3><p>Local SHA-256 hash-linked donation records; not a decentralized network</p></div>', unsafe_allow_html=True)
    section("TRANSPARENCY", "Limitations")
    st.markdown("""
    - Uses a local SQLite database file.
    - AI predictions require enough historical records; small datasets show a historical baseline instead.
    - IoT readings are simulated in software and are not physical sensor measurements.
    - The blockchain page is a local hash-chain demonstration, not a decentralized blockchain network.
    - The prototype does not verify food safety, recipient eligibility, or pickup completion.
    - The app has no login or role-based access control.
    - Hosted local files may not provide durable database storage across app restarts or rebuilds.
    - Sample data is illustrative and should be replaced with verified operational data before real decisions.
    """)
    st.caption("Built as a demonstration prototype. Validate workflows with the institution before operational use.")
