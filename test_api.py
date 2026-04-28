#!/usr/bin/env python3
"""
Test script for LINE Chatbot API endpoints
Run this script to test the bot's functionality
"""

import requests
import json
from datetime import datetime
from pathlib import Path

# Configuration
BASE_URL = 'http://localhost:5001'
TEST_USER_ID = 'test_user_12345'

def print_section(title):
    """Print a formatted section title"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_response(response, label="Response"):
    """Pretty print API response"""
    print(f"\n{label}:")
    print(f"  Status Code: {response.status_code}")
    try:
        data = response.json()
        print(f"  Data: {json.dumps(data, indent=4, ensure_ascii=False)}")
    except:
        print(f"  Text: {response.text}")

def test_health():
    """Test health check endpoint"""
    print_section("Testing Health Check")
    try:
        response = requests.get(f'{BASE_URL}/health')
        print_response(response, "Health Check")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_index():
    """Test index endpoint"""
    print_section("Testing Index Endpoint")
    try:
        response = requests.get(f'{BASE_URL}/')
        print_response(response, "Index")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_history():
    """Test GET /history/<user_id> endpoint"""
    print_section(f"Testing GET /history/{TEST_USER_ID}")
    try:
        response = requests.get(f'{BASE_URL}/history/{TEST_USER_ID}')
        print_response(response, "GET History")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_delete_history():
    """Test DELETE /history/<user_id> endpoint"""
    print_section(f"Testing DELETE /history/{TEST_USER_ID}")
    try:
        response = requests.delete(f'{BASE_URL}/history/{TEST_USER_ID}')
        print_response(response, "DELETE History")
        return response.status_code in [200, 404]
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_nonexistent_endpoint():
    """Test error handling for non-existent endpoint"""
    print_section("Testing Error Handling (404)")
    try:
        response = requests.get(f'{BASE_URL}/nonexistent')
        print_response(response, "Non-existent Endpoint")
        return response.status_code == 404
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_conversation_flow():
    """Test a simulated conversation flow"""
    print_section("Testing Conversation Flow")
    
    test_conversations = [
        {
            'user_id': 'user_001',
            'messages': ['你好', '今天天氣如何', '謝謝你']
        },
        {
            'user_id': 'user_002',
            'messages': ['Hi', 'Who are you', 'Bye']
        }
    ]
    
    print("Note: This test simulates conversation storage by checking API responses")
    print("In real scenario, messages are sent via LINE webhook")
    
    for conv in test_conversations:
        user_id = conv['user_id']
        print(f"\n📝 Testing user: {user_id}")
        
        # Get history (should be empty initially)
        response = requests.get(f'{BASE_URL}/history/{user_id}')
        if response.status_code == 200:
            history = response.json().get('history', [])
            print(f"   History count: {len(history)}")
        
        # Delete history
        response = requests.delete(f'{BASE_URL}/history/{user_id}')
        if response.status_code in [200, 404]:
            print(f"   ✅ Cleanup successful")
    
    return True

def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("  LINE Chatbot - API Test Suite")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)
    
    # Check if server is running
    print("\n⏳ Checking if server is running at " + BASE_URL)
    try:
        response = requests.get(f'{BASE_URL}/health', timeout=2)
        print("✅ Server is running!")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running!")
        print(f"   Please start the server: python app.py")
        print(f"   The server should be listening on {BASE_URL}")
        return False
    except Exception as e:
        print(f"❌ Error connecting to server: {e}")
        return False
    
    # Run tests
    tests = [
        ("Index", test_index),
        ("Health Check", test_health),
        ("GET History", test_get_history),
        ("DELETE History", test_delete_history),
        ("Error Handling", test_nonexistent_endpoint),
        ("Conversation Flow", test_conversation_flow),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results[test_name] = False
    
    # Print summary
    print_section("Test Summary")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅ PASS" if passed_test else "❌ FAIL"
        print(f"  {status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("\n✅ All tests passed!")
        return True
    else:
        print(f"\n❌ {total - passed} test(s) failed")
        return False

if __name__ == '__main__':
    import sys
    success = main()
    sys.exit(0 if success else 1)
