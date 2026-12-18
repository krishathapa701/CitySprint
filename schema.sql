CREATE DATABASE IF NOT EXISTS citysprint_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE citysprint_db;

CREATE TABLE IF NOT EXISTS users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    role ENUM('customer','driver','admin') NOT NULL,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(190) NOT NULL UNIQUE,
    username VARCHAR(60) NOT NULL UNIQUE,
    phone VARCHAR(25) NOT NULL,
    gender ENUM('Male','Female','Other','Prefer not to say') NOT NULL,
    address VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_role (role)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS driver_profiles (
    user_id BIGINT PRIMARY KEY,
    license_number VARCHAR(80) NOT NULL UNIQUE,
    vehicle_number VARCHAR(40) NOT NULL UNIQUE,
    vehicle_model VARCHAR(100) NOT NULL,
    availability ENUM('Available','Busy','Offline') NOT NULL DEFAULT 'Available',
    CONSTRAINT fk_driver_user FOREIGN KEY (user_id) REFERENCES users(id)
      ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS bookings (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    booking_code VARCHAR(24) NOT NULL UNIQUE,
    customer_id BIGINT NOT NULL,
    driver_id BIGINT NULL,
    pickup_address VARCHAR(255) NOT NULL,
    dropoff_address VARCHAR(255) NOT NULL,
    pickup_date DATE NOT NULL,
    pickup_time TIME NOT NULL,
    passengers TINYINT UNSIGNED NOT NULL DEFAULT 1,
    vehicle_type ENUM('Mini','Sedan','SUV','Premium') NOT NULL DEFAULT 'Sedan',
    estimated_fare DECIMAL(10,2) NOT NULL,
    payment_method ENUM('Cash','Online') NOT NULL DEFAULT 'Cash',
    status ENUM('Requested','Assigned','Accepted','In Progress','Completed','Cancelled')
      NOT NULL DEFAULT 'Requested',
    notes VARCHAR(500) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_booking_customer FOREIGN KEY (customer_id) REFERENCES users(id),
    CONSTRAINT fk_booking_driver FOREIGN KEY (driver_id) REFERENCES users(id),
    INDEX idx_booking_status (status),
    INDEX idx_booking_customer (customer_id),
    INDEX idx_booking_driver (driver_id),
    INDEX idx_booking_date (pickup_date)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS booking_events (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    booking_id BIGINT NOT NULL,
    actor_id BIGINT NULL,
    event_name VARCHAR(60) NOT NULL,
    event_note VARCHAR(255) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_event_booking FOREIGN KEY (booking_id) REFERENCES bookings(id)
      ON DELETE CASCADE,
    CONSTRAINT fk_event_actor FOREIGN KEY (actor_id) REFERENCES users(id)
      ON DELETE SET NULL
) ENGINE=InnoDB;
