#!/usr/bin/env python3
"""
Test script to verify frontend integration
"""

import requests
import json

def test_backend_endpoints():
    """Test if backend endpoints are working"""
    base_url = "http://localhost:5000"
    
    print("Testing Backend Endpoints...")
    
    # Test health check
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            print("✅ Health check endpoint working")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
    
    # Test hospitals endpoint
    try:
        response = requests.get(f"{base_url}/api/hospitals/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Hospitals endpoint working - Found {len(data.get('hospitals', []))} hospitals")
        else:
            print(f"❌ Hospitals endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Hospitals endpoint error: {e}")
    
    # Test frontend pages
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Home page accessible")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Home page error: {e}")
    
    try:
        response = requests.get(f"{base_url}/hospitals")
        if response.status_code == 200:
            print("✅ Hospitals page accessible")
        else:
            print(f"❌ Hospitals page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Hospitals page error: {e}")

def main():
    """Main test function"""
    print("=" * 60)
    print("🏥 Health Diagnosis System - Frontend Integration Test")
    print("=" * 60)
    
    test_backend_endpoints()
    
    print("\n" + "=" * 60)
    print("🎯 Test Complete!")
    print("If all tests passed, your system is ready!")
    print("=" * 60)

if __name__ == "__main__":
    main()


