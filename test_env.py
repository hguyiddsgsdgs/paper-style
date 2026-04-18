#!/usr/bin/env python3
"""Environment validation script for AutoDL deployment."""

import sys
import os
from pathlib import Path


def check_python_version():
    """Check Python version."""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} (requires >= 3.10)")
        return False


def check_dependencies():
    """Check required dependencies."""
    print("\nChecking dependencies...")
    required = [
        "fastapi",
        "uvicorn",
        "mcp",
        "anthropic",
        "matplotlib",
        "seaborn",
        "pillow",
        "requests",
        "pydantic",
        "numpy",
        "pandas"
    ]

    missing = []
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} (missing)")
            missing.append(package)

    return len(missing) == 0


def check_project_structure():
    """Check project structure."""
    print("\nChecking project structure...")
    required_paths = [
        "src/paper_style_mcp",
        "src/paper_style_mcp/http_server.py",
        "src/paper_style_mcp/parser.py",
        "templates",
        "output",
        "temp"
    ]

    all_exist = True
    for path in required_paths:
        full_path = Path(path)
        if full_path.exists():
            print(f"✅ {path}")
        else:
            print(f"❌ {path} (missing)")
            all_exist = False

    return all_exist


def check_latex():
    """Check LaTeX installation."""
    print("\nChecking LaTeX installation...")
    import subprocess
    try:
        result = subprocess.run(
            ["pdflatex", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ {version_line}")
            return True
        else:
            print("❌ pdflatex not working properly")
            return False
    except FileNotFoundError:
        print("⚠️  pdflatex not found (optional for PDF compilation)")
        return True  # Not critical for basic functionality
    except Exception as e:
        print(f"⚠️  LaTeX check failed: {e}")
        return True


def test_basic_import():
    """Test basic module import."""
    print("\nTesting module import...")
    try:
        from paper_style_mcp import http_server
        print("✅ paper_style_mcp.http_server imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def test_server_startup():
    """Test if server can be initialized."""
    print("\nTesting server initialization...")
    try:
        from paper_style_mcp.http_server import app
        print("✅ FastAPI app initialized successfully")
        print(f"   Available endpoints: {len(app.routes)}")
        return True
    except Exception as e:
        print(f"❌ Server initialization failed: {e}")
        return False


def main():
    """Run all validation checks."""
    print("=" * 60)
    print("Paper Style MCP - Environment Validation")
    print("=" * 60)

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
        ("LaTeX", check_latex),
        ("Module Import", test_basic_import),
        ("Server Initialization", test_server_startup)
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} check failed with error: {e}")
            results.append((name, False))

    print("\n" + "=" * 60)
    print("Validation Summary")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")

    print(f"\nTotal: {passed}/{total} checks passed")

    if passed == total:
        print("\n🎉 Environment validation successful!")
        print("You can now start the server with: python start.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
