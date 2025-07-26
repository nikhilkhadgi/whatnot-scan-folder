#!/bin/bash
"""
Build script for Product Monitor App

This script creates different types of distributions:
1. macOS App Bundle (.app)
2. DMG installer
3. Standalone executable
"""

# Exit on any error
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# App configuration
APP_NAME="Product Monitor"
VENV_PATH="/Users/nikhilkhadgi/Projects/whatnot-scan-folder/.venv"
SCRIPT_PATH="gui_app.py"

echo -e "${BLUE}🚀 Building Product Monitor App...${NC}"

# Activate virtual environment
source "${VENV_PATH}/bin/activate"

# Clean previous builds
echo -e "${YELLOW}🧹 Cleaning previous builds...${NC}"
rm -rf build dist *.spec

# Create the app bundle
echo -e "${BLUE}📦 Creating macOS App Bundle...${NC}"
pyinstaller \
    --onedir \
    --windowed \
    --name "$APP_NAME" \
    --clean \
    --noconfirm \
    --add-data "product_files_log.json:." \
    --add-data "view_log.py:." \
    --add-data "download_monitor.py:." \
    --hidden-import="PIL._tkinter_finder" \
    "$SCRIPT_PATH"

# Check if app was created successfully
if [ -d "dist/$APP_NAME.app" ]; then
    echo -e "${GREEN}✅ App bundle created successfully!${NC}"
    echo -e "${GREEN}   Location: dist/$APP_NAME.app${NC}"
    
    # Make the app executable
    chmod +x "dist/$APP_NAME.app/Contents/MacOS/$APP_NAME"
    
    # Show app info
    echo -e "${BLUE}📊 App Information:${NC}"
    echo "   Name: $APP_NAME"
    echo "   Size: $(du -sh "dist/$APP_NAME.app" | cut -f1)"
    echo "   Path: $(pwd)/dist/$APP_NAME.app"
    
    # Create a launcher script for development
    echo -e "${BLUE}🔧 Creating launcher script...${NC}"
    cat > launch_app.sh << EOF
#!/bin/bash
# Quick launcher for Product Monitor App
cd "$(dirname "\$0")"
open "dist/$APP_NAME.app"
EOF
    chmod +x launch_app.sh
    
    echo -e "${GREEN}✅ Build completed successfully!${NC}"
    echo -e "${YELLOW}💡 Usage:${NC}"
    echo "   - Double-click: dist/$APP_NAME.app"
    echo "   - Terminal: open 'dist/$APP_NAME.app'"
    echo "   - Quick launch: ./launch_app.sh"
    
else
    echo -e "${RED}❌ App bundle creation failed!${NC}"
    exit 1
fi
