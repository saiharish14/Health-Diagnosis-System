from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from datetime import datetime
import json

db = SQLAlchemy()
bcrypt = Bcrypt()

class User(db.Model):
    """User model for patients"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    address = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    diagnoses = db.relationship('Diagnosis', backref='patient', lazy=True, cascade='all, delete-orphan')
    appointments = db.relationship('Appointment', backref='patient', lazy=True, cascade='all, delete-orphan')
    payments = db.relationship('Payment', backref='patient', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'address': self.address,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }

class HealthProfile(db.Model):
    """Optional, patient-entered context. Never used as training or prediction input."""
    __tablename__ = 'health_profiles'
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    user = db.relationship(User, backref=db.backref('health_profile', uselist=False, cascade='all, delete-orphan'))
    conditions = db.Column(db.Text)
    allergies = db.Column(db.Text)
    medications = db.Column(db.Text)

    def to_dict(self):
        return {key: getattr(self, key) for key in ('conditions', 'allergies', 'medications')}


class Diagnosis(db.Model):
    """Diagnosis model for storing diagnosis results"""
    __tablename__ = 'diagnoses'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Patient data
    age = db.Column(db.Integer, nullable=False)
    blood_pressure = db.Column(db.Integer, nullable=False)
    blood_sugar = db.Column(db.Integer, nullable=False)
    cholesterol = db.Column(db.Integer, nullable=False)
    
    # Symptoms (stored as JSON)
    symptoms = db.Column(db.Text, nullable=False)  # JSON string
    
    # Diagnosis results
    predicted_disease = db.Column(db.String(100), nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)
    severity_level = db.Column(db.String(20), nullable=False)  # Low, Medium, High, Critical
    
    # Additional information
    additional_notes = db.Column(db.Text, nullable=True)
    doctor_recommendation = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_symptoms(self, symptoms_dict):
        """Set symptoms as JSON string"""
        self.symptoms = json.dumps(symptoms_dict)
    
    def get_symptoms(self):
        """Get symptoms as dictionary"""
        return json.loads(self.symptoms) if self.symptoms else {}
    
    def to_dict(self):
        """Convert diagnosis to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'age': self.age,
            'blood_pressure': self.blood_pressure,
            'diastolic': self.context.diastolic if self.context else None,
            'glucose_timing': self.context.glucose_timing if self.context else 'unknown',
            'blood_sugar': self.blood_sugar,
            'cholesterol': self.cholesterol,
            'symptoms': self.get_symptoms(),
            'predicted_disease': self.predicted_disease,
            'confidence_score': self.confidence_score,
            'severity_level': self.severity_level,
            'additional_notes': self.additional_notes,
            'doctor_recommendation': self.doctor_recommendation,
            'created_at': self.created_at.isoformat()
        }

class ReadingContext(db.Model):
    """Optional interpretation details, separate from the trained model's inputs."""
    __tablename__ = 'reading_context'
    diagnosis_id = db.Column(db.Integer, db.ForeignKey('diagnoses.id'), primary_key=True)
    diagnosis = db.relationship(Diagnosis, backref=db.backref('context', uselist=False, lazy='joined'))
    diastolic = db.Column(db.Integer)
    glucose_timing = db.Column(db.String(12), nullable=False)


class Hospital(db.Model):
    """Hospital model for storing hospital information"""
    __tablename__ = 'hospitals'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    website = db.Column(db.String(200), nullable=True)
    
    # Location coordinates
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    
    # Hospital details
    type = db.Column(db.String(50), nullable=False)  # Government, Private, Clinic
    specializations = db.Column(db.Text, nullable=True)  # JSON string
    emergency_services = db.Column(db.Boolean, default=False)
    opd_timings = db.Column(db.String(100), nullable=True)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='hospital', lazy=True)
    
    def set_specializations(self, specializations_list):
        """Set specializations as JSON string"""
        self.specializations = json.dumps(specializations_list)
    
    def get_specializations(self):
        """Get specializations as list"""
        return json.loads(self.specializations) if self.specializations else []
    
    def to_dict(self):
        """Convert hospital to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'pincode': self.pincode,
            'phone': self.phone,
            'email': self.email,
            'website': self.website,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'type': self.type,
            'specializations': self.get_specializations(),
            'emergency_services': self.emergency_services,
            'opd_timings': self.opd_timings,
            'is_active': self.is_active
        }

class Appointment(db.Model):
    """Appointment model for OP registration"""
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospitals.id'), nullable=False)
    
    # Appointment details
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.Time, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    doctor_name = db.Column(db.String(100), nullable=True)
    
    # Status
    status = db.Column(db.String(20), default='scheduled')  # scheduled, confirmed, completed, cancelled
    notes = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert appointment to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'hospital_id': self.hospital_id,
            'registration': self.registration.to_dict() if self.registration else None,
            'hospital_name': self.hospital.name if self.hospital else None,
            'appointment_date': self.appointment_date.isoformat(),
            'appointment_time': self.appointment_time.isoformat(),
            'department': self.department,
            'doctor_name': self.doctor_name,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat()
        }

class Payment(db.Model):
    """Payment model for transaction records"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=True)
    
    # Payment details
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default='INR')
    payment_method = db.Column(db.String(50), nullable=False)  # card, upi, netbanking, cash
    
    # Transaction details
    transaction_id = db.Column(db.String(100), unique=True, nullable=True)
    payment_status = db.Column(db.String(20), default='pending')  # pending, completed, failed, refunded
    
    # Additional information
    description = db.Column(db.Text, nullable=True)
    gateway_response = db.Column(db.Text, nullable=True)  # JSON string for gateway response
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert payment to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'appointment_id': self.appointment_id,
            'amount': self.amount,
            'currency': self.currency,
            'payment_method': self.payment_method,
            'transaction_id': self.transaction_id,
            'payment_status': self.payment_status,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }


class OPRegistration(db.Model):
    __tablename__ = 'op_registrations'
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), primary_key=True)
    appointment = db.relationship(Appointment, backref=db.backref('registration', uselist=False))
    diagnosis_id = db.Column(db.Integer, db.ForeignKey('diagnoses.id'), nullable=True)
    diagnosis = db.relationship(Diagnosis)
    patient = db.Column(db.JSON, nullable=False)
    fee = db.Column(db.Integer, nullable=False)
    payment_id = db.Column(db.Integer, db.ForeignKey('payments.id'), unique=True)
    payment = db.relationship(Payment, backref=db.backref('registration', uselist=False))
    scan_code = db.Column(db.String(6))
    scan_expires = db.Column(db.DateTime)
    paid_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'patient': self.patient,
            'fee': self.fee,
            'location': self.appointment.hospital.address,
            'diagnosis': self.diagnosis.to_dict() if self.diagnosis else None,
            'payment_id': self.payment_id,
            'paid_at': self.paid_at.isoformat() + 'Z' if self.paid_at else None,
        }
