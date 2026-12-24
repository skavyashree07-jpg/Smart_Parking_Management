-- Member 4: Bookings
-- Run after Users, Vehicles and ParkingSlots exist and have sample data.
-- Sample data assumes vehicle_id 1, 2 and slot_id 1, 2, 3 exist.
USE smart_parking_db;

-- 1. CREATE TABLE
CREATE TABLE Bookings (
    booking_id     INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NOT NULL,
    vehicle_id     INT NOT NULL,
    slot_id        INT NOT NULL,
    start_time     DATETIME NOT NULL,
    end_time       DATETIME NOT NULL,
    total_amount   DECIMAL(10,2) NOT NULL,
    booking_status VARCHAR(20) NOT NULL,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES Users(user_id),
    FOREIGN KEY (vehicle_id) REFERENCES Vehicles(vehicle_id),
    FOREIGN KEY (slot_id)    REFERENCES ParkingSlots(slot_id)
);

-- 2. INSERT (user_id is taken from the vehicle, so the owner always matches)
INSERT INTO Bookings (user_id, vehicle_id, slot_id, start_time, end_time, total_amount, booking_status)
SELECT user_id, vehicle_id, 1, '2026-12-06 09:00:00', '2026-12-06 11:00:00', 80.00, 'Booked'
FROM Vehicles WHERE vehicle_id = 1;

INSERT INTO Bookings (user_id, vehicle_id, slot_id, start_time, end_time, total_amount, booking_status)
SELECT user_id, vehicle_id, 2, '2026-12-06 10:00:00', '2026-12-06 13:00:00', 120.00, 'Booked'
FROM Vehicles WHERE vehicle_id = 2;

INSERT INTO Bookings (user_id, vehicle_id, slot_id, start_time, end_time, total_amount, booking_status)
SELECT user_id, vehicle_id, 1, '2026-12-07 09:00:00', '2026-12-07 10:00:00', 40.00, 'Booked'
FROM Vehicles WHERE vehicle_id = 2;

INSERT INTO Bookings (user_id, vehicle_id, slot_id, start_time, end_time, total_amount, booking_status)
SELECT user_id, vehicle_id, 3, '2026-12-08 09:00:00', '2026-12-08 10:00:00', 40.00, 'Booked'
FROM Vehicles WHERE vehicle_id = 1;

UPDATE ParkingSlots SET status = 'Occupied' WHERE slot_id IN (1, 2, 3);

-- 3. SELECT
SELECT * FROM Bookings;

-- 4. UPDATE: cancel the booking just added (slot 3) and free the slot
SET @last_id = LAST_INSERT_ID();
UPDATE Bookings SET booking_status = 'Cancelled' WHERE booking_id = @last_id;
UPDATE ParkingSlots SET status = 'Available' WHERE slot_id = 3;

-- 5. DELETE: remove that test booking
DELETE FROM Bookings WHERE booking_id = @last_id;

-- 6. JOIN: booking details with user, vehicle and slot
SELECT b.booking_id, u.name, v.vehicle_number, p.slot_number,
       b.start_time, b.end_time, b.total_amount, b.booking_status
FROM Bookings b
JOIN Users u        ON b.user_id = u.user_id
JOIN Vehicles v     ON b.vehicle_id = v.vehicle_id
JOIN ParkingSlots p ON b.slot_id = p.slot_id;

-- 7. AGGREGATE: bookings per slot
SELECT p.slot_number, COUNT(b.booking_id) AS total_bookings
FROM ParkingSlots p
LEFT JOIN Bookings b ON p.slot_id = b.slot_id
GROUP BY p.slot_id, p.slot_number;

-- 8. SUBQUERY: bookings costing more than the average
SELECT booking_id, slot_id, total_amount
FROM Bookings
WHERE total_amount > (SELECT AVG(total_amount) FROM Bookings);

-- 9. CONSTRAINT TEST: uncomment and run alone; it should fail (user 999 does not exist)
-- INSERT INTO Bookings (user_id, vehicle_id, slot_id, start_time, end_time, total_amount, booking_status)
-- VALUES (999, 1, 1, '2026-12-09 09:00:00', '2026-12-09 10:00:00', 40.00, 'Booked');
