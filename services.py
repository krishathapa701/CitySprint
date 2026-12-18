from datetime import date
import secrets
import string
from db import fetch_one, fetch_all, execute, transaction
from security import hash_password, verify_password

FARES = {"Mini": 350.0, "Sedan": 500.0, "SUV": 850.0, "Premium": 1200.0}

def estimate_fare(vehicle_type):
    """Transparent base estimate in NPR; final fare can be confirmed by the operator."""
    return FARES.get(vehicle_type, FARES["Sedan"])

def make_booking_code():
    alphabet = string.ascii_uppercase + string.digits
    return "CS-" + "".join(secrets.choice(alphabet) for _ in range(8))

def register_user(role, data):
    if role not in ("customer", "driver"):
        raise ValueError("Only customer and driver self-registration is available.")
    required = ["full_name", "email", "username", "phone", "gender", "address", "password"]
    if any(not str(data.get(k, "")).strip() for k in required):
        raise ValueError("Please complete all required fields.")
    password_hash = hash_password(data["password"])

    def work(cur):
        cur.execute(
            """INSERT INTO users
            (role, full_name, email, username, phone, gender, address, password_hash)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
            (role, data["full_name"].strip(), data["email"].strip().lower(),
             data["username"].strip(), data["phone"].strip(), data["gender"],
             data["address"].strip(), password_hash)
        )
        user_id = cur.lastrowid
        if role == "driver":
            for key in ("license_number", "vehicle_number", "vehicle_model"):
                if not str(data.get(key, "")).strip():
                    raise ValueError("Driver license and vehicle details are required.")
            cur.execute(
                """INSERT INTO driver_profiles
                (user_id, license_number, vehicle_number, vehicle_model)
                VALUES (%s,%s,%s,%s)""",
                (user_id, data["license_number"].strip(),
                 data["vehicle_number"].strip(), data["vehicle_model"].strip())
            )
        return user_id
    return transaction(work)

def authenticate(identity, password, role):
    user = fetch_one(
        """SELECT id, role, full_name, email, username, phone, gender, address,
                  password_hash, is_active
           FROM users WHERE (email=%s OR username=%s) AND role=%s LIMIT 1""",
        (identity.strip().lower(), identity.strip(), role)
    )
    if not user or not user["is_active"] or not verify_password(password, user["password_hash"]):
        return None
    user.pop("password_hash", None)
    return user

def get_profile(user_id):
    user = fetch_one(
        """SELECT id, role, full_name, email, username, phone, gender, address, created_at
           FROM users WHERE id=%s""", (user_id,)
    )
    if user and user["role"] == "driver":
        driver = fetch_one(
            """SELECT license_number, vehicle_number, vehicle_model, availability
               FROM driver_profiles WHERE user_id=%s""", (user_id,)
        )
        user.update(driver or {})
    return user

def update_profile(user_id, data):
    execute(
        """UPDATE users SET full_name=%s, email=%s, phone=%s, gender=%s, address=%s
           WHERE id=%s""",
        (data["full_name"].strip(), data["email"].strip().lower(),
         data["phone"].strip(), data["gender"], data["address"].strip(), user_id)
    )
    if data.get("role") == "driver":
        execute(
            """UPDATE driver_profiles SET license_number=%s, vehicle_number=%s,
               vehicle_model=%s WHERE user_id=%s""",
            (data["license_number"].strip(), data["vehicle_number"].strip(),
             data["vehicle_model"].strip(), user_id)
        )

def create_booking(customer_id, data):
    if not data["pickup_address"].strip() or not data["dropoff_address"].strip():
        raise ValueError("Pickup and destination are required.")
    if data["pickup_address"].strip().lower() == data["dropoff_address"].strip().lower():
        raise ValueError("Pickup and destination must be different.")
    from datetime import date as _date
    if _date.fromisoformat(data["pickup_date"]) < _date.today():
        raise ValueError("Pickup date cannot be in the past.")
    fare = estimate_fare(data["vehicle_type"])
    code = make_booking_code()
    booking_id = execute(
        """INSERT INTO bookings
        (booking_code, customer_id, pickup_address, dropoff_address, pickup_date,
         pickup_time, passengers, vehicle_type, estimated_fare, payment_method, notes)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (code, customer_id, data["pickup_address"].strip(), data["dropoff_address"].strip(),
         data["pickup_date"], data["pickup_time"], int(data["passengers"]),
         data["vehicle_type"], fare, data["payment_method"], data.get("notes", "").strip())
    )
    execute(
        "INSERT INTO booking_events (booking_id, actor_id, event_name, event_note) VALUES (%s,%s,%s,%s)",
        (booking_id, customer_id, "Requested", "Customer created the booking")
    )
    return code, fare

def customer_bookings(customer_id):
    return fetch_all(
        """SELECT b.*, d.full_name AS driver_name, d.phone AS driver_phone
           FROM bookings b LEFT JOIN users d ON d.id=b.driver_id
           WHERE b.customer_id=%s ORDER BY b.created_at DESC""", (customer_id,)
    )

def cancel_booking(customer_id, booking_id):
    def work(cur):
        cur.execute(
            "SELECT status FROM bookings WHERE id=%s AND customer_id=%s FOR UPDATE",
            (booking_id, customer_id)
        )
        row = cur.fetchone()
        if not row:
            raise ValueError("Booking not found.")
        if row["status"] != "Requested":
            raise ValueError("Only bookings that are still Requested can be cancelled by customers.")
        cur.execute("UPDATE bookings SET status='Cancelled' WHERE id=%s", (booking_id,))
        cur.execute(
            "INSERT INTO booking_events (booking_id, actor_id, event_name) VALUES (%s,%s,'Cancelled')",
            (booking_id, customer_id)
        )
    transaction(work)

def admin_stats():
    row = fetch_one(
        """SELECT
          (SELECT COUNT(*) FROM users WHERE role='customer') AS customers,
          (SELECT COUNT(*) FROM driver_profiles) AS drivers,
          (SELECT COUNT(*) FROM bookings) AS bookings,
          (SELECT COUNT(*) FROM bookings WHERE status IN ('Requested','Assigned','Accepted','In Progress')) AS active"""
    )
    return row or {}

def all_bookings():
    return fetch_all(
        """SELECT b.*, c.full_name AS customer_name, c.phone AS customer_phone,
                  d.full_name AS driver_name
           FROM bookings b
           JOIN users c ON c.id=b.customer_id
           LEFT JOIN users d ON d.id=b.driver_id
           ORDER BY b.created_at DESC"""
    )

def all_customers():
    return fetch_all(
        """SELECT id, full_name, email, phone, gender, address, is_active, created_at
           FROM users WHERE role='customer' ORDER BY created_at DESC"""
    )

def all_drivers():
    return fetch_all(
        """SELECT u.id, u.full_name, u.email, u.phone, u.gender, u.address,
                  u.is_active, p.license_number, p.vehicle_number, p.vehicle_model,
                  p.availability
           FROM users u JOIN driver_profiles p ON p.user_id=u.id
           ORDER BY u.created_at DESC"""
    )

def available_drivers():
    return fetch_all(
        """SELECT u.id, u.full_name, u.phone, p.vehicle_model, p.vehicle_number
           FROM users u JOIN driver_profiles p ON p.user_id=u.id
           WHERE u.role='driver' AND u.is_active=1 AND p.availability='Available'
           ORDER BY u.full_name"""
    )

def assign_driver(booking_id, driver_id, admin_id):
    def work(cur):
        cur.execute("SELECT status, driver_id FROM bookings WHERE id=%s FOR UPDATE", (booking_id,))
        booking = cur.fetchone()
        if not booking:
            raise ValueError("Booking not found.")
        if booking["status"] not in ("Requested", "Assigned"):
            raise ValueError("Only requested or assigned bookings can be assigned.")
        cur.execute(
            """SELECT availability FROM driver_profiles
               WHERE user_id=%s FOR UPDATE""", (driver_id,)
        )
        driver = cur.fetchone()
        if not driver or driver["availability"] != "Available":
            raise ValueError("Selected driver is no longer available.")
        if booking["driver_id"]:
            cur.execute(
                "UPDATE driver_profiles SET availability='Available' WHERE user_id=%s",
                (booking["driver_id"],)
            )
        cur.execute(
            "UPDATE bookings SET driver_id=%s, status='Assigned' WHERE id=%s",
            (driver_id, booking_id)
        )
        cur.execute(
            "UPDATE driver_profiles SET availability='Busy' WHERE user_id=%s", (driver_id,)
        )
        cur.execute(
            """INSERT INTO booking_events (booking_id, actor_id, event_name, event_note)
               VALUES (%s,%s,'Assigned','Admin assigned a driver')""",
            (booking_id, admin_id)
        )
    transaction(work)

def driver_bookings(driver_id):
    return fetch_all(
        """SELECT b.*, c.full_name AS customer_name, c.phone AS customer_phone
           FROM bookings b JOIN users c ON c.id=b.customer_id
           WHERE b.driver_id=%s ORDER BY b.pickup_date DESC, b.pickup_time DESC""",
        (driver_id,)
    )

def update_trip_status(booking_id, driver_id, new_status):
    allowed = {"Accepted": ("Assigned",), "In Progress": ("Accepted",), "Completed": ("In Progress",)}
    if new_status not in allowed:
        raise ValueError("Invalid trip status.")
    def work(cur):
        cur.execute(
            "SELECT status FROM bookings WHERE id=%s AND driver_id=%s FOR UPDATE",
            (booking_id, driver_id)
        )
        row = cur.fetchone()
        if not row or row["status"] not in allowed[new_status]:
            raise ValueError("This trip cannot be moved to that status.")
        cur.execute("UPDATE bookings SET status=%s WHERE id=%s", (new_status, booking_id))
        if new_status == "Completed":
            cur.execute(
                "UPDATE driver_profiles SET availability='Available' WHERE user_id=%s",
                (driver_id,)
            )
        cur.execute(
            """INSERT INTO booking_events (booking_id, actor_id, event_name)
               VALUES (%s,%s,%s)""", (booking_id, driver_id, new_status)
        )
    transaction(work)

def set_driver_availability(driver_id, availability):
    if availability not in ("Available", "Offline"):
        raise ValueError("Invalid availability.")
    active = fetch_one(
        """SELECT COUNT(*) AS n FROM bookings
           WHERE driver_id=%s AND status IN ('Assigned','Accepted','In Progress')""",
        (driver_id,)
    )
    if active and active["n"]:
        raise ValueError("Your availability is managed automatically while you have an active trip.")
    execute("UPDATE driver_profiles SET availability=%s WHERE user_id=%s",
            (availability, driver_id))


def register_admin(data, actor_id):
    """Allow an authenticated admin to create another admin account."""
    actor = fetch_one("SELECT role FROM users WHERE id=%s AND is_active=1", (actor_id,))
    if not actor or actor["role"] != "admin":
        raise ValueError("Only an active administrator can create admin accounts.")
    required = ["full_name", "email", "username", "phone", "gender", "address", "password"]
    if any(not str(data.get(k, "")).strip() for k in required):
        raise ValueError("Please complete all required fields.")
    password_hash = hash_password(data["password"])
    return execute(
        """INSERT INTO users
        (role, full_name, email, username, phone, gender, address, password_hash)
        VALUES ('admin',%s,%s,%s,%s,%s,%s,%s)""",
        (data["full_name"].strip(), data["email"].strip().lower(),
         data["username"].strip(), data["phone"].strip(), data["gender"],
         data["address"].strip(), password_hash)
    )

def admin_create_user(role, data):
    if role not in ("customer", "driver"):
        raise ValueError("Unsupported role.")
    return register_user(role, data)

def admin_set_active(user_id, active):
    execute("UPDATE users SET is_active=%s WHERE id=%s AND role IN ('customer','driver')",
            (bool(active), user_id))
