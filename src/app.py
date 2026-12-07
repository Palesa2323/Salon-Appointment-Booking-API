import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import date, datetime, time, timedelta, timezone
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = Path(app.instance_path) / "salon.sqlite3"

SERVICES = [
    ("Knotless braids", 300),
    ("Wash and blow", 60),
    ("Boho braids", 300),
    ("Tribal braids", 240),
]


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0)
            )
        """)
        db.executemany("""
            INSERT INTO services (name, duration_minutes)
            VALUES (?, ?)
            ON CONFLICT(name) DO NOTHING
        """, SERVICES)
        db.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY,
                service_id INTEGER NOT NULL REFERENCES services(id),
                customer_name TEXT NOT NULL,
                start_at TEXT NOT NULL,
                end_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'confirmed'
                    CHECK (status IN ('confirmed', 'cancelled'))
            )
        """)


@app.get("/services")
def list_services():
    with closing(sqlite3.connect(DB_PATH)) as db:
        db.row_factory = sqlite3.Row
        services = db.execute("""
            SELECT id, name, duration_minutes
            FROM services
            ORDER BY id
        """).fetchall()

    return jsonify([dict(service) for service in services])

SAST = timezone(timedelta(hours=2), name="SAST")


@app.get("/slots")
def list_slots():
    try:
        booking_date = date.fromisoformat(request.args.get("date", ""))
        service_id = int(request.args.get("service_id", ""))
    except ValueError:
        return jsonify(error="Provide a date (YYYY-MM-DD) and a numeric service_id."), 400

    with closing(sqlite3.connect(DB_PATH)) as db:
        while start + duration <= closing_time:
            if start > now and not has_overlap(db, start, start + duration):
                slots.append(start.strftime("%H:%M"))
            start += timedelta(minutes=30)

        

    # Monday is 0 and Sunday is 6.
    if booking_date.weekday() in (0, 6):
        return jsonify(slots=[])

    start = datetime.combine(booking_date, time(9), tzinfo=SAST)
    closing_time = datetime.combine(booking_date, time(18), tzinfo=SAST)
    duration = timedelta(minutes=service[0])
    now = datetime.now(SAST)

    slots = []
    while start + duration <= closing_time:
        if start > now:
            slots.append(start.strftime("%H:%M"))
        start += timedelta(minutes=30)

    return jsonify(slots=slots)

def has_overlap(db, start, end):
    return db.execute(
        """
        SELECT 1 FROM bookings
        WHERE status = 'confirmed' AND start_at < ? AND end_at > ?
        LIMIT 1
        """,
        (end.isoformat(), start.isoformat()),
    ).fetchone() is not None


@app.post("/bookings")
def create_booking():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object."), 400

    name = data.get("customer_name")
    service_id = data.get("service_id")
    if not isinstance(name, str) or not name.strip() or type(service_id) is not int:
        return jsonify(error="Provide a customer name and an integer service ID."), 400

    try:
        start = datetime.strptime(data.get("start_at", ""), "%Y-%m-%dT%H:%M")
        start = start.replace(tzinfo=SAST)
    except (TypeError, ValueError):
        return jsonify(error="Use YYYY-MM-DDTHH:MM for start_at in South African time."), 400

    if start <= datetime.now(SAST):
        return jsonify(error="Choose a future appointment time."), 400

    if start.weekday() not in range(1, 6) or start.minute not in (0, 30):
        return jsonify(error="Choose a Tuesday–Saturday slot on the hour or half hour."), 400

    with closing(sqlite3.connect(DB_PATH)) as db, db:
        service = db.execute(
            "SELECT duration_minutes FROM services WHERE id = ?", (service_id,)
        ).fetchone()
        if service is None:
            return jsonify(error="Service not found."), 404

        end = start + timedelta(minutes=service[0])
        opening = datetime.combine(start.date(), time(9), tzinfo=SAST)
        closing_time = datetime.combine(start.date(), time(18), tzinfo=SAST)
        if start < opening or end > closing_time:
            return jsonify(error="The full appointment must fit between 09:00 and 18:00."), 400

        # Lock writes so two requests cannot reserve overlapping slots.
        db.execute("BEGIN IMMEDIATE")
        if has_overlap(db, start, end):
            return jsonify(error="That time overlaps a confirmed booking."), 409

        booking = db.execute(
            """
            INSERT INTO bookings (service_id, customer_name, start_at, end_at)
            VALUES (?, ?, ?, ?)
            """,
            (service_id, name.strip(), start.isoformat(), end.isoformat()),
        )

    return jsonify(
        id=booking.lastrowid,
        service_id=service_id,
        customer_name=name.strip(),
        start_at=start.isoformat(),
        end_at=end.isoformat(),
        status="confirmed",
    ), 201
    
@app.get("/bookings")
def list_bookings():
    try:
        booking_date = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        return jsonify(error="Provide a date in YYYY-MM-DD format."), 400

    day_start = datetime.combine(booking_date, time.min, tzinfo=SAST)
    next_day = day_start + timedelta(days=1)

    with closing(sqlite3.connect(DB_PATH)) as db:
        db.row_factory = sqlite3.Row
        bookings = db.execute(
            """
            SELECT id, service_id, customer_name, start_at, end_at, status
            FROM bookings
            WHERE start_at >= ? AND start_at < ?
            ORDER BY start_at, id
            """,
            (day_start.isoformat(), next_day.isoformat()),
        ).fetchall()

    return jsonify([dict(booking) for booking in bookings])
init_db()