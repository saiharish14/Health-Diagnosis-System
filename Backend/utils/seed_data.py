from models import db, Hospital
import json

def seed_database():
    """Seed the database with initial data"""
    
    # Check if hospitals already exist
    if Hospital.query.first():
        print("Database already seeded")
        return
    
    print("Seeding database with initial data...")
    
    # Sample hospitals data - Including Andhra Pradesh, Guntur
    hospitals_data = [
        # Andhra Pradesh, Guntur Hospitals
        {
            'name': 'Apollo Hospitals Guntur',
            'address': 'NH-5, Guntur - Vijayawada Highway, Guntur',
            'city': 'Guntur',
            'state': 'Andhra Pradesh',
            'pincode': '522001',
            'phone': '+91-863-222-3333',
            'email': 'guntur@apollohospitals.com',
            'website': 'https://www.apollohospitals.com',
            'latitude': 16.3067,
            'longitude': 80.4365,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'General Medicine'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 8:00 PM'
        },
        {
            'name': 'Government General Hospital Guntur',
            'address': 'Government General Hospital, Guntur',
            'city': 'Guntur',
            'state': 'Andhra Pradesh',
            'pincode': '522001',
            'phone': '+91-863-222-4444',
            'email': 'ggh.guntur@gmail.com',
            'website': '',
            'latitude': 16.3067,
            'longitude': 80.4365,
            'type': 'Government',
            'specializations': ['General Medicine', 'Surgery', 'Pediatrics', 'Gynecology', 'Emergency Medicine'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 4:00 PM'
        },
        {
            'name': 'KIMS Hospitals Guntur',
            'address': 'KIMS Hospitals, Guntur',
            'city': 'Guntur',
            'state': 'Andhra Pradesh',
            'pincode': '522001',
            'phone': '+91-863-222-5555',
            'email': 'guntur@kimshospitals.com',
            'website': 'https://www.kimshospitals.com',
            'latitude': 16.3067,
            'longitude': 80.4365,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'General Medicine'],
            'emergency_services': True,
            'opd_timings': '24/7'
        },
        {
            'name': 'Rainbow Children Hospital Guntur',
            'address': 'Rainbow Children Hospital, Guntur',
            'city': 'Guntur',
            'state': 'Andhra Pradesh',
            'pincode': '522001',
            'phone': '+91-863-222-6666',
            'email': 'guntur@rainbowhospitals.in',
            'website': 'https://www.rainbowhospitals.in',
            'latitude': 16.3067,
            'longitude': 80.4365,
            'type': 'Private',
            'specializations': ['Pediatrics', 'Neonatology', 'Gynecology', 'General Medicine'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 8:00 PM'
        },
        {
            'name': 'Sri Venkateswara Hospital Guntur',
            'address': 'Sri Venkateswara Hospital, Guntur',
            'city': 'Guntur',
            'state': 'Andhra Pradesh',
            'pincode': '522001',
            'phone': '+91-863-222-7777',
            'email': 'info@svhospitals.com',
            'website': '',
            'latitude': 16.3067,
            'longitude': 80.4365,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Orthopedics', 'General Medicine', 'Dermatology'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 8:00 PM'
        },
        # Bangalore Hospitals (keeping some for variety)
        {
            'name': 'Apollo Hospitals Bangalore',
            'address': '154/11, Bannerghatta Road, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560076',
            'phone': '+91-80-2630-4050',
            'email': 'info@apollohospitals.com',
            'website': 'https://www.apollohospitals.com',
            'latitude': 12.9141,
            'longitude': 77.5960,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'General Medicine'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 8:00 PM'
        },
        {
            'name': 'Fortis Healthcare',
            'address': '14, Cunningham Road, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560052',
            'phone': '+91-80-2222-9999',
            'email': 'info@fortishealthcare.com',
            'website': 'https://www.fortishealthcare.com',
            'latitude': 12.9716,
            'longitude': 77.5946,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Pediatrics', 'Emergency Medicine'],
            'emergency_services': True,
            'opd_timings': '24/7'
        },
        {
            'name': 'Manipal Hospital',
            'address': '98, HAL Airport Road, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560017',
            'phone': '+91-80-2502-4444',
            'email': 'info@manipalhospitals.com',
            'website': 'https://www.manipalhospitals.com',
            'latitude': 12.9581,
            'longitude': 77.6665,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'Dermatology'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 10:00 PM'
        },
        {
            'name': 'Bowring & Lady Curzon Hospital',
            'address': 'Shivajinagar, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560001',
            'phone': '+91-80-2558-1234',
            'email': 'bowringhospital@gmail.com',
            'website': '',
            'latitude': 12.9716,
            'longitude': 77.5946,
            'type': 'Government',
            'specializations': ['General Medicine', 'Surgery', 'Pediatrics', 'Gynecology', 'Emergency Medicine'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 4:00 PM'
        },
        {
            'name': 'Victoria Hospital',
            'address': 'Fort Road, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560002',
            'phone': '+91-80-2670-1234',
            'email': 'victoriahospital@gmail.com',
            'website': '',
            'latitude': 12.9716,
            'longitude': 77.5946,
            'type': 'Government',
            'specializations': ['General Medicine', 'Surgery', 'Pediatrics', 'Gynecology', 'Orthopedics'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 4:00 PM'
        },
        {
            'name': 'Narayana Health',
            'address': '258/A, Bommasandra Industrial Area, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560099',
            'phone': '+91-80-2783-5000',
            'email': 'info@narayanahealth.org',
            'website': 'https://www.narayanahealth.org',
            'latitude': 12.8008,
            'longitude': 77.6964,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Pediatrics', 'Transplant'],
            'emergency_services': True,
            'opd_timings': '24/7'
        },
        {
            'name': 'Sagar Hospitals',
            'address': '44/54, 30th Cross, Tilaknagar, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560041',
            'phone': '+91-80-2656-7000',
            'email': 'info@sagarhospitals.com',
            'website': 'https://www.sagarhospitals.com',
            'latitude': 12.9141,
            'longitude': 77.5960,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Orthopedics', 'General Medicine', 'Dermatology'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 8:00 PM'
        },
        {
            'name': 'Columbia Asia Hospital',
            'address': '26/4, Brigade Gateway, Malleshwaram, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560055',
            'phone': '+91-80-4179-1000',
            'email': 'info@columbiaasia.com',
            'website': 'https://www.columbiaasia.com',
            'latitude': 12.9716,
            'longitude': 77.5946,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'Pediatrics'],
            'emergency_services': True,
            'opd_timings': '24/7'
        },
        {
            'name': 'Sakra World Hospital',
            'address': '52/2, Devarabeesanahalli, Varthur Hobli, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560103',
            'phone': '+91-80-4969-4969',
            'email': 'info@sakraworldhospital.com',
            'website': 'https://www.sakraworldhospital.com',
            'latitude': 12.9141,
            'longitude': 77.5960,
            'type': 'Private',
            'specializations': ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'Transplant'],
            'emergency_services': True,
            'opd_timings': '24/7'
        },
        {
            'name': 'Cloudnine Hospital',
            'address': '47/1, Dickenson Road, Bangalore',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560042',
            'phone': '+91-80-4040-4444',
            'email': 'info@cloudninecare.com',
            'website': 'https://www.cloudninecare.com',
            'latitude': 12.9716,
            'longitude': 77.5946,
            'type': 'Private',
            'specializations': ['Gynecology', 'Pediatrics', 'Neonatology', 'Fertility', 'General Medicine'],
            'emergency_services': True,
            'opd_timings': '8:00 AM - 8:00 PM'
        }
    ]
    
    # Create hospital records
    for hospital_data in hospitals_data:
        hospital = Hospital(
            name=hospital_data['name'],
            address=hospital_data['address'],
            city=hospital_data['city'],
            state=hospital_data['state'],
            pincode=hospital_data['pincode'],
            phone=hospital_data['phone'],
            email=hospital_data['email'],
            website=hospital_data['website'],
            latitude=hospital_data['latitude'],
            longitude=hospital_data['longitude'],
            type=hospital_data['type'],
            specializations=json.dumps(hospital_data['specializations']),
            emergency_services=hospital_data['emergency_services'],
            opd_timings=hospital_data['opd_timings']
        )
        
        db.session.add(hospital)
    
    # Commit all changes
    db.session.commit()
    print(f"Seeded {len(hospitals_data)} hospitals")

