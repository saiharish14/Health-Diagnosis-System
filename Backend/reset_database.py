#!/usr/bin/env python3
"""
Reset database script - Use this to recreate the database with fresh data
"""

import os
from app import create_app
from models import db
from utils.seed_data import seed_database

def reset_database():
    """Reset the database and recreate all tables with fresh data"""
    
    print("=" * 60)
    print("🗄️  Resetting Health Diagnosis System Database")
    print("=" * 60)
    
    # Create app instance
    app = create_app('development')
    
    with app.app_context():
        try:
            # Drop all tables
            print("Dropping existing tables...")
            db.drop_all()
            
            # Create all tables
            print("Creating new tables...")
            db.create_all()
            
            # Seed with fresh data
            print("Seeding database with fresh data...")
            seed_database()
            
            print("✅ Database reset completed successfully!")
            print("✅ All tables created")
            print("✅ Sample data inserted")
            
        except Exception as e:
            print(f"❌ Error resetting database: {e}")
            return False
    
    return True

if __name__ == "__main__":
    success = reset_database()
    if success:
        print("\n🎉 Database is ready! You can now start the server.")
        print("Run: python run.py")
    else:
        print("\n❌ Database reset failed. Please check the errors above.")


