-- Member 3: ParkingSlots
-- Run after the database is created. Bookings (Member 4) references this table.
-- Sample data creates slot_id 1, 2 and 3 for Member 4's booking script.
USE smart_parking_db;

-- 1. CREATE TABLE
CREATE TABLE ParkingSlots (
    slot_id     INT AUTO_INCREMENT PRIMARY KEY,
    slot_number VARCHAR(10) NOT NULL UNIQUE,
    slot_type   VARCHAR(30) NOT NULL,
    status      VARCHAR(20) NOT NULL,
    hourly_rate DECIMAL(8,2) NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. INSERT sample parking slots
INSERT INTO ParkingSlots (slot_number, slot_type, status, hourly_rate)
VALUES
('P01', 'Car', 'Available', 40.00),
('P02', 'Car', 'Available', 40.00),
('P03', 'Bike', 'Available', 20.00);

-- 3. SELECT
SELECT * FROM ParkingSlots;

-- 4. UPDATE: change the rate of slot P03
UPDATE ParkingSlots
SET hourly_rate = 25.00
WHERE slot_number = 'P03';

-- 5. DELETE: insert and remove a temporary test slot
INSERT INTO ParkingSlots (slot_number, slot_type, status, hourly_rate)
VALUES ('TEST', 'Car', 'Available', 40.00);

DELETE FROM ParkingSlots
WHERE slot_number = 'TEST';

-- 6. AGGREGATE: count parking slots by status
SELECT status, COUNT(*) AS total_slots
FROM ParkingSlots
GROUP BY status;

-- 7. SUBQUERY: find slots with an hourly rate above the average
SELECT slot_id, slot_number, hourly_rate
FROM ParkingSlots
WHERE hourly_rate > (SELECT AVG(hourly_rate) FROM ParkingSlots);

-- 8. CONSTRAINT TEST: uncomment and run alone; it should fail because P01 already exists.
-- INSERT INTO ParkingSlots (slot_number, slot_type, status, hourly_rate)
-- VALUES ('P01', 'Car', 'Available', 40.00);

-- Member 4 can now create Bookings using slot_id 1, 2 and 3.
