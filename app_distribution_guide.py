#!/usr/bin/env python3
"""
App Distribution Guide for Product Monitor

This guide shows different ways to package and distribute your Python GUI app
so users can run it like any other macOS application.
"""

import os
import subprocess
from pathlib import Path

class AppDistributionGuide:
    
    def __init__(self):
        self.app_name = "Product Monitor"
        self.script_name = "gui_app.py"
        
    def show_distribution_options(self):
        """Show all available distribution methods"""
        
        print("🎯 APP DISTRIBUTION OPTIONS FOR MACOS")
        print("=" * 60)
        
        print("\n1️⃣  PYINSTALLER - RECOMMENDED")
        print("   Creates: .app bundle (like other macOS apps)")
        print("   Usage: Double-click to run")
        print("   Size: ~50-100MB (includes Python + dependencies)")
        print("   Command: pyinstaller --windowed --onedir gui_app.py")
        
        print("\n2️⃣  PY2APP - macOS NATIVE")
        print("   Creates: Native macOS .app with proper integration")
        print("   Usage: Installs like other Mac apps")
        print("   Size: Smaller, better macOS integration")
        print("   Command: python setup.py py2app")
        
        print("\n3️⃣  PLATYPUS - SCRIPT WRAPPER")
        print("   Creates: Native app wrapper around Python script")
        print("   Usage: Lightweight, fast startup")
        print("   Size: Very small (~5MB)")
        print("   GUI: Uses Platypus app to create wrapper")
        
        print("\n4️⃣  BRIEFCASE - CROSS-PLATFORM")
        print("   Creates: Native packages for multiple platforms")
        print("   Usage: Professional distribution")
        print("   Size: Medium, includes only needed components")
        print("   Command: briefcase create && briefcase build")
        
        print("\n5️⃣  DOCKER + GUI")
        print("   Creates: Containerized app with GUI forwarding")
        print("   Usage: Consistent across all systems")
        print("   Size: Large, includes full environment")
        print("   Command: docker run -e DISPLAY=:0 app")
        
    def create_pyinstaller_setup(self):
        """Create comprehensive PyInstaller setup"""
        
        print("\n🚀 PYINSTALLER SETUP (RECOMMENDED)")
        print("=" * 50)
        
        # Create spec file for advanced configuration
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{self.script_name}'],
    pathex=[],
    binaries=[],
    datas=[
        ('product_files_log.json', '.'),
        ('view_log.py', '.'),
        ('download_monitor.py', '.'),
    ],
    hiddenimports=[
        'PIL._tkinter_finder',
        'tkinter',
        '_tkinter',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='{self.app_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='{self.app_name}',
)

app = BUNDLE(
    coll,
    name='{self.app_name}.app',
    icon='app_icon.icns',
    bundle_identifier='com.yourname.productmonitor',
    info_plist={{
        'CFBundleName': '{self.app_name}',
        'CFBundleDisplayName': '{self.app_name}',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.14.0',
    }},
)
'''
        
        with open(f'{self.app_name}.spec', 'w') as f:
            f.write(spec_content)
        
        print(f"✅ Created {self.app_name}.spec")
        print("   Now run: pyinstaller 'Product Monitor.spec'")
        
    def create_launch_scripts(self):
        """Create various launcher scripts"""
        
        print("\n📱 LAUNCHER SCRIPTS")
        print("=" * 30)
        
        # macOS launcher
        macos_launcher = f'''#!/bin/bash
# macOS Launcher for {self.app_name}
cd "$(dirname "$0")"

if [ -f "dist/{self.app_name}.app/Contents/MacOS/{self.app_name}" ]; then
    open "dist/{self.app_name}.app"
else
    echo "❌ App not found. Run: ./build_app.sh first"
fi
'''
        
        with open('launch_macos.sh', 'w') as f:
            f.write(macos_launcher)
        os.chmod('launch_macos.sh', 0o755)
        
        # Python direct launcher (fallback)
        python_launcher = f'''#!/bin/bash
# Direct Python launcher (requires Python + dependencies)
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    .venv/bin/python {self.script_name}
else
    python3 {self.script_name}
fi
'''
        
        with open('launch_python.sh', 'w') as f:
            f.write(python_launcher)
        os.chmod('launch_python.sh', 0o755)
        
        print("✅ Created launcher scripts:")
        print("   - launch_macos.sh (for .app bundle)")
        print("   - launch_python.sh (direct Python)")
        
    def show_user_installation_guide(self):
        """Show guide for end users"""
        
        print("\n👥 END USER INSTALLATION GUIDE")
        print("=" * 40)
        
        guide = f'''
🎯 FOR END USERS - How to Install {self.app_name}

METHOD 1: DRAG & DROP INSTALLATION
1. Download the {self.app_name}.app file
2. Drag it to your Applications folder
3. Double-click to run (just like any Mac app!)

METHOD 2: DIRECT RUN
1. Download the {self.app_name}.app file
2. Double-click to run from Downloads
3. Move to Applications if you like it

🔒 SECURITY NOTES:
- First run: Right-click → Open (to bypass Gatekeeper)
- Or: System Preferences → Security → Allow
- The app is safe but not code-signed

💡 FEATURES:
- Monitor Downloads folder automatically
- View and analyze product files
- Generate PDF shipping orders
- Find missing items in sequences

🆘 TROUBLESHOOTING:
- Won't open? Try right-click → Open
- Still issues? Run ./launch_python.sh in Terminal
- Need help? Check the README file
'''
        
        with open('USER_GUIDE.md', 'w') as f:
            f.write(guide)
        
        print("✅ Created USER_GUIDE.md")
        
    def create_dmg_installer(self):
        """Create DMG installer instructions"""
        
        print("\n💿 DMG INSTALLER CREATION")
        print("=" * 35)
        
        dmg_script = '''#!/bin/bash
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
'''
        
        with open('create_dmg.sh', 'w') as f:
            f.write(dmg_script)
        os.chmod('create_dmg.sh', 0o755)
        
        print("✅ Created create_dmg.sh")
        print("   Run this after building the app to create an installer")

def main():
    """Main function"""
    guide = AppDistributionGuide()
    
    guide.show_distribution_options()
    guide.create_pyinstaller_setup()
    guide.create_launch_scripts()
    guide.show_user_installation_guide()
    guide.create_dmg_installer()
    
    print("\n🎉 APP DISTRIBUTION SETUP COMPLETE!")
    print("=" * 50)
    print("Next steps:")
    print("1. Run: ./build_app.sh (creates the .app)")
    print("2. Test: ./launch_macos.sh")
    print("3. Optional: ./create_dmg.sh (creates installer)")
    print("4. Distribute: Share the .app or .dmg file")
    print("\n💡 Your app will behave like any other macOS application!")

if __name__ == "__main__":
    main()
