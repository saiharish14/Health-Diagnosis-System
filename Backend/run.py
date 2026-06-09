#!/usr/bin/env python3
"""
Health Diagnosis System - Backend Server
Run this file to start the Flask development server
"""

import os
import sys
from app import create_app

def main():
    """Main function to run the application"""
    
    print("=" * 60)
    print("🏥 Health Diagnosis System - Backend Server")
    print("=" * 60)
    
    try:
        # Create application instance
        app = create_app('development')
        
        print("✅ Flask app created successfully")
        print("✅ Database initialized")
        print("✅ ML model loaded")
        print("=" * 60)
        print("🚀 Starting server...")
        print("📡 API available at: http://localhost:5000")
        print("🌐 Frontend available at: http://localhost:5000")
        print("💊 Health check: http://localhost:5000/api/health")
        print("🏥 Hospitals: http://localhost:5000/hospitals")
        print("🔍 Diagnosis: http://localhost:5000/diagnosis")
        print("=" * 60)
        print("Press Ctrl+C to stop the server")
        print("=" * 60)
        
        
        app.run(
            host='127.0.0.1',  # Use localhost instead of 0.0.0.0
            port=5000,
            debug=True,
            threaded=True,
            use_reloader=True
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("Please check the error above and try again")
        sys.exit(1)

if __name__ == "__main__":
    main()



