#!/usr/bin/env python3
"""
Test script to verify the Health Diagnosis System backend
"""

import os
import sys

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        from flask import Flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        from flask_cors import CORS
        print("✅ Flask-CORS imported successfully")
    except ImportError as e:
        print(f"❌ Flask-CORS import failed: {e}")
        return False
    
    try:
        from flask_sqlalchemy import SQLAlchemy
        print("✅ Flask-SQLAlchemy imported successfully")
    except ImportError as e:
        print(f"❌ Flask-SQLAlchemy import failed: {e}")
        return False
    
    try:
        from flask_jwt_extended import JWTManager
        print("✅ Flask-JWT-Extended imported successfully")
    except ImportError as e:
        print(f"❌ Flask-JWT-Extended import failed: {e}")
        return False
    
    try:
        from flask_bcrypt import Bcrypt
        print("✅ Flask-Bcrypt imported successfully")
    except ImportError as e:
        print(f"❌ Flask-Bcrypt import failed: {e}")
        return False
    
    try:
        import pandas as pd
        print("✅ Pandas imported successfully")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        from sklearn.ensemble import RandomForestClassifier
        print("✅ Scikit-learn imported successfully")
    except ImportError as e:
        print(f"❌ Scikit-learn import failed: {e}")
        return False
    
    return True

def test_app_creation():
    """Test if the Flask app can be created"""
    print("\nTesting app creation...")
    
    try:
        from app import create_app
        app = create_app()
        print("✅ Flask app created successfully")
        return True
    except Exception as e:
        print(f"❌ Flask app creation failed: {e}")
        return False

def test_database_models():
    """Test if database models can be imported"""
    print("\nTesting database models...")
    
    try:
        from models import db, User, Diagnosis, Hospital, Appointment, Payment
        print("✅ Database models imported successfully")
        return True
    except Exception as e:
        print(f"❌ Database models import failed: {e}")
        return False

def test_ml_model():
    """Test if ML model can be imported"""
    print("\nTesting ML model...")
    
    try:
        from ml_model import diagnosis_model
        print("✅ ML model imported successfully")
        return True
    except Exception as e:
        print(f"❌ ML model import failed: {e}")
        return False

def test_routes():
    """Test if routes can be imported"""
    print("\nTesting routes...")
    
    try:
        from routes.auth import auth_bp
        from routes.diagnosis import diagnosis_bp
        from routes.hospitals import hospitals_bp
        from routes.appointments import appointments_bp
        from routes.payments import payments_bp
        print("✅ All routes imported successfully")
        return True
    except Exception as e:
        print(f"❌ Routes import failed: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("🏥 Health Diagnosis System - Backend Test")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_app_creation,
        test_database_models,
        test_ml_model,
        test_routes
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your backend is ready to run.")
        print("\nTo start the server, run:")
        print("python run.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nTo install missing dependencies, run:")
        print("pip install -r requirements.txt")
    
    print("=" * 60)

if __name__ == "__main__":
    main()


