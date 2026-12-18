# CitySprint — Taxi Booking Desktop System

A Python desktop taxi booking application using **CustomTkinter (Tkinter-based GUI)** and **MySQL**. The project is inspired by the three-role workflow in the supplied Taxi Booking System reference PDF, with a new CitySprint identity, redesigned interface, role separation, safer password storage, transactional driver assignment and booking status workflow.

## Features

### Customer
- Separate customer registration with name, email, username, phone, gender, address and password.
- Login and profile editing.
- Create a booking with pickup, destination, date, time, passengers, vehicle type, payment method and notes.
- View booking history, fare estimate, driver details and booking status.
- Cancel a booking while it is still `Requested`.

### Driver
- Separate driver registration with personal details, license number, vehicle registration and model.
- Login and profile editing.
- View assigned trips and customer contact/journey details.
- Accept, start and complete assigned trips in sequence.
- Set availability to Available or Offline (cannot go Offline during an active trip).

### Admin
- Secure admin login; first admin is provisioned with setup_admin.py, and authenticated admins can register additional admins from the dashboard.
- View overview statistics and all bookings.
- Assign an available driver to a requested booking.
- View all customers and drivers.
- Activate/deactivate customer and driver accounts.
- Register new drivers.

### Security and data integrity
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, not plain text.
- Role-based login and account active checks.
- Parameterized SQL queries.
- Foreign keys and indexes.
- Transactional assignment and trip status changes.
- Booking event history.

## Technology stack
- Python 3.10+
- CustomTkinter (Tkinter desktop GUI)
- MySQL Server 8+
- MySQL Workbench (database administration)
- mysql-connector-python
- Pillow
- python-dotenv

## Folder structure

```text
CitySprint/
├── app.py
├── db.py
├── services.py
├── security.py
├── setup_admin.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
├── CitySprint_Report.md
└── assets/
    └── citysprint_hero.png
```

## Run in VS Code on Windows

### 1. Install prerequisites
1. Install Python 3.10 or later.
2. Install MySQL Server and MySQL Workbench (Community Edition is fine).
3. Install Visual Studio Code and the Python extension.
4. During MySQL setup, remember the root password and keep the MySQL service running.

### 2. Open the project
1. Extract `CitySprint.zip`.
2. In VS Code choose **File → Open Folder** and select the `CitySprint` folder.
3. Open Terminal → New Terminal.

### 3. Create and activate a virtual environment

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt terminal instead:

```bat
.venv\Scripts\activate.bat
```

### 4. Install Python packages

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure MySQL credentials
1. In VS Code, copy `.env.example` and rename the copy to `.env`.
2. Open `.env` and enter your MySQL connection details. Example:

```ini
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_actual_mysql_root_password
DB_NAME=citysprint_db
```

Do not add quotation marks around values unless they are part of the password. Do not share the `.env` file.

### 6. Verify MySQL Workbench connection
1. Open MySQL Workbench.
2. Click the local MySQL connection (often named `Local instance MySQL80`).
3. Enter the same password used in `.env`.
4. If it connects, the server is running and credentials are valid.
5. The application creates `citysprint_db` and its tables automatically on first launch. You can also open `schema.sql` in Workbench and execute it manually.

### 7. Create the first admin account
In VS Code terminal, with the virtual environment activated:

```powershell
python setup_admin.py
```

Enter the admin name, email, username, phone and password when prompted. The setup script creates the first admin and will not overwrite an existing admin. Additional admins can be registered by a signed-in administrator.

### 8. Start CitySprint

```powershell
python app.py
```

Sign in using the admin account created in step 7. Customers and drivers can create accounts from the login screen.

## MySQL Workbench manual setup (optional)
1. Open Workbench and connect to your local server.
2. Choose **File → Open SQL Script** and select `schema.sql`.
3. Click the lightning-bolt Execute button.
4. Refresh the Schemas panel. You should see `citysprint_db`.
5. Return to VS Code and run `python setup_admin.py`.

The app also runs the schema initialization on startup, so manual execution is optional.

## Booking workflow
1. Customer registers and signs in.
2. Customer submits a ride request. The booking receives a unique `CS-XXXXXXXX` reference and status `Requested`.
3. Admin opens **Assign trips**, selects the booking and chooses an available driver.
4. Booking becomes `Assigned`; driver availability becomes `Busy`.
5. Driver accepts (`Accepted`), starts (`In Progress`) and completes (`Completed`) the trip.
6. On completion, driver availability returns to `Available`.
7. Customer can review the status and assigned driver under **My bookings**.

## Fare estimate
Current fare estimates are fixed base estimates in NPR by vehicle category:
- Mini: NPR 350
- Sedan: NPR 500
- SUV: NPR 850
- Premium: NPR 1,200

This is a demonstration estimate, not a live route-distance calculation. Change the `FARES` mapping in `services.py` to suit your project brief. A production fare quote would require a routing/distance provider and configured pricing rules.

## Run the included logic tests

```powershell
python -m unittest test_core -v
```

These tests cover password hashing, fare estimates and booking reference generation. Database integration still needs to be checked on the MySQL server configured on your computer.

## Troubleshooting
- **Can't connect to MySQL:** confirm MySQL Server service is running; check host, port, username and password in `.env`.
- **Access denied for user:** test the same username/password in Workbench. Update `.env` to match.
- **Module not found:** activate `.venv` and run `pip install -r requirements.txt`.
- **Unknown database:** run `python setup_admin.py` or execute `schema.sql` in Workbench.
- **Duplicate email/username/license/vehicle number:** each is unique; use a different value.
- **Window opens then closes:** run `python app.py` from VS Code terminal and read the error message.

## Important scope notes
- This is a local desktop coursework/demo system, not a deployed dispatch platform.
- It does not include GPS/live map tracking, SMS/email notifications, payment gateway processing, or route-based distance pricing.
- The Online payment option records the customer's chosen method; it does not charge a card.
- Driver registration is available as requested. Admin accounts are provisioned by the owner, not through public sign-up.
- For real-world use, add audit logging, backups, secure database users with least privilege, HTTPS if remote services are added, stronger operational monitoring and privacy/legal review.
