#!/usr/bin/env python3
"""
Quick test to verify the server is working
"""

import requests
import time

def test_server():
    """Test if the server is running and responding"""
    base_url = "http://localhost:5000"
    
    print("Testing server endpoints...")
    
    # Wait a moment for server to start
    time.sleep(2)
    
    try:
        # Test health check
        print("Testing health check...")
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check working!")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    try:
        # Test home page
        print("\nTesting home page...")
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Home page working!")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    try:
        # Test hospitals page
        print("\nTesting hospitals page...")
        response = requests.get(f"{base_url}/hospitals", timeout=5)
        if response.status_code == 200:
            print("✅ Hospitals page working!")
        else:
            print(f"❌ Hospitals page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_server()


