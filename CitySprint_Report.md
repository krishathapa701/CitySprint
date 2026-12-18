# CitySprint — Taxi Booking System
## Project Technical Report

**Project type:** Desktop application  
**Application name:** CitySprint  
**Programming language:** Python  
**GUI framework:** CustomTkinter (built on Tkinter)  
**Database:** MySQL  
**Database administration:** MySQL Workbench  

---

## 1. Introduction

CitySprint is a desktop taxi booking and trip management system intended to organize the interaction between customers, drivers and administrators. The system replaces informal booking records and manual driver coordination with structured customer bookings, centralized trip records and controlled driver assignment.

The design follows the broad three-role workflow in the supplied Taxi Booking System reference: customers register, log in, book and view rides; drivers register, log in and view allocated trips; administrators review bookings, manage users and assign trips. CitySprint implements that workflow with a new interface and an updated relational database.

## 2. Problem statement

A manual taxi booking process can lead to:
- Booking information being recorded in notebooks or scattered messages.
- Difficulty checking previous bookings.
- Delays when identifying an available driver.
- Unclear ownership of a trip assignment.
- Limited visibility of trip status for customers and operators.
- Repeated entry of customer and driver information.

CitySprint centralizes the booking data and provides separate screens and permissions for each user role.

## 3. Project objectives

1. Provide separate customer, driver and administrator access.
2. Collect complete customer and driver registration details.
3. Allow customers to request taxi bookings and view their history.
4. Allow administrators to view bookings and assign available drivers.
5. Allow drivers to accept, start and complete assigned trips.
6. Store account, booking and assignment information in MySQL.
7. Provide a consistent, easy-to-navigate desktop GUI.
8. Protect account passwords using salted password hashing.

## 4. Functional requirements

| ID | Actor | Requirement |
|---|---|---|
| FR-01 | Customer | Register with full name, email, username, phone, gender, address and password. |
| FR-02 | Driver | Register with personal details, license and vehicle information. |
| FR-03 | All | Sign in using email or username and password. |
| FR-04 | Customer | Create a taxi booking with pickup, destination, date, time, passengers and vehicle type. |
| FR-05 | Customer | View personal booking history and status. |
| FR-06 | Customer | Cancel a booking while it remains Requested. |
| FR-07 | Customer/Driver | View and edit profile information. |
| FR-08 | Admin | View all bookings and booking status. |
| FR-09 | Admin | View all customers and drivers. |
| FR-10 | Admin | Assign an available driver to an eligible booking. |
| FR-11 | Driver | View assigned trips and customer journey details. |
| FR-12 | Driver | Accept, start and complete a trip in sequence. |
| FR-13 | Driver | Set availability to Available or Offline subject to active-trip rules. |
| FR-14 | Admin | Activate or deactivate customer and driver accounts. |
| FR-15 | Admin | Register new drivers. |

## 5. Non-functional requirements

- **Usability:** consistent navigation, labels and form layouts.
- **Performance:** local database operations should return promptly for normal coursework/demo datasets.
- **Security:** passwords are hashed; SQL uses parameters; user roles are checked at authentication.
- **Integrity:** foreign keys, unique constraints and transactions protect related records.
- **Maintainability:** database, security, business logic and GUI are separated into modules.
- **Portability:** intended for Windows/macOS/Linux systems with Python, Tkinter support and MySQL connectivity.

## 6. Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Application logic | Python 3 | Validation, authentication and booking workflow |
| Desktop interface | CustomTkinter / Tkinter | Forms, navigation, dashboards and tables |
| Database | MySQL | Persistent user, driver and booking data |
| DB connector | mysql-connector-python | Python-to-MySQL communication |
| DB administration | MySQL Workbench | Create, inspect and query the database |
| Image support | Pillow | Load the realistic CitySprint vehicle image |
| Configuration | python-dotenv | Load database credentials from `.env` |
| Password security | PBKDF2-HMAC-SHA256 | Salted password hashing |

### Why this stack?
Python provides a readable implementation language. Tkinter-based CustomTkinter supports a native desktop interface. MySQL provides relational tables, constraints and transactions. MySQL Workbench gives a graphical way to inspect and administer the database.

## 7. System architecture

```text
┌─────────────────────────────────────────────┐
│          CitySprint Desktop GUI             │
│  Login / Registration / Customer / Driver   │
│              / Admin Dashboards             │
│             CustomTkinter                   │
└──────────────────────┬──────────────────────┘
                       │ User actions
                       ▼
┌─────────────────────────────────────────────┐
│              Application Layer              │
│         app.py  +  services.py               │
│ Authentication, validation, booking,        │
│ driver assignment and trip status workflow  │
└──────────────────────┬──────────────────────┘
                       │ SQL queries / transactions
                       ▼
┌─────────────────────────────────────────────┐
│              Database Layer                 │
│            db.py / MySQL Connector           │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│                 MySQL                       │
│ users | driver_profiles | bookings           │
│              booking_events                  │
└─────────────────────────────────────────────┘
```

### How communication works
1. A user enters information in a CustomTkinter form.
2. The GUI validates basic input and calls a service function.
3. The service function applies business rules and uses `db.py` to open a MySQL connection.
4. MySQL executes parameterized SQL statements.
5. The service returns the result to the GUI.
6. The GUI refreshes the dashboard or displays a success/error message.

The application uses a direct desktop-to-MySQL connection for a local coursework setup. It does not use a REST API because the selected architecture is a desktop Tkinter application, not a web client/server application.

## 8. Database design

### 8.1 Tables

**users**
- `id` — primary key
- `role` — customer, driver or admin
- `full_name`, `email`, `username`, `phone`
- `gender`, `address`
- `password_hash`
- `is_active`, `created_at`

**driver_profiles**
- `user_id` — primary key and foreign key to users
- `license_number`
- `vehicle_number`
- `vehicle_model`
- `availability`

**bookings**
- `id` — primary key
- `booking_code` — unique booking reference
- `customer_id` — foreign key to users
- `driver_id` — nullable foreign key to users
- `pickup_address`, `dropoff_address`
- `pickup_date`, `pickup_time`
- `passengers`, `vehicle_type`
- `estimated_fare`, `payment_method`
- `status`, `notes`, timestamps

**booking_events**
- `id` — primary key
- `booking_id` — foreign key to bookings
- `actor_id` — nullable foreign key to users
- `event_name`, `event_note`, `created_at`

### 8.2 Relationships

- One customer can create many bookings (1:M).
- One driver can be assigned many bookings over time (1:M).
- Each booking belongs to one customer.
- A booking can have zero or one assigned driver at a time.
- A booking can have many event records (1:M).
- Each driver profile belongs to one user account (1:1).

### 8.3 ER diagram

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : creates
    USERS o|--o{ BOOKINGS : drives
    USERS ||--o| DRIVER_PROFILES : has
    BOOKINGS ||--o{ BOOKING_EVENTS : records
    USERS o|--o{ BOOKING_EVENTS : performs

    USERS {
        bigint id PK
        enum role
        varchar full_name
        varchar email UK
        varchar username UK
        varchar phone
        varchar gender
        varchar address
        varchar password_hash
        boolean is_active
    }
    DRIVER_PROFILES {
        bigint user_id PK,FK
        varchar license_number UK
        varchar vehicle_number UK
        varchar vehicle_model
        enum availability
    }
    BOOKINGS {
        bigint id PK
        varchar booking_code UK
        bigint customer_id FK
        bigint driver_id FK
        varchar pickup_address
        varchar dropoff_address
        date pickup_date
        time pickup_time
        decimal estimated_fare
        enum status
    }
    BOOKING_EVENTS {
        bigint id PK
        bigint booking_id FK
        bigint actor_id FK
        varchar event_name
        timestamp created_at
    }
```

## 9. Booking workflow

```mermaid
flowchart TD
    A([Start]) --> B[Customer signs in]
    B --> C[Enter pickup and destination]
    C --> D[Select date, time and vehicle]
    D --> E[Submit booking]
    E --> F[Booking status: Requested]
    F --> G[Admin reviews request]
    G --> H[Admin selects available driver]
    H --> I[Booking status: Assigned]
    I --> J[Driver accepts trip]
    J --> K[Status: Accepted]
    K --> L[Driver starts trip]
    L --> M[Status: In Progress]
    M --> N[Driver completes trip]
    N --> O[Status: Completed]
    O --> P[Driver availability: Available]
    P --> Q([End])
```

## 10. Role-based interface

### Customer screens
- Login
- Customer registration
- Customer overview dashboard
- Book a ride
- My bookings
- Profile

### Driver screens
- Driver registration
- Login
- Driver overview
- Assigned trips
- Profile and availability

### Admin screens
- Admin login
- Operations overview
- All bookings
- Assign trips
- Customers
- Drivers
- Register driver

The visual theme uses deep green, muted mint, white surfaces, rounded cards and a realistic vehicle photograph. The layout is designed to remain consistent across role dashboards.

## 11. Booking status rules

| Current status | Actor/action | Next status |
|---|---|---|
| Requested | Admin assigns driver | Assigned |
| Assigned | Driver accepts | Accepted |
| Accepted | Driver starts trip | In Progress |
| In Progress | Driver completes trip | Completed |
| Requested | Customer cancels | Cancelled |

Driver availability changes to Busy after assignment and returns to Available when the trip is completed. A driver cannot switch Offline while a trip is active.

## 12. Fare estimation

The prototype uses a transparent base estimate by vehicle category:

| Vehicle | Base estimate |
|---|---:|
| Mini | NPR 350 |
| Sedan | NPR 500 |
| SUV | NPR 850 |
| Premium | NPR 1,200 |

The estimate is not calculated from road distance. A live fare requires a routing provider and a defined per-distance pricing model.

## 13. Validation and security

- Mandatory fields are checked before account creation.
- Email and phone formats receive basic validation in the GUI.
- Passwords must contain at least eight characters.
- Passwords are salted and hashed using PBKDF2-HMAC-SHA256.
- SQL statements use placeholders rather than string concatenation.
- Unique constraints prevent duplicate email, username, driver license and vehicle registration.
- Booking assignment and trip status updates use database transactions.
- Admin access is not available through public registration.

## 14. Testing plan

| Test ID | Test | Expected result |
|---|---|---|
| CS-01 | Register a customer with valid details | Account is created |
| CS-02 | Register a driver with license and vehicle details | User and driver profile are created |
| CS-03 | Register using an existing email | Duplicate is rejected |
| CS-04 | Sign in with incorrect password | Access is denied |
| CS-05 | Customer submits a valid ride request | Booking is saved with Requested status |
| CS-06 | Customer submits identical pickup and destination | Validation error appears |
| CS-07 | Admin assigns an available driver | Booking becomes Assigned and driver becomes Busy |
| CS-08 | Driver accepts an assigned trip | Status becomes Accepted |
| CS-09 | Driver starts an accepted trip | Status becomes In Progress |
| CS-10 | Driver completes an active trip | Status becomes Completed and driver becomes Available |
| CS-11 | Customer cancels a Requested booking | Status becomes Cancelled |
| CS-12 | Customer attempts to cancel an assigned booking | Cancellation is rejected |
| CS-13 | Driver tries to go Offline during an active trip | Operation is rejected |
| CS-14 | Deactivated user attempts login | Access is denied |

**Testing note:** These are the project test cases and expected outcomes. Record actual outcomes only after executing the application against your configured MySQL server.

## 15. Installation and execution

1. Install Python 3.10+, MySQL Server, MySQL Workbench and VS Code.
2. Extract the project folder and open it in VS Code.
3. Create a virtual environment and install `requirements.txt`.
4. Copy `.env.example` to `.env` and configure MySQL credentials.
5. Run `python setup_admin.py` to create the first admin.
6. Run `python app.py`.
7. Register customers and drivers through the login screen.

## 16. Limitations and future enhancements

Current prototype limitations:
- No GPS or live vehicle tracking.
- No real payment gateway.
- No SMS or email notification integration.
- No distance-based fare calculation.
- MySQL must be reachable from the desktop application.

Potential future work:
- Integrate a mapping and route-distance service.
- Add live driver location updates.
- Add payment gateway and receipts.
- Add booking notifications.
- Add reporting, exports and database backup automation.
- Add an API layer if the system later needs mobile or web clients.

## 17. Conclusion

CitySprint provides a structured desktop taxi booking workflow for customers, drivers and administrators. It supports account registration, authentication, booking creation, booking history, driver assignment, trip status updates and profile management. Python and Tkinter-based CustomTkinter provide the interface and application logic, while MySQL stores persistent data and enforces relationships. The project is suitable as a local academic prototype and can be expanded with mapping, notifications and payment services.

## 18. Reference

Shrestha, P. (2024). *Assignment 2 – Taxi Booking System*. Mathematics and Concepts for Computational Thinking, Unit CIS093-1. Supplied reference PDF (118 pages). Used as a functional and documentation reference for the three-role workflow, requirements, GUI sections, database design and booking assignment concept.
