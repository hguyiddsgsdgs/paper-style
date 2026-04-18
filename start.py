#!/usr/bin/env python3
"""Startup script for Paper Style MCP HTTP Server."""

import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from paper_style_mcp.http_server import start_server


def main():
    """Start the HTTP server."""
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 6006))

    print("=" * 60)
    print("Paper Style MCP HTTP Server")
    print("=" * 60)
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"Project Root: {project_root}")
    print("=" * 60)
    print(f"\n🚀 Starting server...")
    print(f"📍 Access at: http://{host}:{port}")
    print(f"📋 Configuration: http://{host}:{port}/config")
    print(f"❤️  Health check: http://{host}:{port}/health")
    print("\nPress Ctrl+C to stop the server\n")

    # Start server
    start_server(host=host, port=port)


if __name__ == "__main__":
    main()
