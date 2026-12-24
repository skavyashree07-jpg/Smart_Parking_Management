SMART PARKING MANAGEMENT — INTEGRATED PROJECT
================================================

Selected integration base
-------------------------
The root app.py + templates/ + static/ from
smart_parking_flask_frontend_updated.zip is the main application. It already
contains Flask + MySQL routes for registration/login, vehicles, slots,
bookings, cancellation, and admin slot management.

Member 2's standalone JSON API and Member 4's localStorage website are kept
under reference/ for review. Do not run those as separate servers alongside
the integrated app: they are alternate implementations/demos.

DATABASE SETUP
--------------
1. Open MySQL Workbench.
2. Open sql/smart_parking_schema.sql.
3. Execute the whole script.
4. It creates smart_parking_db and the four shared tables:
   Users, Vehicles, ParkingSlots, Bookings.
5. Three starter parking slots are inserted. No demo users or bookings are
   inserted; register a user through the website.

IMPORTANT SQL STATUS AGREEMENT
------------------------------
The integrated Flask application uses:
  ParkingSlots.status: Available / Occupied / Maintenance
  Bookings.booking_status: Confirmed / Cancelled

Member 4's submitted practice SQL uses 'Booked' in its sample rows. For the
integrated application, use 'Confirmed' consistently. The four original
member SQL files are preserved in sql/*_practice.sql for DBMS query practice;
they are not intended to be executed as one combined setup script.

PYTHON SETUP (Windows PowerShell)
---------------------------------
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

Set database and app settings (replace values):
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"
$env:DB_NAME="smart_parking_db"
$env:DB_PORT="3306"
$env:FLASK_SECRET_KEY="replace-with-a-long-random-secret"
$env:ADMIN_USERNAME="admin"
$env:ADMIN_PASSWORD="choose-a-strong-admin-password"

Run:
python app.py

Open:
http://127.0.0.1:5000

TEST WORKFLOW
-------------
1. Register a new user (passwords are hashed by the app).
2. Log in.
3. Add a vehicle.
4. Open Parking Slots and book an available slot.
5. Open My Bookings and cancel the booking.
6. Confirm the slot returns to Available.
7. Open Admin login using the environment credentials.
8. Add/edit/delete slots and view all bookings.

INTEGRATION NOTES / LIMITATIONS
-------------------------------
- All four modules now use one MySQL database through the integrated Flask app.
- Member 2's standalone API app is not merged as a second backend; its vehicle
  CRUD is already represented by the integrated app's /vehicles routes.
- Member 4's localStorage website is preserved as reference only; the
  integrated templates are connected to MySQL-backed Flask routes.
- Admin credentials are environment-based because Users has no role column.
- The app's slot status is a simple single-state model. A slot marked Occupied
  cannot be booked again until the booking is cancelled. It is not a full
  time-slot scheduler.
- Before real deployment, add CSRF protection, production-grade secret
  management, and review authorization/configuration.
