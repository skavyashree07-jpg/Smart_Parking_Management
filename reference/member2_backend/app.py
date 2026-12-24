from flask import Flask, jsonify, request
import mysql.connector
from db import get_db_connection

app = Flask(__name__)

@app.route('/')
def home():
    return "Smart Parking Management System Backend is Running!"

# VIEW ALL VEHICLES
@app.route('/vehicles', methods=['GET'])
def get_vehicles():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Vehicles")
    vehicles = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(vehicles)
# VIEW VEHICLES BY USER ID
@app.route('/users/<int:user_id>/vehicles', methods=['GET'])
def get_vehicles_by_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM Vehicles WHERE user_id = %s",
        (user_id,)
    )

    vehicles = cursor.fetchall()
    if not vehicles:
        cursor.close()
        conn.close()
        return jsonify({"message": "No vehicles found for this user"}), 404

    cursor.close()
    conn.close()

    return jsonify(vehicles)    

# VIEW ONE VEHICLE BY ID
@app.route('/vehicles/<int:vehicle_id>', methods=['GET'])
def get_vehicle_by_id(vehicle_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM Vehicles WHERE vehicle_id = %s",
        (vehicle_id,)
    )

    vehicle = cursor.fetchone()
    cursor.close()
    conn.close()

    if vehicle is None:
        return jsonify({"message": "Vehicle not found"}), 404

    return jsonify(vehicle)



# 👇 ADD THE NEW POST API HERE
# ADD A NEW VEHICLE
@app.route('/vehicles', methods=['POST'])
def add_vehicle():
    data = request.get_json()

    if not data:
        return jsonify({"message": "Please provide vehicle details"}), 400

    required_fields = ['user_id', 'vehicle_number', 'vehicle_type']

    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({"message": f"{field} is required"}), 400

    user_id = data['user_id']
    vehicle_number = data['vehicle_number']
    vehicle_type = data['vehicle_type']
    vehicle_model = data.get('vehicle_model')

    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        INSERT INTO Vehicles
        (user_id, vehicle_number, vehicle_type, vehicle_model)
        VALUES (%s, %s, %s, %s)
    """

    values = (user_id, vehicle_number, vehicle_type, vehicle_model)

    try:
        cursor.execute(query, values)
        conn.commit()

    except mysql.connector.IntegrityError:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({"message": "Vehicle number already exists!"}), 409

    cursor.close()
    conn.close()

    return jsonify({"message": "Vehicle added successfully!"}), 201


# UPDATE VEHICLE
@app.route('/vehicles/<int:vehicle_id>', methods=['PUT'])
def update_vehicle(vehicle_id):
    data = request.get_json()

    if not data:
        return jsonify({"message": "Please provide vehicle details"}), 400

    if 'user_id' not in data:
        return jsonify({"message": "user_id is required"}), 400

    user_id = data['user_id']

    required_fields = ['vehicle_number', 'vehicle_type']

    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({"message": f"{field} is required"}), 400

    vehicle_number = data['vehicle_number']
    vehicle_type = data['vehicle_type']
    vehicle_model = data.get('vehicle_model')

    conn = get_db_connection()
    cursor = conn.cursor()
    check_query = """
        SELECT vehicle_id FROM Vehicles
        WHERE vehicle_id = %s AND user_id = %s
"""

    cursor.execute(check_query, (vehicle_id, user_id))
    vehicle = cursor.fetchone()

    if vehicle is None:
      cursor.close()
      conn.close()
      return jsonify({"message": "Vehicle does not belong to this user"}), 403

    query = """
        UPDATE Vehicles
        SET vehicle_number = %s,
            vehicle_type = %s,
            vehicle_model = %s
        WHERE vehicle_id = %s
    """

    values = (vehicle_number, vehicle_type, vehicle_model, vehicle_id)

    try:
        cursor.execute(query, values)
        conn.commit()

    except mysql.connector.IntegrityError:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({"message": "Vehicle number already exists!"}), 409

    

    cursor.close()
    conn.close()

    return jsonify({"message": "Vehicle updated successfully!"})

# DELETE VEHICLE
@app.route('/vehicles/<int:vehicle_id>', methods=['DELETE'])
def delete_vehicle(vehicle_id):

    data = request.get_json()

    if not data or 'user_id' not in data:
        return jsonify({"message": "user_id is required"}), 400

    user_id = data['user_id']

    conn = get_db_connection()
    cursor = conn.cursor()

    # CHECK VEHICLE OWNERSHIP
    check_query = """
        SELECT vehicle_id FROM Vehicles
        WHERE vehicle_id = %s AND user_id = %s
    """

    cursor.execute(check_query, (vehicle_id, user_id))
    vehicle = cursor.fetchone()

    if vehicle is None:
        cursor.close()
        conn.close()
        return jsonify({"message": "Vehicle does not belong to this user"}), 403

    # DELETE VEHICLE
    query = "DELETE FROM Vehicles WHERE vehicle_id = %s"

    try:
        cursor.execute(query, (vehicle_id,))
        conn.commit()

    except mysql.connector.IntegrityError:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({
            "message": "Cannot delete this vehicle because it has existing bookings."
        }), 409

    cursor.close()
    conn.close()

    return jsonify({"message": "Vehicle deleted successfully!"})
   



if __name__ == '__main__':
    app.run(debug=True)