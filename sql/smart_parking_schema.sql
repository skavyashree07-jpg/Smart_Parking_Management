-- Smart Parking Management: consolidated schema
-- Run this script once in MySQL Workbench or the MySQL command line.
CREATE DATABASE IF NOT EXISTS smart_parking_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE smart_parking_db;

CREATE TABLE IF NOT EXISTS Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(15) NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Vehicles (
    vehicle_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    vehicle_number VARCHAR(20) NOT NULL UNIQUE,
    vehicle_type VARCHAR(30) NOT NULL,
    vehicle_model VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_vehicles_user FOREIGN KEY (user_id)
      REFERENCES Users(user_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    INDEX idx_vehicles_user (user_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ParkingSlots (
    slot_id INT AUTO_INCREMENT PRIMARY KEY,
    slot_number VARCHAR(10) NOT NULL UNIQUE,
    slot_type VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Available',
    hourly_rate DECIMAL(8,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_slot_status CHECK (status IN ('Available','Occupied','Maintenance'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    slot_id INT NOT NULL,
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    booking_status VARCHAR(20) NOT NULL DEFAULT 'Confirmed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_user FOREIGN KEY (user_id)
      REFERENCES Users(user_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_bookings_vehicle FOREIGN KEY (vehicle_id)
      REFERENCES Vehicles(vehicle_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_bookings_slot FOREIGN KEY (slot_id)
      REFERENCES ParkingSlots(slot_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_booking_time CHECK (end_time > start_time),
    CONSTRAINT chk_booking_status CHECK (booking_status IN ('Confirmed','Cancelled')),
    INDEX idx_bookings_user (user_id),
    INDEX idx_bookings_slot_status_time (slot_id, booking_status, start_time, end_time)
) ENGINE=InnoDB;

-- Optional starter slots. Safe to run more than once because slot_number is unique.
INSERT IGNORE INTO ParkingSlots (slot_number, slot_type, status, hourly_rate) VALUES
('P01', 'Car', 'Available', 40.00),
('P02', 'Car', 'Available', 40.00),
('P03', 'Bike', 'Available', 20.00);
