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
