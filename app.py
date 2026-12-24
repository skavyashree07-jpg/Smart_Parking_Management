import os
from dotenv import load_dotenv

load_dotenv()

from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")
DB = dict(host=os.getenv("DB_HOST", "localhost"),
          user=os.getenv("DB_USER", "root"),
          password=os.getenv("DB_PASSWORD", ""),
          database=os.getenv("DB_NAME", "smart_parking_db"),
          port=int(os.getenv("DB_PORT", "3306")))

def connect():
    return mysql.connector.connect(**DB)

def run(sql, params=(), fetch="all", commit=False):
    conn = connect()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        result = cur.fetchone() if fetch == "one" else (cur.fetchall() if fetch == "all" else None)
        if commit: conn.commit()
        return result
    except Exception:
        if commit: conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

def user_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get("user_id"):
            flash("Please log in first.")
            return redirect(url_for("login"))
        return fn(*a, **kw)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*a, **kw):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return fn(*a, **kw)
    return wrapper

@app.context_processor
def context():
    return {"logged_in": bool(session.get("user_id")), "is_admin": bool(session.get("is_admin"))}

@app.route("/")
def home():
    try:
        preview_slots = run("SELECT * FROM ParkingSlots ORDER BY slot_number LIMIT 3")
        available = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Available'", fetch="one")["n"]
        occupied = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Occupied'", fetch="one")["n"]
        maintenance = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Maintenance'", fetch="one")["n"]
        return render_template("index.html", preview_slots=preview_slots,
                               available_count=available, occupied_count=occupied,
                               maintenance_count=maintenance)
    except Error:
        app.logger.exception("Could not load home data")
        return render_template("index.html", preview_slots=[], available_count=0,
                               occupied_count=0, maintenance_count=0)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name, email = request.form.get("name", "").strip(), request.form.get("email", "").strip().lower()
        phone, password = request.form.get("phone", "").strip(), request.form.get("password", "")
        if not all([name, email, phone, password]) or len(password) < 8:
            flash("Fill all fields. Password must contain at least 8 characters.")
            return redirect(url_for("register"))
        try:
            run("INSERT INTO Users (name,email,phone,password) VALUES (%s,%s,%s,%s)",
                (name, email, phone, generate_password_hash(password)), fetch="none", commit=True)
            flash("Registration successful. Please log in.")
            return redirect(url_for("login"))
        except Error as e:
            flash("Registration failed. The email may already exist or the database may be unavailable.")
            app.logger.exception(e)
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            u = run("SELECT user_id,name,email,password FROM Users WHERE email=%s",
                    (request.form.get("email", "").strip().lower(),), "one")
            if u and check_password_hash(u["password"], request.form.get("password", "")):
                session.clear()
                session.update(user_id=u["user_id"], user_name=u["name"])
                return redirect(url_for("dashboard"))
            flash("Invalid email or password.")
        except Error:
            flash("Database connection failed. Check your settings.")
            app.logger.exception("Login failed")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.")
    return redirect(url_for("home"))

@app.route("/dashboard")
@user_required
def dashboard():
    try:
        available = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Available'", fetch="one")["n"]
        occupied = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Occupied'", fetch="one")["n"]
        vehicles = run("SELECT COUNT(*) n FROM Vehicles WHERE user_id=%s", (session["user_id"],), "one")["n"]
        bookings = run("SELECT COUNT(*) n FROM Bookings WHERE user_id=%s", (session["user_id"],), "one")["n"]
        active = run("""SELECT COUNT(*) n FROM Bookings
                        WHERE user_id=%s AND booking_status='Confirmed'""",
                     (session["user_id"],), "one")["n"]
        slots = run("SELECT * FROM ParkingSlots ORDER BY slot_number LIMIT 6")
        recent = run("""SELECT b.*,p.slot_number,v.vehicle_number FROM Bookings b
                        JOIN ParkingSlots p ON p.slot_id=b.slot_id
                        JOIN Vehicles v ON v.vehicle_id=b.vehicle_id
                        WHERE b.user_id=%s ORDER BY b.created_at DESC LIMIT 5""",
                     (session["user_id"],))
        return render_template("dashboard.html", available=available, occupied=occupied,
                               vehicle_count=vehicles, booking_count=bookings,
                               active_booking_count=active, slots=slots,
                               recent_bookings=recent)
    except Error:
        flash("Could not load dashboard.")
        return render_template("dashboard.html", available=0, occupied=0,
                               vehicle_count=0, booking_count=0,
                               active_booking_count=0, slots=[],
                               recent_bookings=[])

@app.route("/vehicles", methods=["GET", "POST"])
@user_required
def vehicle_list():
    if request.method == "POST":
        try:
            run("""INSERT INTO Vehicles(user_id,vehicle_number,vehicle_type,vehicle_model)
                   VALUES(%s,%s,%s,%s)""",
                (session["user_id"], request.form["vehicle_number"].strip().upper(),
                 request.form["vehicle_type"], request.form.get("vehicle_model") or None),
                fetch="none", commit=True)
            flash("Vehicle added.")
        except Error:
            flash("Could not add vehicle. Vehicle number may already exist.")
        return redirect(url_for("vehicle_list"))
    vehicles = run("SELECT * FROM Vehicles WHERE user_id=%s ORDER BY vehicle_id DESC", (session["user_id"],))
    return render_template("vehicles.html", vehicles=vehicles)

@app.route("/vehicles/edit/<int:vehicle_id>", methods=["GET", "POST"])
@user_required
def edit_vehicle(vehicle_id):
    if request.method == "POST":
        try:
            run("""UPDATE Vehicles SET vehicle_number=%s,vehicle_type=%s,vehicle_model=%s
                   WHERE vehicle_id=%s AND user_id=%s""",
                (request.form["vehicle_number"].strip().upper(),
                 request.form["vehicle_type"].strip(),
                 request.form.get("vehicle_model") or None,
                 vehicle_id, session["user_id"]),
                fetch="none", commit=True)
            flash("Vehicle updated.")
            return redirect(url_for("vehicle_list"))
        except Error:
            flash("Could not update vehicle. Vehicle number may already exist.")
    vehicle = run("""SELECT * FROM Vehicles
                     WHERE vehicle_id=%s AND user_id=%s""",
                  (vehicle_id, session["user_id"]), "one")
    if not vehicle:
        abort(404)
    return render_template("edit_vehicle.html", vehicle=vehicle)

@app.route("/vehicles/delete/<int:vehicle_id>", methods=["POST"])
@user_required
def delete_vehicle(vehicle_id):
    try:
        used = run("SELECT booking_id FROM Bookings WHERE vehicle_id=%s LIMIT 1", (vehicle_id,), "one")
        if used: flash("Cannot delete a vehicle that has booking history.")
        else:
            run("DELETE FROM Vehicles WHERE vehicle_id=%s AND user_id=%s",
                (vehicle_id, session["user_id"]), fetch="none", commit=True)
            flash("Vehicle deleted.")
    except Error: flash("Could not delete vehicle.")
    return redirect(url_for("vehicle_list"))

@app.route("/slots")
def slot_list():
    try:
        search = request.args.get("q", "").strip()
        if search:
            like = f"%{search}%"
            slots = run("""SELECT * FROM ParkingSlots
                           WHERE slot_number LIKE %s OR slot_type LIKE %s OR status LIKE %s
                           ORDER BY slot_number""",
                        (like, like, like))
        else:
            slots = run("SELECT * FROM ParkingSlots ORDER BY slot_number")
        vehicles = run("SELECT vehicle_id,vehicle_number,vehicle_type FROM Vehicles WHERE user_id=%s",
                       (session["user_id"],)) if session.get("user_id") else []
        return render_template("slots.html", slots=slots, vehicles=vehicles, search=search)
    except Error:
        flash("Could not load slots. Check database connection.")
        return render_template("slots.html", slots=[], vehicles=[], search="")

@app.route("/profile")
@user_required
def profile():
    try:
        user = run("""SELECT name,email,phone,created_at FROM Users
                      WHERE user_id=%s""", (session["user_id"],), "one")
        if not user:
            abort(404)
        return render_template("profile.html", profile=user)
    except Error:
        flash("Could not load profile.")
        return render_template("profile.html", profile=None)

@app.route("/book/<int:slot_id>", methods=["POST"])
@user_required
def book_slot(slot_id):
    try:
        start = datetime.fromisoformat(request.form["start_time"])
        end = datetime.fromisoformat(request.form["end_time"])
        vehicle_id = int(request.form["vehicle_id"])
        if end <= start:
            flash("End time must be later than start time.")
            return redirect(url_for("slot_list"))
        conn = connect()
        cur = conn.cursor(dictionary=True)
        try:
            conn.start_transaction()
            cur.execute("SELECT vehicle_id FROM Vehicles WHERE vehicle_id=%s AND user_id=%s",
                        (vehicle_id, session["user_id"]))
            if not cur.fetchone():
                conn.rollback(); flash("Choose one of your registered vehicles."); return redirect(url_for("slot_list"))
            cur.execute("SELECT status,hourly_rate FROM ParkingSlots WHERE slot_id=%s FOR UPDATE", (slot_id,))
            slot = cur.fetchone()
            if not slot or slot["status"] != "Available":
                conn.rollback(); flash("This slot is not available."); return redirect(url_for("slot_list"))
            cur.execute("""SELECT booking_id FROM Bookings WHERE slot_id=%s AND booking_status='Confirmed'
                           AND start_time < %s AND end_time > %s LIMIT 1""", (slot_id, end, start))
            if cur.fetchone():
                conn.rollback(); flash("This slot is already booked for that time."); return redirect(url_for("slot_list"))
            amount = round(float(slot["hourly_rate"]) * (end-start).total_seconds()/3600, 2)
            cur.execute("""INSERT INTO Bookings(user_id,vehicle_id,slot_id,start_time,end_time,total_amount,booking_status)
                           VALUES(%s,%s,%s,%s,%s,%s,'Confirmed')""",
                        (session["user_id"], vehicle_id, slot_id, start, end, amount))
            cur.execute("UPDATE ParkingSlots SET status='Occupied' WHERE slot_id=%s", (slot_id,))
            conn.commit()
            flash(f"Booking confirmed. Amount: ₹{amount:.2f}")
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close(); conn.close()
    except (ValueError, KeyError):
        flash("Enter valid vehicle and booking times.")
    except Error:
        app.logger.exception("Booking failed")
        flash("Booking failed. Check database connection and table structure.")
    return redirect(url_for("my_bookings"))

@app.route("/my-bookings")
@user_required
def my_bookings():
    try:
        rows = run("""SELECT b.*,p.slot_number,v.vehicle_number FROM Bookings b
                      JOIN ParkingSlots p ON p.slot_id=b.slot_id
                      JOIN Vehicles v ON v.vehicle_id=b.vehicle_id
                      WHERE b.user_id=%s ORDER BY b.created_at DESC""", (session["user_id"],))
        return render_template("bookings.html", bookings=rows)
    except Error:
        flash("Could not load bookings.")
        return render_template("bookings.html", bookings=[])

@app.route("/cancel/<int:booking_id>", methods=["POST"])
@user_required
def cancel_booking(booking_id):
    try:
        conn = connect()
        cur = conn.cursor(dictionary=True)
        try:
            conn.start_transaction()
            cur.execute("""SELECT slot_id FROM Bookings
                           WHERE booking_id=%s AND user_id=%s AND booking_status='Confirmed'
                           FOR UPDATE""", (booking_id, session["user_id"]))
            booking = cur.fetchone()
            if booking:
                cur.execute("UPDATE Bookings SET booking_status='Cancelled' WHERE booking_id=%s",
                            (booking_id,))
                cur.execute("""UPDATE ParkingSlots SET status='Available'
                               WHERE slot_id=%s
                               AND NOT EXISTS (
                                   SELECT 1 FROM Bookings
                                   WHERE slot_id=%s AND booking_status='Confirmed'
                               )""", (booking["slot_id"], booking["slot_id"]))
                conn.commit()
                flash("Booking cancelled and slot released.")
            else:
                conn.rollback()
                flash("Booking was not found or is already cancelled.")
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()
    except Error:
        flash("Could not cancel booking.")
    return redirect(url_for("my_bookings"))

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        expected_user = os.getenv("ADMIN_USERNAME", "admin")
        expected_pass = os.getenv("ADMIN_PASSWORD", "")
        if expected_pass and request.form.get("username") == expected_user and request.form.get("password") == expected_pass:
            session.clear(); session["is_admin"] = True
            return redirect(url_for("admin"))
        flash("Invalid admin login. Configure ADMIN_PASSWORD first.")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def admin():
    try:
        slots = run("SELECT * FROM ParkingSlots ORDER BY slot_number")
        bookings = run("""SELECT b.*,u.name,v.vehicle_number,p.slot_number FROM Bookings b
                          JOIN Users u ON u.user_id=b.user_id
                          JOIN Vehicles v ON v.vehicle_id=b.vehicle_id
                          JOIN ParkingSlots p ON p.slot_id=b.slot_id
                          ORDER BY b.created_at DESC""")
        total_users = run("SELECT COUNT(*) n FROM Users", fetch="one")["n"]
        total_vehicles = run("SELECT COUNT(*) n FROM Vehicles", fetch="one")["n"]
        total_slots = run("SELECT COUNT(*) n FROM ParkingSlots", fetch="one")["n"]
        available_slots = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Available'", fetch="one")["n"]
        occupied_slots = run("SELECT COUNT(*) n FROM ParkingSlots WHERE status='Occupied'", fetch="one")["n"]
        confirmed = run("SELECT COUNT(*) n FROM Bookings WHERE booking_status='Confirmed'", fetch="one")["n"]
        cancelled = run("SELECT COUNT(*) n FROM Bookings WHERE booking_status='Cancelled'", fetch="one")["n"]
        return render_template("admin.html", slots=slots, bookings=bookings,
                               total_users=total_users, total_vehicles=total_vehicles,
                               total_slots=total_slots, available_slots=available_slots,
                               occupied_slots=occupied_slots, confirmed=confirmed,
                               cancelled=cancelled)
    except Error:
        flash("Could not load admin data.")
        return render_template("admin.html", slots=[], bookings=[],
                               total_users=0, total_vehicles=0, total_slots=0,
                               available_slots=0, occupied_slots=0,
                               confirmed=0, cancelled=0)

@app.route("/admin/slots/add", methods=["POST"])
@admin_required
def add_slot():
    try:
        rate = float(request.form["hourly_rate"])
        if rate < 0: raise ValueError()
        run("""INSERT INTO ParkingSlots(slot_number,slot_type,status,hourly_rate)
               VALUES(%s,%s,'Available',%s)""",
            (request.form["slot_number"].strip().upper(), request.form["slot_type"], rate),
            fetch="none", commit=True)
        flash("Slot added.")
    except ValueError: flash("Enter a valid hourly rate.")
    except Error: flash("Could not add slot. Slot number may already exist.")
    return redirect(url_for("admin"))

@app.route("/admin/slots/edit/<int:slot_id>", methods=["GET", "POST"])
@admin_required
def edit_slot(slot_id):
    if request.method == "POST":
        try:
            rate = float(request.form["hourly_rate"])
            status = request.form["status"]
            if rate < 0 or status not in ("Available", "Occupied", "Maintenance"): raise ValueError()
            run("""UPDATE ParkingSlots SET slot_number=%s,slot_type=%s,status=%s,hourly_rate=%s
                   WHERE slot_id=%s""",
                (request.form["slot_number"].strip().upper(), request.form["slot_type"], status, rate, slot_id),
                fetch="none", commit=True)
            flash("Slot updated.")
            return redirect(url_for("admin"))
        except ValueError: flash("Enter valid slot details.")
        except Error: flash("Could not update slot. Check duplicate slot number.")
    slot = run("SELECT * FROM ParkingSlots WHERE slot_id=%s", (slot_id,), "one")
    if not slot: abort(404)
    return render_template("edit_slot.html", slot=slot)

@app.route("/admin/slots/delete/<int:slot_id>", methods=["POST"])
@admin_required
def delete_slot(slot_id):
    try:
        active = run("SELECT booking_id FROM Bookings WHERE slot_id=%s AND booking_status='Confirmed' LIMIT 1",
                     (slot_id,), "one")
        if active: flash("Cannot delete a slot with a confirmed booking.")
        else:
            run("DELETE FROM ParkingSlots WHERE slot_id=%s", (slot_id,), fetch="none", commit=True)
            flash("Slot deleted. Historical foreign-key references may prevent deletion.")
    except Error: flash("Could not delete slot because it may be referenced by booking history.")
    return redirect(url_for("admin"))

@app.errorhandler(404)
def missing(_): return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(debug=True)
