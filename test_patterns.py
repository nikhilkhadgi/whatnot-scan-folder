#!/usr/bin/env python3

import re
import sys
sys.path.append('.')

def test_patterns():
    # Test the actual pattern from our code
    from download_monitor import DownloadMonitor
    
    monitor = DownloadMonitor("/tmp/test.json")
    
    # Test filenames from the screenshot
    test_files = [
        "beautyseller-#548-20250726-174822.png",
        "beautyseller-#549-20250726-174850.png", 
        "beautyseller-#550-20250726-174859.png",
        "madsluxe-#455-20250726-143022.png"
    ]
    
    print("🧪 Testing current regex pattern...")
    print(f"Pattern: {monitor.pattern.pattern}")
    print("=" * 60)
    
    for filename in test_files:
        print(f"\n📁 Testing: {filename}")
        result = monitor.parse_filename(filename)
        
        if result:
            print(f"✅ Parsed successfully:")
            print(f"   Seller: {result.get('seller', 'N/A')}")
            print(f"   Item#: {result.get('item_number', 'N/A')}")
            print(f"   Date: {result.get('date', 'N/A')}")
            print(f"   Time: {result.get('time', 'N/A')}")
        else:
            print(f"❌ Failed to parse")
            
            # Try manual regex test
            match = monitor.pattern.match(filename)
            if match:
                print(f"   Groups: {match.groups()}")
            else:
                print(f"   No regex match")

if __name__ == "__main__":
    test_patterns()
