import sqlite3
from pathlib import Path
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Smart Food Waste Management", page_icon="♻️", layout="wide")

DB = Path(__file__).with_name("food_waste.db")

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

init_db()

st.title("♻️ Smart Food Waste Management System")
st.caption("Estimate surplus • Redistribute safe surplus • Compost the remainder")

df = load_records()
if not df.empty and (df["demo"] == 1).any():
    st.info("This database contains illustrative sample records. Replace them with real operational data before using the dashboard for decisions.")

with st.sidebar:
    st.header("Navigation")
    page = st.radio("Go to", [
        "Dashboard", "Record Meal", "Surplus Redistribution",
        "Compost Tracking", "Surplus Estimate", "Data & Export", "About"
    ])
    st.divider()
    st.caption("Prototype • SQLite local database")

def calculate_balance(frame):
    if frame.empty:
        return frame
    out = frame.copy()
    out["unaccounted"] = out["leftovers"] - out["donated"] - out["compost"]
    out["waste_rate_pct"] = (out["leftovers"] / out["prepared"].replace(0, pd.NA) * 100).fillna(0)
    out["flag"] = out.apply(
        lambda r: "Check quantities" if r["unaccounted"] < 0 else
        ("Above 10% of prepared" if r["unaccounted"] > 0.10 * r["prepared"] else "OK"),
        axis=1
    )
    return out

if page == "Dashboard":
    st.subheader("Kitchen Overview")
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

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Prepared", f"{prepared:,.1f} kg")
        c2.metric("Served / consumed", f"{served:,.1f} kg")
        c3.metric("Leftovers", f"{leftovers:,.1f} kg")
        c4.metric("Unaccounted", f"{unaccounted:,.1f} kg")

        c5, c6, c7 = st.columns(3)
        c5.metric("Redistributed", f"{donated:,.1f} kg")
        c6.metric("Composted", f"{compost:,.1f} kg")
        c7.metric("Leftover rate", f"{(leftovers / prepared * 100) if prepared else 0:.1f}%")

        chart_data = pd.DataFrame({
            "Category": ["Served", "Redistributed", "Composted", "Unaccounted"],
            "Quantity (kg)": [served, donated, compost, unaccounted]
        })
        st.plotly_chart(px.pie(chart_data, names="Category", values="Quantity (kg)", title="Food quantity breakdown"), use_container_width=True)

        st.markdown("#### Mass-balance check")
        st.caption("Prepared = Served + Leftovers; Leftovers = Redistributed + Composted + Unaccounted.")
        st.dataframe(bal[["record_date", "meal", "prepared", "served", "leftovers", "donated", "compost", "unaccounted", "flag"]], use_container_width=True, hide_index=True)
        if (bal["flag"] != "OK").any():
            st.warning("Some records need attention. Check negative unaccounted quantities or unaccounted amounts above 10% of prepared food.")

elif page == "Record Meal":
    st.subheader("Add a Meal Record")
    with st.form("meal_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        record_date = col1.date_input("Date", value=date.today())
        meal = col2.selectbox("Meal", ["Breakfast", "Lunch", "Dinner", "Snacks"])
        col3, col4, col5 = st.columns(3)
        prepared = col3.number_input("Prepared (kg)", min_value=0.1, step=0.5)
        served = col4.number_input("Served / consumed (kg)", min_value=0.0, step=0.5)
        leftovers = col5.number_input("Leftovers (kg)", min_value=0.0, step=0.5)
        notes = st.text_area("Notes (optional)")
        submitted = st.form_submit_button("Save meal record", type="primary")
        if submitted:
            if served + leftovers > prepared + 0.0001:
                st.error("Served + leftovers cannot be greater than prepared quantity.")
            elif served + leftovers < prepared - 0.0001:
                st.error("Please account for the full prepared quantity: served + leftovers must equal prepared.")
            else:
                add_record((str(record_date), meal, prepared, served, leftovers, 0, 0, "", "Not listed", notes))
                st.success("Meal record saved.")
                st.rerun()

    st.markdown("#### Existing meal records")
    if not df.empty:
        st.dataframe(df[["id", "record_date", "meal", "prepared", "served", "leftovers", "notes"]], use_container_width=True, hide_index=True)

elif page == "Surplus Redistribution":
    st.subheader("Surplus Food Redistribution")
    st.caption("Only list food that has been handled safely and is suitable for redistribution under your institution's food-safety procedures.")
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
                st.write(f"Available leftovers: **{row['leftovers']:.1f} kg**")
                donated = st.number_input("Quantity redistributed (kg)", min_value=0.0, max_value=float(row["leftovers"]), value=float(row["donated"]), step=0.5)
                compost = st.number_input("Quantity composted (kg)", min_value=0.0, max_value=float(row["leftovers"]), value=float(row["compost"]), step=0.5)
                recipient = st.text_input("Recipient / organization", value=str(row["recipient"] or ""))
                status = st.selectbox("Status", ["Not listed", "Listed", "Scheduled", "Collected", "Cancelled"], index=["Not listed", "Listed", "Scheduled", "Collected", "Cancelled"].index(row["status"]) if row["status"] in ["Not listed", "Listed", "Scheduled", "Collected", "Cancelled"] else 0)
                safe = st.checkbox("I confirm handling and redistribution follow the institution's food-safety process.")
                saved = st.form_submit_button("Save allocation", type="primary")
                if saved:
                    if donated + compost > float(row["leftovers"]) + 0.0001:
                        st.error("Redistributed + composted quantity cannot exceed leftovers.")
                    elif donated > 0 and not safe:
                        st.error("Confirm the food-safety process before saving redistributed food.")
                    else:
                        update_allocation(rid, donated, compost, recipient, status)
                        st.success("Allocation updated.")
                        st.rerun()
        st.markdown("#### Redistribution records")
        st.dataframe(df[["id", "record_date", "meal", "leftovers", "donated", "recipient", "status"]], use_container_width=True, hide_index=True)

elif page == "Compost Tracking":
    st.subheader("Organic Waste / Compost Tracking")
    if df.empty:
        st.info("Add meal records first.")
    else:
        compost_df = df[df["compost"] > 0][["id", "record_date", "meal", "compost", "notes"]]
        if compost_df.empty:
            st.info("No compost allocations recorded yet. Use Surplus Redistribution to allocate leftover quantity to compost.")
        else:
            st.metric("Total composted", f"{df['compost'].sum():.1f} kg")
            st.dataframe(compost_df, use_container_width=True, hide_index=True)

elif page == "Surplus Estimate":
    st.subheader("Surplus Estimate")
    st.caption("A simple historical average is used as a planning reference. It is not a guarantee or an automated decision.")
    if df.empty:
        st.info("Add meal records to build an estimate.")
    else:
        meal_choice = st.selectbox("Meal type", sorted(df["meal"].dropna().unique()))
        history = df[df["meal"] == meal_choice].sort_values("record_date")
        if history.empty:
            st.info("Not enough history for this meal type.")
        else:
            avg_left = float(history["leftovers"].mean())
            std_left = float(history["leftovers"].std()) if len(history) > 1 else 0.0
            st.metric(f"Average leftovers for {meal_choice}", f"{avg_left:.1f} kg")
            st.write(f"Historical reference range: **{max(0, avg_left - std_left):.1f}–{avg_left + std_left:.1f} kg** (average ± one standard deviation).")
            plot = history[["record_date", "leftovers"]].copy()
            st.plotly_chart(px.line(plot, x="record_date", y="leftovers", markers=True, title=f"Historical leftovers — {meal_choice}"), use_container_width=True)
            st.caption(f"Based on {len(history)} recorded meal(s). More consistent historical records improve usefulness.")

elif page == "Data & Export":
    st.subheader("Data & Export")
    if df.empty:
        st.info("No records available to export.")
    else:
        st.download_button("Download records as CSV", df.to_csv(index=False).encode("utf-8"), "food_waste_records.csv", "text/csv")
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.markdown("#### Delete a record")
        record_ids = df["id"].astype(int).tolist()
        rid = st.selectbox("Record ID to delete", record_ids)
        confirm = st.checkbox("I understand this permanently deletes the selected record.")
        if st.button("Delete selected record", disabled=not confirm):
            delete_record(int(rid))
            st.success("Record deleted.")
            st.rerun()

elif page == "About":
    st.subheader("About this prototype")
    st.write("""
    This prototype supports basic institutional-kitchen food-waste recording and tracking.

    **Workflow:** Estimate surplus → record redistribution → track composting.

    **Limitations:**
    - Uses a local SQLite database file.
    - The estimate is a simple historical average, not a validated forecasting model.
    - The prototype does not verify food safety, recipient eligibility, or pickup completion.
    - The app has no login or role-based access control.
    - Hosted local files may not provide durable database storage across app restarts or rebuilds.
    - Use illustrative sample data only for demonstrations; follow institutional food-safety rules for real operations.
    """)
    st.caption("Built as a demonstration prototype.")
