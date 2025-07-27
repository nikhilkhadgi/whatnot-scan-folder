# Product Monitor - macOS App Build & Distribution Guide

## Quick Build Instructions

### Method 1: Using the Build Script (Recommended)
```bash
./build_app.sh
```

### Method 2: Manual Build
```bash
# 1. Create and activate virtual environment
python3 -m venv venv_app
source venv_app/bin/activate

# 2. Install dependencies
pip install watchdog==4.0.0 reportlab==4.0.9 Pillow pyinstaller

# 3. Build the app
pyinstaller --onedir --windowed --name="Product Monitor" --noconfirm gui_app.py
```

## App Location
After building, the app will be located at:
```
dist/Product Monitor.app
```

## Running the App
```bash
open "dist/Product Monitor.app"
```

## Distribution
1. Navigate to the `dist/` folder
2. Right-click on `Product Monitor.app`
3. Select "Compress Product Monitor.app"
4. Share the created ZIP file

## Features of the Built App
- ✅ Supports new filename format: `seller-#XXX-YYYYMMDD-HHMMSS.png`
- ✅ Real-time monitoring of Downloads folder
- ✅ GUI with seller information display
- ✅ PDF export with embedded images and seller details
- ✅ Standalone macOS application (no Python installation required)

## Troubleshooting
- **App won't open**: Check macOS security settings (System Settings > Privacy & Security)
- **Permission denied**: Make sure the app has permission to access Downloads folder
- **Build fails**: Ensure all dependencies are installed in the virtual environment

## File Structure After Build
```
dist/
├── Product Monitor/          # Directory with all app files
└── Product Monitor.app/      # Standalone macOS app bundle
```

## App Requirements
- macOS 10.13 or later
- No additional software installation required (all dependencies bundled)
