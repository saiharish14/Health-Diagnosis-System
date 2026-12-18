from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity  # pyright: ignore[reportMissingImports]
from models import db, User, Hospital, Appointment, OPRegistration, Diagnosis
from routes.hospitals import facilities
from datetime import datetime, date, time
import re

appointments_bp = Blueprint('appointments', __name__, url_prefix='/api/appointments')

@appointments_bp.route('/', methods=['POST'])
@jwt_required()
def create_appointment():
    """Create a new appointment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['appointment_date', 'appointment_time', 'department']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        registration = None
        if 'facility' in data:
            selection = facilities.get(data['facility'])
            if not selection:
                return jsonify(error='Unknown facility'), 404
            district, entry = selection
            diagnosis = None
            if data.get('diagnosis_id') is not None:
                diagnosis = Diagnosis.query.filter_by(id=data['diagnosis_id'], user_id=user_id).first()
                if not diagnosis:
                    return jsonify(error='Diagnosis not found'), 404
            patient = data.get('patient')
            fields = ('name', 'gender', 'email', 'contact', 'address')
            if not isinstance(patient, dict) or not all(
                isinstance(patient.get(k), str) and patient[k].strip() for k in fields
            ) or not re.fullmatch(r'[6-9][0-9]{9}', patient['contact']):
                return jsonify(error='Please check your patient and contact details.'), 400
            age = diagnosis.age if diagnosis else patient.get('age')
            if type(age) is not int or not 1 <= age <= 120:
                return jsonify(error='Enter an age between 1 and 120.'), 400
            hospital = Hospital.query.filter_by(name=entry['name'], address=entry['location']).first()
            if not hospital:
                hospital = Hospital(name=entry['name'], address=entry['location'], city=district,
                                    state='Andhra Pradesh', pincode='', type=entry['type'],
                                    emergency_services=entry.get('emergency'), opd_timings=entry.get('opd'),
                                    website=entry.get('website'))
                hospital.set_specializations(entry['specializations'])
                db.session.add(hospital)
            elif not hospital.is_active:
                return jsonify(error='Facility unavailable'), 409
            registration = OPRegistration(diagnosis=diagnosis, fee=entry['opCost'],
                                          patient=dict(age=age, **{k: patient[k].strip() for k in fields}))
        else:
            hospital = Hospital.query.filter_by(id=data.get('hospital_id'), is_active=True).first()
            if not hospital:
                return jsonify(error='Hospital not found'), 404

        # Parse and validate date
        try:
            appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Parse and validate time
        try:
            appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Invalid time format. Use HH:MM'}), 400
        
        # Validate appointment date is not in the past
        if appointment_date < date.today():
            return jsonify({'error': 'Appointment date cannot be in the past'}), 400
        
        # Check for conflicting appointments
        existing_appointment = Appointment.query.filter_by(
            user_id=user_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
        ).filter(Appointment.status != 'cancelled').first()
        
        if existing_appointment:
            return jsonify({'error': 'You already have an appointment at this time'}), 409
        
        # Create appointment
        appointment = Appointment(
            user_id=user_id,
            hospital=hospital,
            registration=registration,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            department=data['department'],
            doctor_name=data.get('doctor_name'),
            notes=data.get('notes')
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment created successfully',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create appointment: {str(e)}'}), 500

@appointments_bp.route('/', methods=['GET'])
@jwt_required()
def get_appointments():
    """Get user's appointments"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Validate pagination parameters
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 10
        
        # Build query
        query = Appointment.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if request.args.get('visits') == '1':
            query = query.filter(Appointment.registration.has()).order_by(Appointment.created_at.desc())

        # Execute query with pagination
        appointments = query.order_by(Appointment.appointment_date.desc(), 
                                    Appointment.appointment_time.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        # Format response
        appointment_list = []
        for appointment in appointments.items:
            appointment_list.append(appointment.to_dict())
        
        return jsonify({
            'appointments': appointment_list,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': appointments.total,
                'pages': appointments.pages,
                'has_next': appointments.has_next,
                'has_prev': appointments.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get appointments: {str(e)}'}), 500

@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_appointment(appointment_id):
    """Get specific appointment details"""
    try:
        user_id = get_jwt_identity()
        
        appointment = Appointment.query.filter_by(id=appointment_id, user_id=user_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        return jsonify(appointment.to_dict()), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get appointment: {str(e)}'}), 500

@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
@jwt_required()
def update_appointment(appointment_id):
    """Update appointment details"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        appointment = Appointment.query.filter_by(id=appointment_id, user_id=user_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Check if appointment can be modified
        if appointment.status in ['completed', 'cancelled']:
            return jsonify({'error': 'Cannot modify completed or cancelled appointment'}), 400
        
        if appointment.registration and appointment.registration.paid_at:
            return jsonify(error='Cannot edit a paid visit.'), 409
        # Update allowed fields
        if 'appointment_date' in data:
            try:
                appointment.appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        if 'appointment_time' in data:
            try:
                appointment.appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
            except ValueError:
                return jsonify({'error': 'Invalid time format. Use HH:MM'}), 400
        
        if 'department' in data:
            appointment.department = data['department']
        
        if 'doctor_name' in data:
            appointment.doctor_name = data['doctor_name']
        
        if 'notes' in data:
            appointment.notes = data['notes']
        
        appointment.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment updated successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update appointment: {str(e)}'}), 500

@appointments_bp.route('/<int:appointment_id>/cancel', methods=['PUT'])
@jwt_required()
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        appointment = Appointment.query.filter_by(id=appointment_id, user_id=user_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Check if appointment can be cancelled
        if appointment.status == 'cancelled':
            return jsonify({'error': 'Appointment is already cancelled'}), 400
        
        if appointment.status == 'completed':
            return jsonify({'error': 'Cannot cancel completed appointment'}), 400
        
        visit = appointment.registration
        if visit and visit.paid_at:
            return jsonify(error='This visit has already been paid.'), 409
        if visit and visit.payment:
            visit.payment.payment_status = 'cancelled'
            visit.scan_code = visit.scan_expires = None
        appointment.status = 'cancelled'
        if data and data.get('notes'):
            appointment.notes = data['notes']
        
        appointment.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment cancelled successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to cancel appointment: {str(e)}'}), 500

@appointments_bp.route('/<int:appointment_id>/confirm', methods=['PUT'])
@jwt_required()
def confirm_appointment(appointment_id):
    """Confirm an appointment"""
    try:
        user_id = get_jwt_identity()
        
        appointment = Appointment.query.filter_by(id=appointment_id, user_id=user_id).first()
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Check if appointment can be confirmed
        if appointment.registration and not appointment.registration.paid_at:
            return jsonify(error='Complete payment before confirming this visit.'), 409
        if appointment.status != 'scheduled':
            return jsonify({'error': 'Only scheduled appointments can be confirmed'}), 400
        
        # Update appointment status
        appointment.status = 'confirmed'
        appointment.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment confirmed successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to confirm appointment: {str(e)}'}), 500

@appointments_bp.route('/available-slots', methods=['GET'])
def get_available_slots():
    """Get available appointment slots for a hospital and date"""
    try:
        hospital_id = request.args.get('hospital_id', type=int)
        appointment_date = request.args.get('date')
        department = request.args.get('department')
        
        if not hospital_id or not appointment_date or not department:
            return jsonify({'error': 'hospital_id, date, and department are required'}), 400
        
        # Validate hospital exists
        hospital = Hospital.query.filter_by(id=hospital_id, is_active=True).first()
        if not hospital:
            return jsonify({'error': 'Hospital not found'}), 404
        
        # Parse date
        try:
            target_date = datetime.strptime(appointment_date, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Get existing appointments for the date and department
        existing_appointments = Appointment.query.filter(
            Appointment.hospital_id == hospital_id,
            Appointment.appointment_date == target_date,
            Appointment.department == department,
            Appointment.status.in_(['scheduled', 'confirmed'])
        ).all()
        
        # Generate available time slots (9 AM to 5 PM, 30-minute intervals)
        available_slots = []
        start_time = time(9, 0)  # 9:00 AM
        end_time = time(17, 0)   # 5:00 PM
        
        current_time = start_time
        while current_time < end_time:
            # Check if this slot is available
            slot_taken = any(
                apt.appointment_time == current_time 
                for apt in existing_appointments
            )
            
            if not slot_taken:
                available_slots.append({
                    'time': current_time.strftime('%H:%M'),
                    'display_time': current_time.strftime('%I:%M %p')
                })
            
            # Move to next 30-minute slot
            current_time = time(
                current_time.hour + (1 if current_time.minute >= 30 else 0),
                (current_time.minute + 30) % 60
            )
        
        return jsonify({
            'hospital_id': hospital_id,
            'date': appointment_date,
            'department': department,
            'available_slots': available_slots
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get available slots: {str(e)}'}), 500

