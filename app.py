
from flask import Flask, render_template, request, redirect, url_for, flash
from database import initialize_database, get_db_connection
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

app = Flask(__name__)
import os

app.secret_key = os.environ.get("SECRET_KEY")

initialize_database()

PARKING_RATES = {
    "Car": Decimal("30.00"),
    "Bike": Decimal("15.00"),
    "Scooter": Decimal("15.00"),
    "Other": Decimal("20.00")
}


def calculate_parking_fee(vehicle_type, entry_time, exit_time):
    """Calculate the fee proportionally using actual elapsed seconds."""
    duration_seconds = max(
        0,
        Decimal(str((exit_time - entry_time).total_seconds()))
    )

    hourly_rate = PARKING_RATES.get(
        vehicle_type, PARKING_RATES["Other"]
    )

    fee = (
        hourly_rate * duration_seconds / Decimal("3600")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    total_minutes = int(duration_seconds // Decimal("60"))
    hours, minutes = divmod(total_minutes, 60)

    return fee, hours, minutes


@app.route("/")
def dashboard():
    connection = get_db_connection()

    total_slots = connection.execute(
        "SELECT COUNT(*) FROM parking_slots"
    ).fetchone()[0]

    occupied_slots = connection.execute(
        "SELECT COUNT(*) FROM parking_slots WHERE status = 'Occupied'"
    ).fetchone()[0]

    available_slots = total_slots - occupied_slots

    total_vehicles = connection.execute(
        "SELECT COUNT(*) FROM vehicles WHERE status = 'Parked'"
    ).fetchone()[0]

    recent_vehicles = connection.execute("""
        SELECT vehicles.*, parking_slots.slot_number
        FROM vehicles
        LEFT JOIN parking_slots ON vehicles.slot_id = parking_slots.id
        ORDER BY vehicles.id DESC
        LIMIT 5
    """).fetchall()

    connection.close()

    return render_template(
        "dashboard.html",
        total_slots=total_slots,
        occupied_slots=occupied_slots,
        available_slots=available_slots,
        total_vehicles=total_vehicles,
        recent_vehicles=recent_vehicles
    )


@app.route("/vehicle-entry", methods=["GET", "POST"])
def vehicle_entry():
    if request.method == "POST":
        registration_number = request.form.get(
            "registration_number", ""
        ).strip().upper()

        vehicle_type = request.form.get("vehicle_type", "")

        if not registration_number or vehicle_type not in PARKING_RATES:
            flash("Please enter valid vehicle details.", "error")
            return redirect(url_for("vehicle_entry"))

        connection = get_db_connection()

        try:
            connection.execute("BEGIN IMMEDIATE")

            existing_vehicle = connection.execute("""
                SELECT id FROM vehicles
                WHERE registration_number = ? AND status = 'Parked'
            """, (registration_number,)).fetchone()

            if existing_vehicle:
                flash("This vehicle is already parked.", "error")
                return redirect(url_for("vehicle_entry"))

            slot = connection.execute("""
                SELECT id, slot_number
                FROM parking_slots
                WHERE status = 'Available'
                ORDER BY id
                LIMIT 1
            """).fetchone()

            if not slot:
                flash("Sorry, the parking lot is full.", "error")
                return redirect(url_for("vehicle_entry"))

            entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            connection.execute("""
                INSERT INTO vehicles
                (registration_number, vehicle_type, slot_id, entry_time, status)
                VALUES (?, ?, ?, ?, 'Parked')
            """, (
                registration_number,
                vehicle_type,
                slot["id"],
                entry_time
            ))

            connection.execute("""
                UPDATE parking_slots
                SET status = 'Occupied'
                WHERE id = ?
            """, (slot["id"],))

            connection.commit()

            flash(
                f"Vehicle registered successfully! Assigned slot: {slot['slot_number']}",
                "success"
            )

        except Exception as error:
            connection.rollback()
            print("Vehicle entry error:", error)
            flash("An error occurred while registering the vehicle.", "error")

        finally:
            connection.close()

        return redirect(url_for("vehicle_entry"))

    return render_template("vehicle_entry.html")


@app.route("/vehicle-exit", methods=["GET", "POST"])
def vehicle_exit():
    vehicle = None
    estimated_fee = None
    duration_label = None
    hourly_rate = None

    if request.method == "POST":
        registration_number = request.form.get(
            "registration_number", ""
        ).strip().upper()

        action = request.form.get("action")
        connection = get_db_connection()

        if action == "search":
            vehicle = connection.execute("""
                SELECT vehicles.*, parking_slots.slot_number
                FROM vehicles
                LEFT JOIN parking_slots ON vehicles.slot_id = parking_slots.id
                WHERE vehicles.registration_number = ?
                AND vehicles.status = 'Parked'
            """, (registration_number,)).fetchone()

            if vehicle:
                entry_time = datetime.strptime(
                    vehicle["entry_time"], "%Y-%m-%d %H:%M:%S"
                )
                now = datetime.now()

                fee, hours, minutes = calculate_parking_fee(
                    vehicle["vehicle_type"], entry_time, now
                )

                estimated_fee = fee
                duration_label = f"{hours} hours, {minutes} minutes"
                hourly_rate = PARKING_RATES.get(
                    vehicle["vehicle_type"], PARKING_RATES["Other"]
                )

            else:
                flash("No currently parked vehicle found.", "error")

            connection.close()

        elif action == "exit":
            try:
                connection.execute("BEGIN IMMEDIATE")

                vehicle = connection.execute("""
                    SELECT vehicles.*, parking_slots.slot_number
                    FROM vehicles
                    LEFT JOIN parking_slots ON vehicles.slot_id = parking_slots.id
                    WHERE vehicles.registration_number = ?
                    AND vehicles.status = 'Parked'
                """, (registration_number,)).fetchone()

                if not vehicle:
                    connection.rollback()
                    flash("Vehicle not found or already exited.", "error")
                    return redirect(url_for("vehicle_exit"))

                entry_time = datetime.strptime(
                    vehicle["entry_time"], "%Y-%m-%d %H:%M:%S"
                )
                exit_time = datetime.now()

                fee, hours, minutes = calculate_parking_fee(
                    vehicle["vehicle_type"], entry_time, exit_time
                )

                exit_time_string = exit_time.strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                connection.execute("""
                    UPDATE vehicles
                    SET exit_time = ?, parking_fee = ?, status = 'Exited'
                    WHERE id = ?
                """, (exit_time_string, float(fee), vehicle["id"]))

                connection.execute("""
                    UPDATE parking_slots
                    SET status = 'Available'
                    WHERE id = ?
                """, (vehicle["slot_id"],))

                connection.commit()

                flash(
                    f"Vehicle exited successfully! "
                    f"Duration: {hours} hours {minutes} minutes. "
                    f"Parking fee: ₹{fee:.2f}",
                    "success"
                )

            except Exception as error:
                connection.rollback()
                print("Vehicle exit error:", error)
                flash("An error occurred while processing vehicle exit.", "error")

            finally:
                connection.close()

            return redirect(url_for("vehicle_exit"))

    return render_template(
        "vehicle_exit.html",
        vehicle=vehicle,
        estimated_fee=estimated_fee,
        duration_label=duration_label,
        hourly_rate=hourly_rate
    )


@app.route("/parking-slots")
def parking_slots():
    connection = get_db_connection()

    slots = connection.execute("""
        SELECT
            parking_slots.id,
            parking_slots.slot_number,
            parking_slots.status,
            vehicles.registration_number,
            vehicles.vehicle_type,
            vehicles.entry_time
        FROM parking_slots
        LEFT JOIN vehicles
            ON parking_slots.id = vehicles.slot_id
            AND vehicles.status = 'Parked'
        ORDER BY parking_slots.id
    """).fetchall()

    connection.close()

    total_slots = len(slots)
    occupied_slots = sum(
        1 for slot in slots if slot["status"] == "Occupied"
    )
    available_slots = total_slots - occupied_slots

    return render_template(
        "parking_slots.html",
        slots=slots,
        total_slots=total_slots,
        occupied_slots=occupied_slots,
        available_slots=available_slots
    )


@app.route("/vehicle-records")
def vehicle_records():
    search = request.args.get("search", "").strip().upper()
    status = request.args.get("status", "All")

    connection = get_db_connection()

    query = """
        SELECT vehicles.*, parking_slots.slot_number
        FROM vehicles
        LEFT JOIN parking_slots
            ON vehicles.slot_id = parking_slots.id
        WHERE 1=1
    """

    parameters = []

    if search:
        query += " AND UPPER(vehicles.registration_number) LIKE ?"
        parameters.append(f"%{search}%")

    if status in ["Parked", "Exited"]:
        query += " AND vehicles.status = ?"
        parameters.append(status)

    query += " ORDER BY vehicles.id DESC"

    records = connection.execute(query, parameters).fetchall()

    total_records = connection.execute(
        "SELECT COUNT(*) FROM vehicles"
    ).fetchone()[0]

    parked_count = connection.execute(
        "SELECT COUNT(*) FROM vehicles WHERE status = 'Parked'"
    ).fetchone()[0]

    exited_count = connection.execute(
        "SELECT COUNT(*) FROM vehicles WHERE status = 'Exited'"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "vehicle_records.html",
        records=records,
        search=search,
        status=status,
        total_records=total_records,
        parked_count=parked_count,
        exited_count=exited_count
    )


if __name__ == "__main__":
    app.run(
    host="0.0.0.0",
    port=5000,
    debug=os.environ.get("FLASK_DEBUG") == "1"
)
