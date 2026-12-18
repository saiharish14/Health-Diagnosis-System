from flask import Blueprint, jsonify, request
import json
from pathlib import Path
from math import radians, cos, sin, asin, sqrt

# Hospitals Blueprint
hospitals_bp = Blueprint('hospitals_bp', __name__, url_prefix='/api/hospitals')

# Sample hospital data
hospitals = [
    {
        "id": 1,
        "name": "City Hospital",
        "city": "Guntur",
        "state": "AP",
        "type": "Private",
        "specializations": ["Cardiology", "Neurology"],
        "emergency": "Yes",
        "opd_timings": "9am-5pm",
        "phone": "1234567890",
        "email": "info@cityhospital.com",
        "website": "www.cityhospital.com",
        "latitude": 16.3067,
        "longitude": 80.4365
    },
    {
        "id": 2,
        "name": "Government Hospital",
        "city": "Guntur",
        "state": "AP",
        "type": "Government",
        "specializations": ["Orthopedics"],
        "emergency": "Yes",
        "opd_timings": "10am-4pm",
        "phone": "0987654321",
        "email": "contact@govhospital.com",
        "website": "www.govhospital.com",
        "latitude": 16.3070,
        "longitude": 80.4370
    },
    {
        "id": 3,
        "name": "Apollo Hospital",
        "city": "Vijayawada",
        "state": "AP",
        "type": "Private",
        "specializations": ["Cardiology", "Pediatrics"],
        "emergency": "Yes",
        "opd_timings": "9am-6pm",
        "phone": "1122334455",
        "email": "info@apollo.com",
        "website": "www.apollo.com",
        "latitude": 16.5062,
        "longitude": 80.6480
    }
]

# Haversine formula to calculate distance between two coordinates
def calculate_distance(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of Earth in km
    return c * r

# Route to get all hospitals (support with and without trailing slash)
@hospitals_bp.route("/", methods=["GET"])
@hospitals_bp.route("", methods=["GET"])
def get_hospitals():
    return jsonify({"hospitals": hospitals}), 200

# Route to get nearby hospitals
@hospitals_bp.route("/nearby", methods=["GET"])
def get_nearby_hospitals():
    try:
        lat = float(request.args.get('lat'))
        lon = float(request.args.get('lon'))
        max_distance = float(request.args.get('max_distance', 10.0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid or missing query parameters"}), 400

    nearby = []
    for hospital in hospitals:
        if hospital.get("latitude") is not None and hospital.get("longitude") is not None:
            distance = calculate_distance(lat, lon, hospital["latitude"], hospital["longitude"])
            if distance <= max_distance:
                nearby.append(hospital)

    if not nearby:
        return jsonify({"error": "No nearby hospitals found"}), 404

    return jsonify(nearby), 200


# Shared outpatient directory and simulated fees.
directory = json.loads((Path(__file__).resolve().parents[1] / 'hospital_directory.json').read_text(encoding='utf-8'))
facilities = {}
for district, entries in directory.items():
    for index, entry in enumerate(entries):
        key = f'{district}-{index}'
        entry['key'] = key
        entry.setdefault('opCost', 400)
        facilities[key] = (district, entry)


@hospitals_bp.get('/directory')
def get_directory():
    return jsonify(directory)
