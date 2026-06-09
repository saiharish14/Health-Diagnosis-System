from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Diagnosis
from ml_model import diagnosis_model
from datetime import datetime
import json

diagnosis_bp = Blueprint('diagnosis', __name__, url_prefix='/api/diagnosis')

@diagnosis_bp.route('/predict', methods=['POST'])
@jwt_required()
def predict_disease():
    """Predict disease based on patient symptoms and vitals"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['age', 'bp', 'sugar', 'cholesterol']
        for field in required_fields:
            if field not in data or data[field] is None:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate numeric fields
        try:
            age = int(data['age'])
            bp = int(data['bp'])
            sugar = int(data['sugar'])
            cholesterol = int(data['cholesterol'])
        except (ValueError, TypeError):
            return jsonify({'error': 'Age, BP, sugar, and cholesterol must be valid numbers'}), 400
        
        # Validate ranges
        if not (1 <= age <= 120):
            return jsonify({'error': 'Age must be between 1 and 120'}), 400
        if not (50 <= bp <= 250):
            return jsonify({'error': 'Blood pressure must be between 50 and 250 mmHg'}), 400
        if not (50 <= sugar <= 500):
            return jsonify({'error': 'Blood sugar must be between 50 and 500 mg/dL'}), 400
        if not (100 <= cholesterol <= 500):
            return jsonify({'error': 'Cholesterol must be between 100 and 500 mg/dL'}), 400
        
        # Extract symptoms (default to 0 if not provided)
        symptoms = {
            'fever': int(data.get('fever', 0)),
            'cough': int(data.get('cough', 0)),
            'fatigue': int(data.get('fatigue', 0)),
            'nausea': int(data.get('nausea', 0)),
            'headache': int(data.get('headache', 0)),
            'breath': int(data.get('breath', 0))
        }
        
        # Validate symptoms (should be 0 or 1)
        for symptom, value in symptoms.items():
            if value not in [0, 1]:
                return jsonify({'error': f'{symptom} must be 0 (No) or 1 (Yes)'}), 400
        
        # Prepare patient data for prediction
        patient_data = {
            'age': age,
            'bp': bp,
            'sugar': sugar,
            'cholesterol': cholesterol,
            **symptoms
        }
        
        # Make prediction
        try:
            prediction_result = diagnosis_model.predict(patient_data)
        except Exception as e:
            return jsonify({'error': f'Prediction failed: {str(e)}'}), 500
        
        # Save diagnosis to database
        diagnosis = Diagnosis(
            user_id=user_id,
            age=age,
            blood_pressure=bp,
            blood_sugar=sugar,
            cholesterol=cholesterol,
            symptoms=json.dumps(symptoms),
            predicted_disease=prediction_result['predicted_disease'],
            confidence_score=prediction_result['confidence_score'],
            severity_level=prediction_result['severity_level'],
            additional_notes=data.get('additional_notes', '')
        )
        
        db.session.add(diagnosis)
        db.session.commit()
        
        # Prepare response
        response = {
            'diagnosis_id': diagnosis.id,
            'predicted_disease': prediction_result['predicted_disease'],
            'confidence_score': prediction_result['confidence_score'],
            'severity_level': prediction_result['severity_level'],
            'all_probabilities': prediction_result['all_probabilities'],
            'recommendations': get_recommendations(prediction_result['predicted_disease'], 
                                                prediction_result['severity_level']),
            'created_at': diagnosis.created_at.isoformat()
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Diagnosis failed: {str(e)}'}), 500

@diagnosis_bp.route('/history', methods=['GET'])
@jwt_required()
def get_diagnosis_history():
    """Get user's diagnosis history"""
    try:
        user_id = get_jwt_identity()
        
        # Get query parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Validate pagination parameters
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 10
        
        # Query diagnoses
        diagnoses = Diagnosis.query.filter_by(user_id=user_id)\
            .order_by(Diagnosis.created_at.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        
        # Format response
        diagnosis_list = []
        for diagnosis in diagnoses.items:
            diagnosis_dict = diagnosis.to_dict()
            diagnosis_dict['recommendations'] = get_recommendations(
                diagnosis.predicted_disease, 
                diagnosis.severity_level
            )
            diagnosis_list.append(diagnosis_dict)
        
        return jsonify({
            'diagnoses': diagnosis_list,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': diagnoses.total,
                'pages': diagnoses.pages,
                'has_next': diagnoses.has_next,
                'has_prev': diagnoses.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get diagnosis history: {str(e)}'}), 500

@diagnosis_bp.route('/<int:diagnosis_id>', methods=['GET'])
@jwt_required()
def get_diagnosis(diagnosis_id):
    """Get specific diagnosis details"""
    try:
        user_id = get_jwt_identity()
        
        diagnosis = Diagnosis.query.filter_by(id=diagnosis_id, user_id=user_id).first()
        
        if not diagnosis:
            return jsonify({'error': 'Diagnosis not found'}), 404
        
        diagnosis_dict = diagnosis.to_dict()
        diagnosis_dict['recommendations'] = get_recommendations(
            diagnosis.predicted_disease, 
            diagnosis.severity_level
        )
        
        return jsonify(diagnosis_dict), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to get diagnosis: {str(e)}'}), 500

@diagnosis_bp.route('/<int:diagnosis_id>/update', methods=['PUT'])
@jwt_required()
def update_diagnosis(diagnosis_id):
    """Update diagnosis with doctor recommendations"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        diagnosis = Diagnosis.query.filter_by(id=diagnosis_id, user_id=user_id).first()
        
        if not diagnosis:
            return jsonify({'error': 'Diagnosis not found'}), 404
        
        # Update allowed fields
        if 'doctor_recommendation' in data:
            diagnosis.doctor_recommendation = data['doctor_recommendation']
        if 'additional_notes' in data:
            diagnosis.additional_notes = data['additional_notes']
        
        diagnosis.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Diagnosis updated successfully',
            'diagnosis': diagnosis.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update diagnosis: {str(e)}'}), 500

def get_recommendations(disease, severity):
    """Get recommendations based on disease and severity"""
    recommendations = {
        "Common Cold": {
            "Low": [
                "Rest and stay hydrated",
                "Use over-the-counter cold medications",
                "Gargle with warm salt water",
                "Use a humidifier"
            ],
            "Medium": [
                "Consult a doctor if symptoms persist",
                "Monitor for fever",
                "Avoid contact with others"
            ]
        },
        "Flu": {
            "Medium": [
                "Rest and stay hydrated",
                "Take antiviral medication if prescribed",
                "Monitor for complications",
                "Stay home to prevent spread"
            ],
            "High": [
                "Seek immediate medical attention",
                "Monitor vital signs",
                "Consider hospitalization if severe"
            ]
        },
        "Heart Disease": {
            "High": [
                "Immediate medical consultation required",
                "Monitor blood pressure regularly",
                "Follow heart-healthy diet",
                "Regular exercise as recommended by doctor"
            ],
            "Critical": [
                "Emergency medical attention required",
                "Call emergency services immediately",
                "Do not delay treatment"
            ]
        },
        "Diabetes": {
            "High": [
                "Regular blood sugar monitoring",
                "Follow diabetic diet plan",
                "Regular exercise",
                "Medication compliance"
            ]
        },
        "Hypertension": {
            "High": [
                "Regular blood pressure monitoring",
                "Low-sodium diet",
                "Regular exercise",
                "Stress management"
            ]
        },
        "Respiratory Infection": {
            "Medium": [
                "Rest and stay hydrated",
                "Use prescribed antibiotics if bacterial",
                "Monitor breathing",
                "Avoid smoking and pollutants"
            ],
            "High": [
                "Seek medical attention",
                "Monitor oxygen levels",
                "Consider hospitalization if severe"
            ]
        },
        "Gastroenteritis": {
            "Medium": [
                "Stay hydrated with clear fluids",
                "BRAT diet (Bananas, Rice, Applesauce, Toast)",
                "Avoid dairy and fatty foods",
                "Rest"
            ]
        },
        "Migraine": {
            "Low": [
                "Rest in a dark, quiet room",
                "Apply cold compress",
                "Stay hydrated",
                "Avoid triggers"
            ]
        },
        "Anxiety": {
            "Low": [
                "Practice relaxation techniques",
                "Regular exercise",
                "Adequate sleep",
                "Consider counseling"
            ]
        },
        "Healthy": {
            "Low": [
                "Maintain current lifestyle",
                "Regular health checkups",
                "Balanced diet",
                "Regular exercise"
            ]
        }
    }
    
    return recommendations.get(disease, {}).get(severity, [
        "Consult with a healthcare professional",
        "Monitor symptoms",
        "Maintain healthy lifestyle"
    ])

