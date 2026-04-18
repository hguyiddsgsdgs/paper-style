"""Minimal test to verify HTTP server setup."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

print("Testing Paper Style MCP HTTP Server Setup")
print("=" * 60)

# Test 1: Basic imports
print("\n1. Testing basic imports...")
try:
    import fastapi
    print(f"   ✅ FastAPI {fastapi.__version__}")
except ImportError as e:
    print(f"   ❌ FastAPI import failed: {e}")
    sys.exit(1)

try:
    import uvicorn
    print(f"   ✅ Uvicorn")
except ImportError as e:
    print(f"   ❌ Uvicorn import failed: {e}")
    sys.exit(1)

# Test 2: Import http_server module
print("\n2. Testing http_server module...")
try:
    from paper_style_mcp import http_server
    print("   ✅ http_server module imported")
except Exception as e:
    print(f"   ❌ Import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Check FastAPI app
print("\n3. Testing FastAPI app...")
try:
    app = http_server.app
    print(f"   ✅ FastAPI app created")
    print(f"   ✅ Routes: {len(app.routes)}")
except Exception as e:
    print(f"   ❌ App check failed: {e}")
    sys.exit(1)

# Test 4: List endpoints
print("\n4. Available endpoints:")
for route in app.routes:
    if hasattr(route, 'path') and hasattr(route, 'methods'):
        methods = ','.join(route.methods) if route.methods else 'N/A'
        print(f"   - {methods:6} {route.path}")

print("\n" + "=" * 60)
print("✅ All tests passed!")
print("=" * 60)
print("\nTo start the server, run:")
print("  python3 start.py")
print("\nOr directly with uvicorn:")
print("  uvicorn paper_style_mcp.http_server:app --host 0.0.0.0 --port 6006")
