"""Simple test client for Paper Style MCP HTTP Server."""

import requests
import json
from pathlib import Path


def test_server(base_url="http://localhost:6006"):
    """Test all server endpoints."""
    print("=" * 60)
    print("Testing Paper Style MCP HTTP Server")
    print("=" * 60)

    # Test 1: Root endpoint
    print("\n1. Testing root endpoint...")
    try:
        response = requests.get(f"{base_url}/")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    # Test 2: Health check
    print("\n2. Testing health check...")
    try:
        response = requests.get(f"{base_url}/health")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    # Test 3: Configuration endpoint
    print("\n3. Testing configuration endpoint...")
    try:
        response = requests.get(f"{base_url}/config")
        print(f"   Status: {response.status_code}")
        config = response.json()
        print(f"   Server URL: {config['server']['url']}")
        print(f"   Protocol: {config['server']['protocol']}")
        print(f"   Available endpoints: {len(config['endpoints'])}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    # Test 4: List tools
    print("\n4. Testing tools list...")
    try:
        response = requests.get(f"{base_url}/tools")
        print(f"   Status: {response.status_code}")
        tools = response.json()
        print(f"   Available tools: {len(tools['tools'])}")
        for tool in tools['tools']:
            print(f"     - {tool['name']}: {tool['endpoint']}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    # Test 5: API documentation
    print("\n5. Testing API documentation...")
    try:
        response = requests.get(f"{base_url}/docs")
        print(f"   Status: {response.status_code}")
        print(f"   API docs available at: {base_url}/docs")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)


if __name__ == "__main__":
    import sys
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:6006"
    test_server(base_url)
