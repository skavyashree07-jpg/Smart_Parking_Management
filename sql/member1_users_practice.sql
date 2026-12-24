
-- SMART PARKING MANAGEMENT SYSTEM
-- MEMBER 1: USERS
-- Database: smart_parking_db

USE smart_parking_db;

-- 1. CREATE USERS TABLE

CREATE TABLE Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. INSERT USERS

INSERT INTO Users (name, email, phone, password)
VALUES
('Rahul', 'rahul@gmail.com', '9876543210', 'hashed_password_1'),
('Priya', 'priya@gmail.com', '9876543211', 'hashed_password_2');

-- 3. DISPLAY USERS

SELECT * FROM Users;

-- 4. UPDATE USER

UPDATE Users
SET phone = '9999999999'
WHERE user_id = 1;

-- 5. DELETE USER (TEST RECORD)

INSERT INTO Users (name, email, phone, password)
VALUES ('Test User', 'test@gmail.com', '9000000000', 'test_password');

DELETE FROM Users
WHERE email = 'test@gmail.com';

-- 6. AGGREGATE: COUNT TOTAL USERS

SELECT COUNT(*) AS total_users
FROM Users;

-- 7. JOIN: USERS WITH VEHICLES
-- Run after Vehicles table is created.

-- SELECT U.name, V.vehicle_number, V.vehicle_type
-- FROM Users U
-- JOIN Vehicles V ON U.user_id = V.user_id;

-- 8. SUBQUERY: USERS WHO HAVE MADE BOOKINGS
-- Run after Bookings table is created.

-- SELECT *
-- FROM Users
-- WHERE user_id IN (
--     SELECT user_id FROM Bookings
-- );
