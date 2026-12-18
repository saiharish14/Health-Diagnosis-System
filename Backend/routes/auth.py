from flask import Blueprint, request, jsonify
from flask_jwt_extended import set_access_cookies, unset_jwt_cookies, create_access_token, jwt_required, get_jwt_identity
from models import db, User, HealthProfile
from datetime import datetime
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, "Valid password"

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'password', 'first_name', 'last_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate email format
        if not validate_email(data['email']):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Validate password
        is_valid, message = validate_password(data['password'])
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'User with this email already exists'}), 409
        
        # Create new user
        user = User(
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            phone=data.get('phone'),
            date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date() if data.get('date_of_birth') else None,
            gender=data.get('gender'),
            address=data.get('address')
        )
        
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))
        
        response = jsonify({
            'message': 'User registered successfully',
            'access_token': access_token,
            'user': user.to_dict()
        })
        set_access_cookies(response, access_token)
        return response, 201
        
    except ValueError as e:
        return jsonify({'error': f'Invalid date format: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Find user
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'Account is deactivated'}), 401
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))
        
        response = jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict()
        })
        set_access_cookies(response, access_token)
        return response, 200
        
    except Exception as e:
        return jsonify({'error': f'Login failed: {str(e)}'}), 500

@auth_bp.route('/profile', methods=['GET', 'PUT'])
@jwt_required()
def profile():
    """Read or edit only the currently authenticated patient's profile."""
    user = db.session.get(User, int(get_jwt_identity()))
    if not user or not user.is_active:
        return jsonify(error='Account unavailable.'), 404

    if request.method == 'PUT':
        data = request.get_json()
        if not isinstance(data, dict):
            return jsonify(error='Invalid profile data.'), 400
        limits = {'first_name': 50, 'last_name': 50, 'phone': 20, 'gender': 10,
                  'address': 500, 'conditions': 500, 'medications': 500, 'allergies': 500}
        changes = {}
        for key, limit in limits.items():
            if key not in data:
                continue
            value = data[key]
            if not isinstance(value, str) or len(value.strip()) > limit:
                return jsonify(error=f'Check {key.replace("_", " ")} (maximum {limit} characters).'), 400
            value = value.strip()
            if key in ('first_name', 'last_name') and not value:
                return jsonify(error='Both names are required.'), 400
            if key == 'phone' and value and not re.fullmatch(r'\+?[0-9]{7,15}', re.sub(r'[ ()-]', '', value)):
                return jsonify(error='Enter a phone number with 7 to 15 digits.'), 400
            changes[key] = value or None
        if 'date_of_birth' in data:
            try:
                dob = datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date() if data['date_of_birth'] else None
            except (TypeError, ValueError):
                return jsonify(error='Enter a valid birth date.'), 400
            if dob and dob > datetime.now().date():
                return jsonify(error='Birth date cannot be in the future.'), 400
            changes['date_of_birth'] = dob

        for key, value in changes.items():
            if key in ('conditions', 'medications', 'allergies'):
                if user.health_profile is None:
                    user.health_profile = HealthProfile()
                setattr(user.health_profile, key, value)
            else:
                setattr(user, key, value)
        db.session.commit()

    return jsonify(user=user.to_dict(),
                   health=user.health_profile.to_dict() if user.health_profile else {})


@auth_bp.route('/change-password', methods=['PUT'])
@jwt_required()
def change_password():
    """Change user password"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if not data.get('current_password') or not data.get('new_password'):
            return jsonify({'error': 'Current password and new password are required'}), 400
        
        # Verify current password
        if not user.check_password(data['current_password']):
            return jsonify({'error': 'Current password is incorrect'}), 401
        
        # Validate new password
        is_valid, message = validate_password(data['new_password'])
        if not is_valid:
            return jsonify({'error': message}), 400
        
        # Update password
        user.set_password(data['new_password'])
        user.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Password changed successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Password change failed: {str(e)}'}), 500

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    response = jsonify(message='Logout successful')
    unset_jwt_cookies(response)
    return response
