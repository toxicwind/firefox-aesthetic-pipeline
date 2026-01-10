#!/usr/bin/env python3
"""Server CLI - Launch FastAPI server
Replacement for shell-based server management.
"""
import argparse
import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from emergent_api.server import run_server


def main():
    parser = argparse.ArgumentParser(
        description="Firefox Aesthetic Pipeline API Server"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind to (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind to (default: 8000)"
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )
    
    args = parser.parse_args()
    
    print(f"Starting Firefox Aesthetic Pipeline API Server")
    print(f"Swagger UI: http://{args.host}:{args.port}/docs")
    print(f"ReDoc: http://{args.host}:{args.port}/redoc")
    
    run_server(host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
