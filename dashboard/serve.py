#!/usr/bin/env python3
"""
Serve the dashboard locally for review.

This is a convenience script for the human-facing demo page.
It is not a production server and not part of the MPC protocol itself.
"""

from __future__ import annotations

import argparse
import http.server
import os
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Serve the Osmiridium dashboard locally for review.",
    )
    parser.add_argument(
        "--dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory to serve from. Defaults to the dashboard folder.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8471,
        help="Port to bind. Defaults to 8471.",
    )
    args = parser.parse_args()

    root = args.dir
    if not root.is_dir():
        print(f"Error: dashboard directory not found: {root}", file=sys.stderr)
        return 2

    os.chdir(root)

    handler = http.server.SimpleHTTPRequestHandler
    server_address = ("", args.port)

    print(f"Serving dashboard from: {root}")
    print(f"Listening on: http://localhost:{args.port}")
    print("Ctrl-C to stop.")

    try:
        httpd = http.server.HTTPServer(server_address, handler)
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0
    except Exception as exc:
        print(f"Error starting server: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
