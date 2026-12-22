"""Veloce Haus — Full-Stack Luxury Pre-Owned Car Showroom (Flask + SQLite)."""

import os
import re
import secrets
from functools import wraps
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from db import get_db, init_db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(32))

# Initialize database and seed inventory on startup
init_db()


def format_inr(value) -> str:
    """Format an integer amount in Indian numbering style (e.g. ₹1,99,00,000)."""
    try:
        n = int(round(float(value)))
    except (TypeError, ValueError):
        return "₹0"
    neg = n < 0
    s = str(abs(n))
    if len(s) > 3:
        last3 = s[-3:]
        rest = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        formatted = ",".join(groups) + "," + last3
    else:
        formatted = s
    return f"-₹{formatted}" if neg else f"₹{formatted}"


def format_inr_short(value) -> str:
    """Format Indian Lakhs/Crores (e.g. ₹1.99 Cr, ₹82.50 L)."""
    try:
        n = float(value)
    except (TypeError, ValueError):
        return "₹0"
    if n >= 1_00_00_000:
        return f"₹{n / 1_00_00_000:.2f} Cr"
    if n >= 1_00_000:
        return f"₹{n / 1_00_000:.2f} L"
    return format_inr(n)


def format_km(value) -> str:
    try:
        return f"{int(value):,} km"
    except (TypeError, ValueError):
        return "0 km"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s or f"vehicle-{secrets.token_hex(3)}"


def make_unique_slug(conn, base_text: str) -> str:
    base = slugify(base_text)
    slug = base
    idx = 2
    while conn.execute("SELECT 1 FROM cars WHERE slug = ?", (slug,)).fetchone():
        slug = f"{base}-{idx}"
        idx += 1
    return slug


def parse_int(raw, default=0, min_val=0, max_val=None):
    try:
        val = int(float(str(raw).replace(",", "").strip()))
    except (TypeError, ValueError):
        return default
    val = max(min_val, val)
    if max_val is not None:
        val = min(max_val, val)
    return val


def build_car_query(args):
    clauses = []
    params = []

    q = (args.get("q") or "").strip()
    if q:
        like = f"%{q}%"
        clauses.append("(title LIKE ? OR brand LIKE ? OR model LIKE ? OR fuel_type LIKE ? OR color LIKE ?)")
        params.extend([like, like, like, like, like])

    brand = (args.get("brand") or "").strip()
    if brand:
        clauses.append("brand = ?")
        params.append(brand)

    body = (args.get("body") or "").strip()
    if body:
        clauses.append("body_type = ?")
        params.append(body)

    fuel = (args.get("fuel") or "").strip()
    if fuel:
        clauses.append("fuel_type = ?")
        params.append(fuel)

    status = (args.get("status") or "").strip()
    if status:
        clauses.append("status = ?")
        params.append(status)

    max_price = (args.get("max_price") or "").strip()
    if max_price:
        clauses.append("price_inr <= ?")
        params.append(parse_int(max_price, default=999_999_999, min_val=0))

    min_year = (args.get("min_year") or "").strip()
    if min_year:
        clauses.append("year >= ?")
        params.append(parse_int(min_year, default=1990, min_val=1990, max_val=2030))

    sort_key = args.get("sort") or "featured"
    order_map = {
        "featured": "featured DESC, id DESC",
        "price_asc": "price_inr ASC",
        "price_desc": "price_inr DESC",
        "year_desc": "year DESC, odometer_km ASC",
        "km_asc": "odometer_km ASC",
    }
    order_sql = order_map.get(sort_key, order_map["featured"])

    sql = "SELECT * FROM cars"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += f" ORDER BY {order_sql}"
    return sql, params


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_user"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper


def row_to_dict(row):
    d = dict(row)
    d["price_formatted"] = format_inr(d["price_inr"])
    d["price_short"] = format_inr_short(d["price_inr"])
    d["highlights_list"] = [h.strip() for h in (d.get("highlights") or "").split("|") if h.strip()]
    return d


app.jinja_env.filters["inr"] = format_inr
app.jinja_env.filters["inr_short"] = format_inr_short
app.jinja_env.filters["km"] = format_km


# ---------------------------------------------------------------------------
# Public Pages
# ---------------------------------------------------------------------------

@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "veloce-haus"})


@app.route("/")
def index():
    conn = get_db()
    featured = conn.execute(
        "SELECT * FROM cars WHERE status != 'Sold' ORDER BY featured DESC, id DESC LIMIT 6"
    ).fetchall()
    brands = [r[0] for r in conn.execute("SELECT DISTINCT brand FROM cars ORDER BY brand").fetchall()]
    stats = {
        "total_cars": conn.execute("SELECT COUNT(*) FROM cars WHERE status = 'Available'").fetchone()[0],
        "brands_count": len(brands),
        "avg_score": int(round(conn.execute("SELECT COALESCE(AVG(inspection_score), 196) FROM cars").fetchone()[0])),
    }
    conn.close()
    return render_template("index.html", featured=featured, brands=brands, stats=stats)


@app.route("/inventory")
def inventory():
    conn = get_db()
    sql, params = build_car_query(request.args)
    cars = conn.execute(sql, params).fetchall()
    brands = [r[0] for r in conn.execute("SELECT DISTINCT brand FROM cars ORDER BY brand").fetchall()]
    bodies = [r[0] for r in conn.execute("SELECT DISTINCT body_type FROM cars ORDER BY body_type").fetchall()]
    fuels = [r[0] for r in conn.execute("SELECT DISTINCT fuel_type FROM cars ORDER BY fuel_type").fetchall()]
    conn.close()
    return render_template(
        "inventory.html",
        cars=cars,
        brands=brands,
        bodies=bodies,
        fuels=fuels,
        filters=request.args,
    )


@app.route("/cars/<slug>")
def car_detail(slug):
    conn = get_db()
    car = conn.execute("SELECT * FROM cars WHERE slug = ?", (slug,)).fetchone()
    if not car:
        conn.close()
        return render_template("car_detail.html", car=None, similar=[], highlights=[]), 404
    similar = conn.execute(
        "SELECT * FROM cars WHERE id != ? AND status != 'Sold' ORDER BY (body_type = ?) DESC, ABS(price_inr - ?) ASC LIMIT 3",
        (car["id"], car["body_type"], car["price_inr"]),
    ).fetchall()
    highlights = [h.strip() for h in (car["highlights"] or "").split("|") if h.strip()]
    conn.close()
    return render_template("car_detail.html", car=car, similar=similar, highlights=highlights)


@app.route("/cars/<slug>/test-drive", methods=["POST"])
def book_test_drive(slug):
    conn = get_db()
    car = conn.execute("SELECT id, title FROM cars WHERE slug = ?", (slug,)).fetchone()
    if not car:
        conn.close()
        flash("Vehicle not found.", "error")
        return redirect(url_for("inventory"))

    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    preferred_date = (request.form.get("preferred_date") or "").strip()
    preferred_time = (request.form.get("preferred_time") or "11:00 AM").strip()
    message = (request.form.get("message") or "").strip()

    if not (name and email and phone and preferred_date):
        conn.close()
        flash("Please complete all required fields to book your test drive.", "error")
        return redirect(url_for("car_detail", slug=slug))

    conn.execute(
        """INSERT INTO test_drives (car_id, name, email, phone, preferred_date, preferred_time, message)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (car["id"], name, email, phone, preferred_date, preferred_time, message),
    )
    conn.commit()
    conn.close()
    flash(f"Test drive requested for {car['title']} on {preferred_date}. Our concierge will confirm shortly.", "success")
    return redirect(url_for("car_detail", slug=slug))


@app.route("/cars/<slug>/reserve", methods=["POST"])
def reserve_car(slug):
    conn = get_db()
    car = conn.execute("SELECT id, title, price_inr FROM cars WHERE slug = ?", (slug,)).fetchone()
    if not car:
        conn.close()
        flash("Vehicle not found.", "error")
        return redirect(url_for("inventory"))

    buyer_name = (request.form.get("buyer_name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    purchase_mode = (request.form.get("purchase_mode") or "Finance Concierge").strip()
    token_amount = parse_int(request.form.get("token_amount_inr"), default=100000, min_val=25000, max_val=car["price_inr"])
    notes = (request.form.get("notes") or "").strip()

    if not (buyer_name and email and phone):
        conn.close()
        flash("Please fill in your name, email, and phone number to submit a reservation.", "error")
        return redirect(url_for("car_detail", slug=slug))

    conn.execute(
        """INSERT INTO reservations (car_id, buyer_name, email, phone, purchase_mode, token_amount_inr, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (car["id"], buyer_name, email, phone, purchase_mode, token_amount, notes),
    )
    conn.commit()
    conn.close()
    flash(f"Reservation inquiry received for {car['title']} ({format_inr(token_amount)} token preference). We'll reach out promptly.", "success")
    return redirect(url_for("car_detail", slug=slug))


@app.route("/sell", methods=["GET", "POST"])
def sell():
    if request.method == "POST":
        owner_name = (request.form.get("owner_name") or "").strip()
        email = (request.form.get("email") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        reg_number = (request.form.get("reg_number") or "").strip().upper()
        brand_model = (request.form.get("brand_model") or "").strip()
        year = parse_int(request.form.get("year"), default=2020, min_val=1995, max_val=2027)
        odometer_km = parse_int(request.form.get("odometer_km"), default=0, min_val=0, max_val=500000)
        expected_price = parse_int(request.form.get("expected_price_inr"), default=0, min_val=0)
        condition = (request.form.get("condition") or "Excellent").strip()
        city = (request.form.get("city") or "Kochi").strip()

        if not (owner_name and email and phone and reg_number and brand_model):
            flash("Please complete all required vehicle and contact fields.", "error")
            return redirect(url_for("sell"))

        conn = get_db()
        conn.execute(
            """INSERT INTO sell_requests
               (owner_name, email, phone, reg_number, brand_model, year, odometer_km, expected_price_inr, condition, city)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (owner_name, email, phone, reg_number, brand_model, year, odometer_km, expected_price, condition, city),
        )
        conn.commit()
        conn.close()
        flash(f"Valuation request received for your {year} {brand_model} ({reg_number}). Our acquisition team responds within 24 hours.", "success")
        return redirect(url_for("sell"))

    return render_template("sell.html")


@app.route("/finance")
def finance():
    conn = get_db()
    cars = conn.execute("SELECT slug, title, price_inr, image_url FROM cars ORDER BY price_inr ASC").fetchall()
    conn.close()
    return render_template("finance.html", cars=cars)


@app.route("/compare")
def compare():
    slugs_raw = (request.args.get("cars") or "").strip()
    selected_slugs = [s.strip() for s in slugs_raw.split(",") if s.strip()][:3]
    conn = get_db()
    all_cars = conn.execute("SELECT slug, title, brand, price_inr FROM cars ORDER BY brand, title").fetchall()
    selected = []
    if selected_slugs:
        placeholders = ",".join("?" for _ in selected_slugs)
        selected = conn.execute(f"SELECT * FROM cars WHERE slug IN ({placeholders})", selected_slugs).fetchall()
    conn.close()
    return render_template("compare.html", all_cars=all_cars, selected=selected, selected_slugs=selected_slugs)


# ---------------------------------------------------------------------------
# JSON REST API
# ---------------------------------------------------------------------------

@app.route("/api/cars")
def api_cars():
    conn = get_db()
    sql, params = build_car_query(request.args)
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return jsonify({"count": len(rows), "currency": "INR", "cars": [row_to_dict(r) for r in rows]})


@app.route("/api/cars/<slug>")
def api_car_detail(slug):
    conn = get_db()
    row = conn.execute("SELECT * FROM cars WHERE slug = ?", (slug,)).fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "Vehicle not found"}), 404
    return jsonify(row_to_dict(row))


@app.route("/api/test-drives", methods=["POST"])
def api_create_test_drive():
    data = request.get_json(silent=True) or {}
    car_id = parse_int(data.get("car_id"), default=0)
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    phone = (data.get("phone") or "").strip()
    preferred_date = (data.get("preferred_date") or "").strip()
    preferred_time = (data.get("preferred_time") or "11:00 AM").strip()
    message = (data.get("message") or "").strip()
    if not (car_id and name and email and phone and preferred_date):
        return jsonify({"error": "Missing required fields"}), 400
    conn = get_db()
    if not conn.execute("SELECT 1 FROM cars WHERE id = ?", (car_id,)).fetchone():
        conn.close()
        return jsonify({"error": "Invalid car_id"}), 404
    cur = conn.execute(
        """INSERT INTO test_drives (car_id, name, email, phone, preferred_date, preferred_time, message)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (car_id, name, email, phone, preferred_date, preferred_time, message),
    )
    conn.commit()
    conn.close()
    return jsonify({"id": cur.lastrowid, "status": "Pending"}), 201


@app.route("/api/sell-requests", methods=["POST"])
def api_create_sell_request():
    data = request.get_json(silent=True) or {}
    required = ["owner_name", "email", "phone", "reg_number", "brand_model"]
    if any(not str(data.get(k) or "").strip() for k in required):
        return jsonify({"error": "Missing required fields"}), 400
    conn = get_db()
    cur = conn.execute(
        """INSERT INTO sell_requests
           (owner_name, email, phone, reg_number, brand_model, year, odometer_km, expected_price_inr, condition, city)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            str(data["owner_name"]).strip(),
            str(data["email"]).strip(),
            str(data["phone"]).strip(),
            str(data["reg_number"]).strip().upper(),
            str(data["brand_model"]).strip(),
            parse_int(data.get("year"), default=2020, min_val=1995, max_val=2027),
            parse_int(data.get("odometer_km"), default=0, min_val=0),
            parse_int(data.get("expected_price_inr"), default=0, min_val=0),
            str(data.get("condition") or "Good").strip(),
            str(data.get("city") or "Kochi").strip(),
        ),
    )
    conn.commit()
    conn.close()
    return jsonify({"id": cur.lastrowid, "status": "New"}), 201


# ---------------------------------------------------------------------------
# Admin Panel (Full CRUD + Leads Management)
# ---------------------------------------------------------------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        conn = get_db()
        user = conn.execute("SELECT * FROM admin_users WHERE username = ?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"], password):
            session["admin_user"] = user["username"]
            flash("Welcome back to Veloce Haus Admin.", "success")
            return redirect(url_for("admin_dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("admin_user", None)
    flash("Signed out.", "success")
    return redirect(url_for("index"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = get_db()
    cars = conn.execute("SELECT * FROM cars ORDER BY id DESC").fetchall()
    test_drives = conn.execute(
        """SELECT t.*, c.title AS car_title FROM test_drives t
           JOIN cars c ON c.id = t.car_id ORDER BY t.id DESC"""
    ).fetchall()
    reservations = conn.execute(
        """SELECT r.*, c.title AS car_title FROM reservations r
           JOIN cars c ON c.id = r.car_id ORDER BY r.id DESC"""
    ).fetchall()
    sell_requests = conn.execute("SELECT * FROM sell_requests ORDER BY id DESC").fetchall()
    conn.close()
    return render_template(
        "admin.html",
        cars=cars,
        test_drives=test_drives,
        reservations=reservations,
        sell_requests=sell_requests,
    )


@app.route("/admin/cars/add", methods=["POST"])
@admin_required
def admin_add_car():
    brand = (request.form.get("brand") or "").strip()
    model = (request.form.get("model") or "").strip()
    title = (request.form.get("title") or f"{brand} {model}").strip()
    year = parse_int(request.form.get("year"), default=2023, min_val=1990, max_val=2027)
    price_inr = parse_int(request.form.get("price_inr"), default=0, min_val=100000)
    odometer_km = parse_int(request.form.get("odometer_km"), default=0, min_val=0)
    fuel_type = (request.form.get("fuel_type") or "Petrol").strip()
    transmission = (request.form.get("transmission") or "Automatic").strip()
    body_type = (request.form.get("body_type") or "SUV").strip()
    ownership = (request.form.get("ownership") or "1st Owner").strip()
    registration = (request.form.get("registration") or "KL-07").strip().upper()
    color = (request.form.get("color") or "Obsidian Black").strip()
    location = (request.form.get("location") or "Edappally, Kochi").strip()
    engine = (request.form.get("engine") or "2.0L Turbo").strip()
    horsepower = (request.form.get("horsepower") or "250 hp").strip()
    inspection_score = parse_int(request.form.get("inspection_score"), default=194, min_val=100, max_val=200)
    featured = 1 if request.form.get("featured") else 0
    status = (request.form.get("status") or "Available").strip()
    image_url = (request.form.get("image_url") or "").strip() or (
        "https://thumb.wikimedia.org/wikipedia/commons/thumb/0/08/Mercedes-Benz_W214_1X7A0885.jpg/1280px-Mercedes-Benz_W214_1X7A0885.jpg"
    )
    description = (request.form.get("description") or "Certified pre-owned luxury vehicle with complete service history.").strip()
    highlights = (request.form.get("highlights") or "200-Point Certified|Verified History|Finance Available").strip()

    if not (brand and model and price_inr):
        flash("Brand, model, and valid INR price are required.", "error")
        return redirect(url_for("admin_dashboard"))

    conn = get_db()
    slug = make_unique_slug(conn, f"{brand}-{model}-{year}")
    conn.execute(
        """INSERT INTO cars (
               slug, brand, model, title, year, price_inr, odometer_km,
               fuel_type, transmission, body_type, ownership, registration,
               color, location, engine, horsepower, inspection_score,
               featured, status, image_url, description, highlights
           ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            slug, brand, model, title, year, price_inr, odometer_km,
            fuel_type, transmission, body_type, ownership, registration,
            color, location, engine, horsepower, inspection_score,
            featured, status, image_url, description, highlights,
        ),
    )
    conn.commit()
    conn.close()
    flash(f"Added {title} ({format_inr(price_inr)}) to inventory.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/cars/<int:car_id>/status", methods=["POST"])
@admin_required
def admin_update_car_status(car_id):
    new_status = (request.form.get("status") or "Available").strip()
    if new_status not in {"Available", "Reserved", "Sold"}:
        flash("Invalid status value.", "error")
        return redirect(url_for("admin_dashboard"))
    conn = get_db()
    conn.execute("UPDATE cars SET status = ? WHERE id = ?", (new_status, car_id))
    conn.commit()
    conn.close()
    flash(f"Vehicle status updated to {new_status}.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/cars/<int:car_id>/delete", methods=["POST"])
@admin_required
def admin_delete_car(car_id):
    conn = get_db()
    conn.execute("DELETE FROM cars WHERE id = ?", (car_id,))
    conn.commit()
    conn.close()
    flash("Vehicle removed from inventory.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/leads/<lead_type>/<int:lead_id>/status", methods=["POST"])
@admin_required
def admin_update_lead_status(lead_type, lead_id):
    allowed = {
        "test_drives": {"Pending", "Confirmed", "Completed"},
        "reservations": {"Requested", "Approved", "Closed"},
        "sell_requests": {"New", "Evaluating", "Offer Sent"},
    }
    if lead_type not in allowed:
        return redirect(url_for("admin_dashboard"))
    new_status = (request.form.get("status") or "").strip()
    if new_status not in allowed[lead_type]:
        return redirect(url_for("admin_dashboard"))
    conn = get_db()
    conn.execute(f"UPDATE {lead_type} SET status = ? WHERE id = ?", (new_status, lead_id))
    conn.commit()
    conn.close()
    flash("Lead status updated.", "success")
    return redirect(url_for("admin_dashboard"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
