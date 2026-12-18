from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Appointment, Payment, OPRegistration
from datetime import datetime, timedelta
import secrets
import uuid
import hashlib

payments_bp = Blueprint('payments', __name__, url_prefix='/api/payments')

@payments_bp.route('/', methods=['POST'])
@jwt_required()
def create_payment():
    """Create a new payment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['amount', 'payment_method']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate amount
        try:
            amount = float(data['amount'])
            if amount <= 0:
                return jsonify({'error': 'Amount must be greater than 0'}), 400
        except (ValueError, TypeError):
            return jsonify({'error': 'Amount must be a valid number'}), 400
        
        # Validate payment method
        valid_methods = ['card', 'upi', 'netbanking', 'cash']
        if data['payment_method'] not in valid_methods:
            return jsonify({'error': f'Invalid payment method. Must be one of: {", ".join(valid_methods)}'}), 400
        
        # Validate appointment if provided
        appointment = None
        if data.get('appointment_id'):
            appointment = Appointment.query.filter_by(
                id=data['appointment_id'], 
                user_id=user_id
            ).first()
            if not appointment:
                return jsonify({'error': 'Appointment not found'}), 404
        
        visit = appointment.registration if appointment else None
        if visit:
            if appointment.status == 'cancelled':
                return jsonify(error='Appointment cancelled'), 409
            if amount != visit.fee or data['payment_method'] != 'upi' or data.get('currency', 'INR') != 'INR':
                return jsonify(error='Payment details do not match the registration.'), 400
            if visit.payment_id:
                return jsonify(payment=visit.payment.to_dict()), 200

        # Generate transaction ID
        transaction_id = generate_transaction_id()
        
        # Create payment
        payment = Payment(
            user_id=user_id,
            appointment_id=data.get('appointment_id'),
            amount=amount,
            currency=data.get('currency', 'INR'),
            payment_method=data['payment_method'],
            transaction_id=transaction_id,
            description=data.get('description', ''),
            payment_status='pending'
        )
        
        db.session.add(payment)
        db.session.flush()
        if visit:
            # A concurrent retry can only claim an unpaid registration once.
            claimed = OPRegistration.query.filter_by(
                appointment_id=appointment.id, payment_id=None
            ).update({'payment_id': payment.id})
            if not claimed:
                db.session.rollback()
                return jsonify(payment=appointment.registration.payment.to_dict()), 200
        
        # Simulate payment processing
        payment_result = process_payment(payment)
        if visit:
            payment_result['payment_url'] = None
        
        # Update payment status
        payment.payment_status = payment_result['status']
        payment.gateway_response = payment_result.get('gateway_response', '')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Payment created successfully',
            'payment': payment.to_dict(),
            'payment_url': payment_result.get('payment_url'),
            'gateway_response': payment_result.get('gateway_response')
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create payment: {str(e)}'}), 500

@payments_bp.route('/', methods=['GET'])
@jwt_required()
def get_payments():
    """Get user's payment history"""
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
        query = Payment.query.filter_by(user_id=user_id)
        
        if status:
            query = query.filter_by(payment_status=status)
        
        if request.args.get('visits') == '1':
            query = query.join(OPRegistration, OPRegistration.payment_id == Payment.id)

        # Execute query with pagination
        payments = query.order_by(Payment.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        # Format response
        payment_list = []
        for payment in payments.items:
            payment_dict = payment.to_dict()
            if payment.appointment_id:
                appointment = Appointment.query.get(payment.appointment_id)
                if appointment:
                    payment_dict['appointment'] = appointment.to_dict()
            payment_list.append(payment_dict)
        
        return jsonify({
            'payments': payment_list,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': payments.total,
                'pages': payments.pages,
                'has_next': payments.has_next,
                'has_prev': payments.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get payments: {str(e)}'}), 500

@payments_bp.route('/<int:payment_id>', methods=['GET'])
@jwt_required()
def get_payment(payment_id):
    """Get specific payment details"""
    try:
        user_id = get_jwt_identity()
        
        payment = Payment.query.filter_by(id=payment_id, user_id=user_id).first()
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        payment_dict = payment.to_dict()
        
        # Add appointment details if available
        if payment.appointment_id:
            appointment = Appointment.query.get(payment.appointment_id)
            if appointment:
                payment_dict['appointment'] = appointment.to_dict()
        
        return jsonify(payment_dict), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get payment: {str(e)}'}), 500

@payments_bp.route('/<int:payment_id>/status', methods=['PUT'])
@jwt_required()
def update_payment_status(payment_id):
    """Update payment status (for webhook or manual update)"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        payment = Payment.query.filter_by(id=payment_id, user_id=user_id).first()
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.registration:
            return jsonify(error='Use the simulation verification endpoint.'), 409

        # Validate status
        valid_statuses = ['pending', 'completed', 'failed', 'refunded']
        new_status = data.get('status')
        
        if new_status not in valid_statuses:
            return jsonify({'error': f'Invalid status. Must be one of: {", ".join(valid_statuses)}'}), 400
        
        # Update payment status
        payment.payment_status = new_status
        if data.get('gateway_response'):
            payment.gateway_response = data['gateway_response']
        
        payment.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Payment status updated successfully',
            'payment': payment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update payment status: {str(e)}'}), 500

@payments_bp.route('/<int:payment_id>/refund', methods=['POST'])
@jwt_required()
def process_refund(payment_id):
    """Process refund for a payment"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        payment = Payment.query.filter_by(id=payment_id, user_id=user_id).first()
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        # Check if payment can be refunded
        if payment.payment_status != 'completed':
            return jsonify({'error': 'Only completed payments can be refunded'}), 400
        
        # Get refund amount (default to full amount)
        refund_amount = data.get('amount', payment.amount)
        
        if refund_amount > payment.amount:
            return jsonify({'error': 'Refund amount cannot exceed original payment amount'}), 400
        
        # Simulate refund processing
        refund_result = process_refund_payment(payment, refund_amount)
        
        # Update payment status
        payment.payment_status = 'refunded'
        payment.gateway_response = refund_result.get('gateway_response', '')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Refund processed successfully',
            'refund_amount': refund_amount,
            'payment': payment.to_dict(),
            'refund_response': refund_result
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to process refund: {str(e)}'}), 500

@payments_bp.route('/webhook', methods=['POST'])
def payment_webhook():
    """Handle payment gateway webhook"""
    try:
        data = request.get_json()
        
        # Validate webhook signature (implement based on your payment gateway)
        if not validate_webhook_signature(data):
            return jsonify({'error': 'Invalid webhook signature'}), 401
        
        # Extract payment information
        transaction_id = data.get('transaction_id')
        status = data.get('status')
        
        if not transaction_id or not status:
            return jsonify({'error': 'Missing required webhook data'}), 400
        
        # Find payment by transaction ID
        payment = Payment.query.filter_by(transaction_id=transaction_id).first()
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.registration:
            return jsonify(error='Webhooks are unavailable for simulated visits.'), 409

        # Update payment status
        payment.payment_status = status
        payment.gateway_response = str(data)
        payment.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({'message': 'Webhook processed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Webhook processing failed: {str(e)}'}), 500

def generate_transaction_id():
    """Generate unique transaction ID"""
    timestamp = str(int(datetime.utcnow().timestamp()))
    random_str = str(uuid.uuid4()).replace('-', '')[:8]
    return f"TXN_{timestamp}_{random_str}".upper()

def process_payment(payment):
    """Simulate payment processing"""
    # In a real application, this would integrate with the selected payment provider.
    
    # Simulate different outcomes based on payment method
    if payment.payment_method == 'cash':
        return {
            'status': 'completed',
            'gateway_response': 'Cash payment accepted',
            'payment_url': None
        }
    elif payment.payment_method in ['card', 'upi', 'netbanking']:
        # Simulate online payment
        return {
            'status': 'pending',
            'gateway_response': 'Payment initiated',
            'payment_url': f'https://payment-gateway.com/pay/{payment.transaction_id}'
        }
    else:
        return {
            'status': 'failed',
            'gateway_response': 'Invalid payment method',
            'payment_url': None
        }

def process_refund_payment(payment, refund_amount):
    """Simulate refund processing"""
    # In a real application, this would integrate with payment gateway refund APIs
    
    return {
        'status': 'refunded',
        'refund_amount': refund_amount,
        'gateway_response': f'Refund of {refund_amount} processed successfully'
    }

def validate_webhook_signature(data):
    """Validate webhook signature"""
    # Implement webhook signature validation based on your payment gateway
    # This is a placeholder implementation
    return True


@payments_bp.post('/<int:payment_id>/scan')
@jwt_required()
def simulate_scan(payment_id):
    payment = Payment.query.filter_by(id=payment_id, user_id=get_jwt_identity()).first()
    if not payment or not payment.registration:
        return jsonify(error='Payment not found'), 404
    visit = payment.registration
    if payment.payment_status != 'pending' or visit.appointment.status == 'cancelled':
        return jsonify(error='Payment is no longer pending.'), 409
    # This is explicitly a demo, not a bank confirmation or a real OTP.
    code = f'{secrets.randbelow(1000000):06d}'
    visit.scan_code = code
    visit.scan_expires = datetime.utcnow() + timedelta(minutes=5)
    db.session.commit()
    return jsonify(code=code)


@payments_bp.post('/<int:payment_id>/verify')
@jwt_required()
def verify_scan(payment_id):
    payment = Payment.query.filter_by(id=payment_id, user_id=get_jwt_identity()).first()
    if not payment or not payment.registration:
        return jsonify(error='Payment not found'), 404
    visit = payment.registration
    if payment.payment_status == 'completed':
        return jsonify(payment=payment.to_dict())
    if payment.payment_status != 'pending' or visit.appointment.status == 'cancelled':
        return jsonify(error='Payment is no longer pending.'), 409
    now = datetime.utcnow()
    code = request.get_json().get('code')
    if not isinstance(code, str) or len(code) != 6:
        return jsonify(error='Enter the six-digit simulation code.'), 400
    updated = OPRegistration.query.filter(
        OPRegistration.payment_id == payment.id, OPRegistration.paid_at.is_(None),
        OPRegistration.scan_expires > now, OPRegistration.scan_code == code
    ).update({'paid_at': now, 'scan_code': None, 'scan_expires': None}, synchronize_session=False)
    if not updated:
        db.session.rollback()
        return jsonify(error='Invalid or expired code. Retry or simulate a new scan.'), 400
    payment.payment_status = 'completed'
    payment.gateway_response = 'Simulated UPI payment verified'
    visit.appointment.status = 'confirmed'
    db.session.commit()
    return jsonify(payment=payment.to_dict())
