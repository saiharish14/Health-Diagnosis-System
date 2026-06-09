#!/usr/bin/env python3
"""
Test script to verify CSS files are being served correctly
"""

import requests
import os

def test_css_serving():
    """Test if CSS files are being served correctly"""
    base_url = "http://localhost:5000"
    
    print("Testing CSS file serving...")
    
    try:
        # Test CSS file
        response = requests.get(f"{base_url}/css/style.css")
        if response.status_code == 200:
            print("✅ CSS file is being served correctly!")
            print(f"Content-Type: {response.headers.get('Content-Type', 'Unknown')}")
            print(f"File size: {len(response.content)} bytes")
        else:
            print(f"❌ CSS file failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing CSS: {e}")
    
    try:
        # Test home page
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Home page is accessible")
            # Check if CSS link is in the HTML
            if 'css/style.css' in response.text:
                print("✅ CSS link found in HTML")
            else:
                print("❌ CSS link not found in HTML")
        else:
            print(f"❌ Home page failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error accessing home page: {e}")

if __name__ == "__main__":
    test_css_serving()


