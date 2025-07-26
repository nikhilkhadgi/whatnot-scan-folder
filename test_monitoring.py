#!/usr/bin/env python3
"""
Test the integrated monitoring functionality by creating a test file
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

def create_test_file():
    """Create a test file in Downloads folder to test monitoring"""
    
    downloads_path = Path.home() / "Downloads"
    
    # Create a test filename with current date/time
    now = datetime.now()
    date_str = now.strftime('%Y%m%d')
    time_str = now.strftime('%H%M%S')
    test_filename = f"{date_str}-{time_str}-product-999.png"
    
    # Create the test file path
    test_file_path = downloads_path / test_filename
    
    # Create a simple test image (1x1 pixel PNG)
    # This is a minimal valid PNG file
    png_data = bytes([
        0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A,  # PNG signature
        0x00, 0x00, 0x00, 0x0D,  # IHDR chunk length
        0x49, 0x48, 0x44, 0x52,  # IHDR
        0x00, 0x00, 0x00, 0x01,  # Width: 1
        0x00, 0x00, 0x00, 0x01,  # Height: 1
        0x08, 0x02,              # Bit depth: 8, Color type: 2 (RGB)
        0x00, 0x00, 0x00,        # Compression, filter, interlace
        0x90, 0x77, 0x53, 0xDE,  # CRC
        0x00, 0x00, 0x00, 0x0C,  # IDAT chunk length
        0x49, 0x44, 0x41, 0x54,  # IDAT
        0x08, 0x99, 0x01, 0x01, 0x00, 0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x00,
        0x02, 0x00, 0x01,        # IDAT data
        0xE5, 0x27, 0xDE, 0xFC,  # CRC
        0x00, 0x00, 0x00, 0x00,  # IEND chunk length
        0x49, 0x45, 0x4E, 0x44,  # IEND
        0xAE, 0x42, 0x60, 0x82   # CRC
    ])
    
    # Write the test file
    try:
        with open(test_file_path, 'wb') as f:
            f.write(png_data)
        
        print(f"✅ Created test file: {test_filename}")
        print(f"📁 Location: {test_file_path}")
        print("🔍 If the Product Monitor app is running and monitoring is active,")
        print("   this file should appear in the log within a few seconds!")
        
        return test_file_path
        
    except Exception as e:
        print(f"❌ Error creating test file: {e}")
        return None

def cleanup_test_file(file_path):
    """Clean up the test file"""
    try:
        if file_path and file_path.exists():
            file_path.unlink()
            print(f"🧹 Cleaned up test file: {file_path.name}")
    except Exception as e:
        print(f"⚠️  Error cleaning up test file: {e}")

if __name__ == "__main__":
    print("🧪 Creating test file for Product Monitor...")
    test_file = create_test_file()
    
    if test_file:
        print("\n💡 To test the monitoring:")
        print("1. Make sure Product Monitor app is running")
        print("2. Click 'Start Monitor' in the app")
        print("3. Watch the Monitor Log for the new file detection")
        print("4. Check the Log Viewer tab to see the file listed")
        
        input("\nPress Enter to clean up the test file...")
        cleanup_test_file(test_file)
