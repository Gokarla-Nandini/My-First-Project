import csv, io, sqlite3, os
from datetime import date
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, g, abort, Response)

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = os.path.join(os.path.dirname(__file__), "farm.db")
USER, PASSWORD = "admin", "Farm@123"

# ---- Collections: key -> definition --------------------------------------
# field: (column, label, type, options)
C = {
 "birds": dict(title="Bird Management", icon="🐓", singular="bird record", fields=[
    ("batch_name", "Batch name", "text"), ("breed", "Breed", "text"),
    ("bird_quantity", "Bird quantity", "number"), ("purchase_date", "Purchase date", "date"),
    ("batch_status", "Batch status", ["Active", "Sold", "Completed"]), ("notes", "Notes", "text")]),
 "feed": dict(title="Feed Inventory", icon="🌽", singular="feed record", fields=[
    ("feed_type", "Feed type", "text"), ("quantity_kg", "Quantity (kg)", "number"),
    ("unit_cost", "Unit cost (₹)", "number"), ("date", "Date", "date")]),
 "health": dict(title="Health & Vaccination", icon="💉", singular="health record", fields=[
    ("bird_batch", "Bird batch", "text"), ("vaccine", "Vaccine / medicine", "text"),
    ("status", "Status", ["pending", "completed"]), ("date", "Date", "date")]),
 "eggs": dict(title="Egg Production", icon="🥚", singular="egg record", fields=[
    ("date", "Date", "date"), ("batch_name", "Bird batch", "text"),
    ("good_eggs", "Good eggs", "number"), ("damaged_eggs", "Damaged eggs", "number")]),
 "employees": dict(title="Team & Employees", icon="🧑‍🌾", singular="team member", fields=[
    ("name", "Employee name", "text"), ("job_role", "Job role", "text"),
    ("phone", "Phone number", "text"), ("salary", "Monthly salary (₹)", "number")]),
 "sales": dict(title="Sales & Revenue", icon="🧾", singular="sale", fields=[
    ("product", "Product", "text"), ("quantity", "Quantity", "number"),
    ("unit_amount", "Unit amount (₹)", "number"), ("date", "Date", "date")]),
 "expenses": dict(title="Expenses", icon="💰", singular="expense", fields=[
    ("category", "Expense category", "text"), ("description", "Description", "text"),
    ("amount", "Amount (₹)", "number"), ("date", "Date", "date")]),
}

SEED = {
 "birds": [("Green Valley", "Country Chicken", 250, "2026-11-10", "Active", "Fresh batch"),
           ("Golden Farm", "Layer", 300, "2026-11-12", "Active", "Fresh batch"),
           ("Sunrise", "Broiler", 400, "2026-11-15", "Active", "Fresh batch")],
 "feed": [("Calcium Supplement", 50, 35, "2026-11-10"), ("Chicken Feed", 180, 40, "2026-11-17"),
          ("Layer Mash", 200, 38, "2026-11-18"), ("Grower Feed", 200, 36, "2026-11-20"),
          ("Starter Mash", 150, 42, "2026-11-22")],
 "health": [("Golden Farm", "Infectious Bronchitis Vaccine", "pending", "2026-11-15"),
            ("Green Valley", "Gumboro Vaccine", "completed", "2026-11-12"),
            ("Sunrise", "Newcastle Disease Vaccine", "pending", "2026-11-16")],
 "eggs": [("2026-11-14", "Golden Farm", 240, 8), ("2026-11-15", "Golden Farm", 255, 6)],
 "employees": [("Suresh", "Farm Assistant", "9876543210", 12000),
               ("Raju", "Feed Supervisor", "9998887776", 15000),
               ("Krishna", "Farm Owner", "9123456780", 25000)],
 "sales": [("Poultry manure", 10, 300, "2026-11-14"), ("Broiler chicken", 15, 250, "2026-11-15"),
           ("Eggs", 100, 5, "2026-11-16")],
 "expenses": [("Maintenance", "Farm equipment repair", 5000, "2026-11-10"),
              ("Labour", "Wages", 15000, "2026-11-12"),
              ("Feed", "Additional feed purchase", 28000, "2026-11-15"),
              ("Electricity", "Monthly electricity", 11000, "2026-11-16")],
}

# ---- DB -------------------------------------------------------------------
def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB); g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d: d.close()

def init_db():
    con = sqlite3.connect(DB)
    for key, c in C.items():
        cols = ", ".join(f"{f[0]} TEXT" for f in c["fields"])
        con.execute(f"CREATE TABLE IF NOT EXISTS {key} (id INTEGER PRIMARY KEY AUTOINCREMENT, {cols})")
        if con.execute(f"SELECT COUNT(*) FROM {key}").fetchone()[0] == 0:
            ph = ",".join("?" * len(c["fields"]))
            con.executemany(f"INSERT INTO {key} ({','.join(f[0] for f in c['fields'])}) VALUES ({ph})", SEED[key])
    con.commit(); con.close()

def login_required(fn):
    @wraps(fn)
    def w(*a, **k):
        if not session.get("user"):
            return redirect(url_for("login"))
        return fn(*a, **k)
    return w

def money(v): return f"₹{v:,.0f}"
app.jinja_env.filters["money"] = money

@app.context_processor
def inject():
    return dict(C=C, today=date.today().isoformat())

# ---- Auth -----------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USER and request.form["password"] == PASSWORD:
            session["user"] = USER
            return redirect(url_for("overview"))
        flash("Incorrect username or password. Check both and try again.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); flash("You have been logged out.", "ok")
    return redirect(url_for("login"))

# ---- Overview -------------------------------------------------------------
@app.route("/")
@login_required
def overview():
    d = db()
    n = lambda k: d.execute(f"SELECT COUNT(*) FROM {k}").fetchone()[0]
    birds = d.execute("SELECT COALESCE(SUM(bird_quantity),0) FROM birds").fetchone()[0]
    eggs = d.execute("SELECT COALESCE(SUM(good_eggs),0) FROM eggs").fetchone()[0]
    revenue = d.execute("SELECT COALESCE(SUM(quantity*unit_amount),0) FROM sales").fetchone()[0]
    expenses = d.execute("SELECT COALESCE(SUM(amount),0) FROM expenses").fetchone()[0]
    recent = d.execute("SELECT product, date, quantity*unit_amount AS total FROM sales ORDER BY date DESC, id DESC LIMIT 5").fetchall()
    return render_template("overview.html", birds=birds, eggs=eggs, revenue=revenue, expenses=expenses,
        net=revenue-expenses, counts={k: n(k) for k in C}, recent=recent,
        stats=dict(birds=n("birds"), eggs=n("eggs"), sales=n("sales"), expenses=n("expenses")),
        maxv=max(revenue, expenses, 1), active="overview")

# ---- Generic CRUD ---------------------------------------------------------
def get_c(key):
    if key not in C: abort(404)
    return C[key]

@app.route("/<key>")
@login_required
def listing(key):
    c = get_c(key); q = request.args.get("q", "").strip()
    sql, args = f"SELECT * FROM {key}", []
    if q:
        sql += " WHERE " + " OR ".join(f"{f[0]} LIKE ?" for f in c["fields"]); args = [f"%{q}%"] * len(c["fields"])
    rows = db().execute(sql + " ORDER BY id", args).fetchall()
    return render_template("list.html", key=key, c=c, rows=rows, q=q, active=key)

@app.route("/<key>/add", methods=["GET", "POST"])
@app.route("/<key>/edit/<int:rid>", methods=["GET", "POST"])
@login_required
def form(key, rid=None):
    c = get_c(key); row = None
    if rid:
        row = db().execute(f"SELECT * FROM {key} WHERE id=?", (rid,)).fetchone() or abort(404)
    if request.method == "POST":
        vals = [request.form.get(f[0], "").strip() for f in c["fields"]]
        missing = [f[1] for f, v in zip(c["fields"], vals) if not v and f[0] != "notes"]
        if missing:
            flash("Please fill in: " + ", ".join(missing) + ".", "error")
            row = dict(zip([f[0] for f in c["fields"]], vals))
        else:
            cols = [f[0] for f in c["fields"]]
            if rid:
                db().execute(f"UPDATE {key} SET {','.join(x+'=?' for x in cols)} WHERE id=?", vals + [rid])
                flash("Changes saved successfully.", "ok")
            else:
                db().execute(f"INSERT INTO {key} ({','.join(cols)}) VALUES ({','.join('?'*len(cols))})", vals)
                flash("Record added successfully.", "ok")
            db().commit()
            return redirect(url_for("listing", key=key))
    return render_template("form.html", key=key, c=c, row=row, rid=rid, active=key)

@app.route("/<key>/delete/<int:rid>", methods=["POST"])
@login_required
def delete(key, rid):
    get_c(key); db().execute(f"DELETE FROM {key} WHERE id=?", (rid,)); db().commit()
    flash("Record deleted.", "ok")
    return redirect(url_for("listing", key=key))

@app.route("/<key>/export")
@login_required
def export(key):
    c = get_c(key); rows = db().execute(f"SELECT * FROM {key} ORDER BY id").fetchall()
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["Reference"] + [f[1] for f in c["fields"]])
    for r in rows: w.writerow([f"#{r['id']:04d}"] + [r[f[0]] for f in c["fields"]])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={key}.csv"})

# ---- JSON REST API --------------------------------------------------------
from flask import jsonify

def api_login_required(fn):
    @wraps(fn)
    def w(*a, **k):
        if not session.get("user"):
            return jsonify(error="Login required"), 401
        return fn(*a, **k)
    return w

def clean(key):
    """Keep only fields that belong to this collection."""
    cols = [f[0] for f in C[key]["fields"]]
    data = request.get_json(silent=True) or {}
    return {c: data[c] for c in cols if c in data}

@app.route("/api/login", methods=["POST"])
def api_login():
    d = request.get_json(silent=True) or {}
    if d.get("username") == USER and d.get("password") == PASSWORD:
        session["user"] = USER
        return jsonify(message="Logged in")
    return jsonify(error="Invalid credentials"), 401

@app.route("/api/<key>", methods=["GET"])
@api_login_required
def api_list(key):
    if key not in C: return jsonify(error="Unknown collection"), 404
    rows = db().execute(f"SELECT * FROM {key} ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/<key>/<int:rid>", methods=["GET"])
@api_login_required
def api_get(key, rid):
    if key not in C: return jsonify(error="Unknown collection"), 404
    r = db().execute(f"SELECT * FROM {key} WHERE id=?", (rid,)).fetchone()
    return (jsonify(dict(r)) if r else (jsonify(error="Not found"), 404))

@app.route("/api/<key>", methods=["POST"])
@api_login_required
def api_create(key):
    if key not in C: return jsonify(error="Unknown collection"), 404
    d = clean(key)
    if not d: return jsonify(error="No valid fields sent"), 400
    cur = db().execute(f"INSERT INTO {key} ({','.join(d)}) VALUES ({','.join('?'*len(d))})", list(d.values()))
    db().commit()
    return jsonify(id=cur.lastrowid, **d), 201

@app.route("/api/<key>/<int:rid>", methods=["PUT"])
@api_login_required
def api_update(key, rid):
    if key not in C: return jsonify(error="Unknown collection"), 404
    d = clean(key)
    if not d: return jsonify(error="No valid fields sent"), 400
    cur = db().execute(f"UPDATE {key} SET {','.join(c+'=?' for c in d)} WHERE id=?", list(d.values()) + [rid])
    db().commit()
    return jsonify(message="Updated") if cur.rowcount else (jsonify(error="Not found"), 404)

@app.route("/api/<key>/<int:rid>", methods=["DELETE"])
@api_login_required
def api_delete(key, rid):
    if key not in C: return jsonify(error="Unknown collection"), 404
    cur = db().execute(f"DELETE FROM {key} WHERE id=?", (rid,)); db().commit()
    return jsonify(message="Deleted") if cur.rowcount else (jsonify(error="Not found"), 404)

@app.route("/api/summary")
@api_login_required
def api_summary():
    d = db()
    one = lambda sql: d.execute(sql).fetchone()[0]
    rev = one("SELECT COALESCE(SUM(quantity*unit_amount),0) FROM sales")
    exp = one("SELECT COALESCE(SUM(amount),0) FROM expenses")
    return jsonify(birds=one("SELECT COALESCE(SUM(bird_quantity),0) FROM birds"),
                   good_eggs=one("SELECT COALESCE(SUM(good_eggs),0) FROM eggs"),
                   revenue=rev, expenses=exp, net=rev-exp)

if __name__ == "__main__":
    init_db(); app.run(debug=True)
