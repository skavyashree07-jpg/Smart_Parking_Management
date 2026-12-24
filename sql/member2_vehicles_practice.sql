-- SMART PARKING MANAGEMENT SYSTEM
-- MEMBER 2: VEHICLES

-- 1. CREATE VEHICLES TABLE

CREATE TABLE Vehicles (
    vehicle_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    vehicle_number VARCHAR(20) UNIQUE NOT NULL,
    vehicle_type VARCHAR(30) NOT NULL,
    vehicle_model VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
);


-- 2. INSERT VEHICLE

INSERT INTO Vehicles
(user_id, vehicle_number, vehicle_type, vehicle_model)
VALUES
(1, 'KA03AB1234', 'Car', 'Honda City');


-- 3. DISPLAY ALL VEHICLES

SELECT * FROM Vehicles;


-- 4. UPDATE VEHICLE

UPDATE Vehicles
SET vehicle_model = 'Honda City ZX'
WHERE vehicle_id = 1;


-- 5. DELETE VEHICLE

DELETE FROM Vehicles
WHERE vehicle_number = 'KA05CD5678';


-- 6. JOIN: VEHICLE DETAILS WITH OWNER NAME

SELECT
    V.vehicle_number,
    V.vehicle_type,
    V.vehicle_model,
    U.name AS owner_name
FROM Vehicles V
JOIN Users U
ON V.user_id = U.user_id;


-- 7. WHERE: DISPLAY ONLY CARS

SELECT *
FROM Vehicles
WHERE vehicle_type = 'Car';


-- 8. SUBQUERY: VEHICLES NEVER BOOKED

SELECT *
FROM Vehicles V
WHERE NOT EXISTS (
    SELECT 1
    FROM Bookings B
    WHERE B.vehicle_id = V.vehicle_id
);