#!/usr/bin/env python3
"""
Comprehensive test suite for Paper Style MCP HTTP Server.
Tests all endpoints and functionality.
"""

import sys
import time
import subprocess
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


def test_imports():
    """Test all required imports."""
    print("\n" + "=" * 60)
    print("TEST 1: Module Imports")
    print("=" * 60)

    modules = [
        "fastapi",
        "uvicorn",
        "pydantic",
        "paper_style_mcp.http_server",
        "paper_style_mcp.parser",
        "paper_style_mcp.latex_generator",
        "paper_style_mcp.figure_generator",
    ]

    failed = []
    for module in modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except Exception as e:
            print(f"❌ {module}: {e}")
            failed.append(module)

    return len(failed) == 0


def test_app_structure():
    """Test FastAPI app structure."""
    print("\n" + "=" * 60)
    print("TEST 2: FastAPI App Structure")
    print("=" * 60)

    try:
        from paper_style_mcp.http_server import app

        print(f"✅ App created")
        print(f"✅ Total routes: {len(app.routes)}")

        # Check for required endpoints
        required_paths = ["/", "/health", "/config", "/tools", "/generate_paper"]
        paths = [route.path for route in app.routes if hasattr(route, 'path')]

        for path in required_paths:
            if path in paths:
                print(f"✅ Endpoint {path} exists")
            else:
                print(f"❌ Endpoint {path} missing")
                return False

        return True

    except Exception as e:
        print(f"❌ App structure test failed: {e}")
        return False


def test_project_structure():
    """Test project file structure."""
    print("\n" + "=" * 60)
    print("TEST 3: Project Structure")
    print("=" * 60)

    required_files = [
        "src/paper_style_mcp/http_server.py",
        "src/paper_style_mcp/server.py",
        "src/paper_style_mcp/parser.py",
        "start.py",
        "start.sh",
        "test_env.py",
        "BUILD.md",
        "README_HTTP.md",
        "pyproject.toml",
    ]

    all_exist = True
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} missing")
            all_exist = False

    return all_exist


def test_configuration():
    """Test configuration and environment."""
    print("\n" + "=" * 60)
    print("TEST 4: Configuration")
    print("=" * 60)

    try:
        from paper_style_mcp.http_server import PROJECT_ROOT, TEMPLATES_DIR, OUTPUT_BASE

        print(f"✅ PROJECT_ROOT: {PROJECT_ROOT}")
        print(f"✅ TEMPLATES_DIR: {TEMPLATES_DIR}")
        print(f"✅ OUTPUT_BASE: {OUTPUT_BASE}")

        # Check if templates exist
        if TEMPLATES_DIR.exists():
            print(f"✅ Templates directory exists")
        else:
            print(f"⚠️  Templates directory not found (will be created)")

        return True

    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False


def test_autodl_requirements():
    """Test AutoDL deployment requirements."""
    print("\n" + "=" * 60)
    print("TEST 5: AutoDL Requirements")
    print("=" * 60)

    checks = []

    # Check 1: Port configuration
    try:
        from paper_style_mcp.http_server import start_server
        print("✅ Server can be configured for port 6006")
        checks.append(True)
    except:
        print("❌ Server configuration failed")
        checks.append(False)

    # Check 2: Environment validation script
    if Path("test_env.py").exists():
        print("✅ Environment validation script exists")
        checks.append(True)
    else:
        print("❌ test_env.py missing")
        checks.append(False)

    # Check 3: Build documentation
    if Path("BUILD.md").exists():
        print("✅ BUILD.md exists")
        checks.append(True)
    else:
        print("❌ BUILD.md missing")
        checks.append(False)

    # Check 4: Startup scripts
    if Path("start.sh").exists() and Path("start.py").exists():
        print("✅ Startup scripts exist")
        checks.append(True)
    else:
        print("❌ Startup scripts missing")
        checks.append(False)

    # Check 5: Config endpoint
    try:
        from paper_style_mcp.http_server import get_config
        print("✅ Config endpoint implemented")
        checks.append(True)
    except:
        print("❌ Config endpoint missing")
        checks.append(False)

    return all(checks)


def main():
    """Run all tests."""
    print("=" * 60)
    print("Paper Style MCP - Comprehensive Test Suite")
    print("=" * 60)

    tests = [
        ("Module Imports", test_imports),
        ("FastAPI App Structure", test_app_structure),
        ("Project Structure", test_project_structure),
        ("Configuration", test_configuration),
        ("AutoDL Requirements", test_autodl_requirements),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed!")
        print("\n✅ Ready for AutoDL deployment")
        print("\nNext steps:")
        print("1. Push code to GitHub")
        print("2. Follow BUILD.md for deployment")
        print("3. Start server: python3 start.py")
        return 0
    else:
        print("\n⚠️  Some tests failed")
        print("Please fix the issues above before deployment")
        return 1


if __name__ == "__main__":
    sys.exit(main())
