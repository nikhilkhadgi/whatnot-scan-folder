#!/usr/bin/env python3
"""
Log viewer utility for the download monitor.

This script displays the contents of the product_files_log.json file in a readable format.
"""

import json
import sys
from pathlib import Path
from datetime import datetime

def load_log_data(log_file="product_files_log.json"):
    """Load and return log data"""
    log_path = Path(log_file)
    
    if not log_path.exists():
        print(f"❌ Log file not found: {log_path}")
        return None
    
    try:
        with open(log_path, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Error reading JSON file: {e}")
        return None
    except Exception as e:
        print(f"❌ Error opening file: {e}")
        return None

def format_entry(entry, index):
    """Format a single log entry for display"""
    print(f"\n📁 Entry #{index + 1}")
    print("-" * 30)
    print(f"Filename:     {entry.get('filename', 'N/A')}")
    print(f"Date:         {entry.get('date', 'N/A')}")
    print(f"Time:         {entry.get('time', 'N/A')}")
    print(f"Item Number:  {entry.get('item_number', 'N/A')}")
    print(f"File Path:    {entry.get('file_path', 'N/A')}")
    print(f"Detected At:  {entry.get('detected_at', 'N/A')}")

def display_summary(data):
    """Display summary statistics"""
    if not data:
        return
    
    total_files = len(data)
    item_numbers = [entry.get('item_number') for entry in data if entry.get('item_number')]
    
    print(f"\n📊 SUMMARY")
    print("=" * 40)
    print(f"Total Files:      {total_files}")
    
    if item_numbers:
        print(f"Item Range:       {min(item_numbers)} - {max(item_numbers)}")
        print(f"Unique Items:     {len(set(item_numbers))}")
    
    # Group by date
    dates = {}
    for entry in data:
        date = entry.get('date', 'Unknown')
        dates[date] = dates.get(date, 0) + 1
    
    if dates:
        print(f"Dates Found:      {len(dates)}")
        for date, count in sorted(dates.items()):
            print(f"  {date}: {count} files")

def main():
    """Main function"""
    log_file = "product_files_log.json"
    
    # Check if custom log file path is provided
    if len(sys.argv) > 1:
        log_file = sys.argv[1]
    
    print(f"📖 Reading log file: {log_file}")
    
    # Load data
    data = load_log_data(log_file)
    if data is None:
        return 1
    
    if not data:
        print("📝 Log file is empty - no product files have been detected yet.")
        return 0
    
    # Display options
    print(f"\n🎯 Found {len(data)} logged files")
    print("\nDisplay options:")
    print("1. Show all entries")
    print("2. Show summary only")
    print("3. Show latest 5 entries")
    print("4. Search by item number")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == "1":
        print("\n" + "=" * 50)
        print("ALL ENTRIES")
        print("=" * 50)
        for i, entry in enumerate(data):
            format_entry(entry, i)
        display_summary(data)
        
    elif choice == "2":
        display_summary(data)
        
    elif choice == "3":
        print("\n" + "=" * 50)
        print("LATEST 5 ENTRIES")
        print("=" * 50)
        latest = data[-5:] if len(data) > 5 else data
        for i, entry in enumerate(latest):
            format_entry(entry, len(data) - len(latest) + i)
            
    elif choice == "4":
        try:
            search_item = int(input("Enter item number to search for: "))
            matches = [entry for entry in data if entry.get('item_number') == search_item]
            
            if matches:
                print(f"\n🔍 Found {len(matches)} file(s) with item number {search_item}:")
                for i, entry in enumerate(matches):
                    format_entry(entry, i)
            else:
                print(f"❌ No files found with item number {search_item}")
                
        except ValueError:
            print("❌ Invalid item number")
            return 1
    else:
        print("❌ Invalid option")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
