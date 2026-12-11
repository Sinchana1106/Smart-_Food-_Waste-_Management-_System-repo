from flask import Flask, render_template, request, jsonify
import sqlite3
from pathlib import Path
from datetime import date, timedelta

app = Flask(__name__)
DB = Path(__file__).with_name("food_waste.db")

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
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
        if con.execute("SELECT COUNT(*) FROM records").fetchone()[0] == 0:
            rows = [
                (str(date.today()-timedelta(days=5)), "Breakfast", 48, 42, 6, 4, 2, "Community Kitchen", "Collected", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=4)), "Lunch", 92, 78, 14, 8, 6, "Local NGO", "Collected", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=3)), "Dinner", 76, 69, 7, 0, 7, "", "Not listed", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=2)), "Breakfast", 52, 46, 6, 3, 3, "Community Kitchen", "Collected", "Illustrative sample", 1),
                (str(date.today()-timedelta(days=1)), "Lunch", 105, 91, 14, 10, 4, "Food Recovery Group", "Scheduled", "Illustrative sample", 1),
            ]
            con.executemany("""INSERT INTO records
            (record_date,meal,prepared,served,leftovers,donated,compost,recipient,status,notes,demo)
            VALUES(?,?,?,?,?,?,?,?,?,?,?)""", rows)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/records")
def get_records():
    with db() as con:
        rows = [dict(r) for r in con.execute("SELECT * FROM records ORDER BY record_date DESC,id DESC")]
    return jsonify(rows)

@app.post("/api/records")
def add_record():
    d = request.get_json(force=True)
    required = ["record_date","meal","prepared","served","leftovers","donated","compost"]
    if any(k not in d for k in required):
        return jsonify(error="Please complete all required fields."), 400
    p,s,l,dn,c = [float(d[k]) for k in ["prepared","served","leftovers","donated","compost"]]
    if p <= 0 or s > p or l > p or dn+c > l:
        return jsonify(error="Check quantities: served and leftovers cannot exceed prepared; donated + compost cannot exceed leftovers."), 400
    with db() as con:
        con.execute("""INSERT INTO records
        (record_date,meal,prepared,served,leftovers,donated,compost,recipient,status,notes,demo)
        VALUES(?,?,?,?,?,?,?,?,?,?,0)""",
        (d["record_date"],d["meal"],p,s,l,dn,c,d.get("recipient",""),d.get("status","Not listed"),d.get("notes","")))
    return jsonify(ok=True)

@app.patch("/api/records/<int:rid>")
def update_record(rid):
    d = request.get_json(force=True)
    with db() as con:
        row = con.execute("SELECT * FROM records WHERE id=?",(rid,)).fetchone()
        if not row:
            return jsonify(error="Record not found."),404
        donated=float(d.get("donated",row["donated"]))
        compost=float(d.get("compost",row["compost"]))
        recipient=d.get("recipient",row["recipient"])
        status=d.get("status",row["status"])
        if donated < 0 or compost < 0 or donated+compost > row["leftovers"]:
            return jsonify(error="Redistributed + compost quantity cannot exceed leftovers."),400
        con.execute("UPDATE records SET donated=?,compost=?,recipient=?,status=? WHERE id=?",
                    (donated,compost,recipient,status,rid))
    return jsonify(ok=True)

@app.delete("/api/records/<int:rid>")
def delete_record(rid):
    with db() as con:
        con.execute("DELETE FROM records WHERE id=?",(rid,))
    return jsonify(ok=True)

init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
