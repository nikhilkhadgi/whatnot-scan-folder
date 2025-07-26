#!/bin/bash
# Create DMG installer for macOS

APP_NAME="Product Monitor"
DMG_NAME="ProductMonitor-Installer"
SOURCE_DIR="dist/$APP_NAME.app"
DMG_DIR="dmg_temp"

if [ ! -d "$SOURCE_DIR" ]; then
    echo "❌ App not found. Build it first with: ./build_app.sh"
    exit 1
fi

echo "📦 Creating DMG installer..."

# Create temporary DMG directory
rm -rf "$DMG_DIR"
mkdir "$DMG_DIR"

# Copy app to DMG directory
cp -R "$SOURCE_DIR" "$DMG_DIR/"

# Create Applications symlink
ln -s /Applications "$DMG_DIR/Applications"

# Create DMG
hdiutil create -volname "$APP_NAME" -srcfolder "$DMG_DIR" -ov -format UDZO "$DMG_NAME.dmg"

# Cleanup
rm -rf "$DMG_DIR"

echo "✅ DMG created: $DMG_NAME.dmg"
echo "   Users can now drag the app to Applications!"
