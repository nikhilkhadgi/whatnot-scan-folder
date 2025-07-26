#!/bin/bash
# macOS Launcher for Product Monitor
cd "$(dirname "$0")"

if [ -f "dist/Product Monitor.app/Contents/MacOS/Product Monitor" ]; then
    open "dist/Product Monitor.app"
else
    echo "❌ App not found. Run: ./build_app.sh first"
fi
