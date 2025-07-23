#!/usr/bin/env python3
"""
Test script to create sample files for testing the download monitor.

This script creates sample PNG files in the Downloads folder with the correct naming pattern
to test the monitoring functionality.
"""

import os
import shutil
from pathlib import Path
from datetime import datetime

def create_test_files():
    """Create test PNG files in Downloads folder"""
    downloads = Path.home() / "Downloads"
    
    if not downloads.exists():
        print(f"❌ Downloads folder not found: {downloads}")
        return
    
    # Sample filenames to create
    test_files = [
        "20250722-192745-product-357.png",
        "20250722-143022-product-128.png",
        "20250722-095530-product-999.png"
    ]
    
    # Create a small PNG file (1x1 pixel transparent PNG)
    png_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00IEND\xaeB`\x82'
    
    created_count = 0
    for filename in test_files:
        file_path = downloads / filename
        
        if file_path.exists():
            print(f"⚠️  File already exists: {filename}")
            continue
        
        try:
            with open(file_path, 'wb') as f:
                f.write(png_data)
            print(f"✅ Created test file: {filename}")
            created_count += 1
        except Exception as e:
            print(f"❌ Failed to create {filename}: {e}")
    
    print(f"\n📊 Created {created_count} test files in Downloads folder")
    
    if created_count > 0:
        print("\n🎯 You can now run the monitor script to see it detect these files:")
        print("   python download_monitor.py")

def clean_test_files():
    """Remove test files from Downloads folder"""
    downloads = Path.home() / "Downloads"
    
    test_pattern = "*-*-product-*.png"
    removed_count = 0
    
    for file_path in downloads.glob(test_pattern):
        try:
            file_path.unlink()
            print(f"🗑️  Removed: {file_path.name}")
            removed_count += 1
        except Exception as e:
            print(f"❌ Failed to remove {file_path.name}: {e}")
    
    print(f"\n📊 Removed {removed_count} test files")

def main():
    print("🧪 Download Monitor Test Utility")
    print("=" * 40)
    print("1. Create test files")
    print("2. Clean test files")
    print("3. Exit")
    
    while True:
        choice = input("\nSelect an option (1-3): ").strip()
        
        if choice == "1":
            create_test_files()
            break
        elif choice == "2":
            clean_test_files()
            break
        elif choice == "3":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please select 1, 2, or 3.")

if __name__ == "__main__":
    main()
