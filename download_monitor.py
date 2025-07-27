#!/usr/bin/env python3
"""
Downloads Folder Monitor Script

This script continuously monitors the Downloads folder for new image files
matching the pattern "seller-#XXX-YYYYMMDD-HHMMSS.png" and logs them to a JSON file.

Author: GitHub Copilot
Date: 2025-07-22
"""

import os
import json
import time
import re
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class DownloadMonitor(FileSystemEventHandler):
    def __init__(self, log_file="product_files_log.json"):
        self.log_file = Path(log_file)
        self.pattern = re.compile(r'^([^-]+)-#(\d+)-(\d{8})-(\d{6})\.png$')
        self.ensure_log_file_exists()
    
    def ensure_log_file_exists(self):
        """Create the JSON log file if it doesn't exist"""
        if not self.log_file.exists():
            with open(self.log_file, 'w') as f:
                json.dump([], f, indent=2)
            print(f"Created log file: {self.log_file}")
    
    def parse_filename(self, filename):
        """Parse the filename and extract components"""
        match = self.pattern.match(filename)
        if not match:
            return None
        
        seller_name, item_number, date_str, time_str = match.groups()
        
        # Parse date and time
        try:
            date_obj = datetime.strptime(date_str, '%Y%m%d').date()
            time_obj = datetime.strptime(time_str, '%H%M%S').time()
            
            return {
                'filename': filename,
                'seller': seller_name,
                'date': date_obj.strftime('%Y-%m-%d'),
                'time': time_obj.strftime('%H:%M:%S'),
                'date_raw': date_str,
                'time_raw': time_str,
                'product_string': 'product',
                'item_number': int(item_number),
                'detected_at': datetime.now().isoformat(),
                'file_path': None  # Will be set when file is detected
            }
        except ValueError as e:
            print(f"Error parsing date/time from {filename}: {e}")
            return None
    
    def load_log_data(self):
        """Load existing log data from JSON file"""
        try:
            with open(self.log_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_log_data(self, data):
        """Save log data to JSON file"""
        with open(self.log_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def log_file_info(self, file_info):
        """Add file information to the log"""
        log_data = self.load_log_data()
        
        # Check if file already exists in log (avoid duplicates)
        existing_files = [entry['filename'] for entry in log_data]
        if file_info['filename'] not in existing_files:
            log_data.append(file_info)
            self.save_log_data(log_data)
            print(f"✓ Logged new file: {file_info['filename']}")
            print(f"  Seller: {file_info['seller']}, Date: {file_info['date']}, Time: {file_info['time']}, Item: {file_info['item_number']}")
        else:
            print(f"⚠ File already in log: {file_info['filename']}")
    
    def on_created(self, event):
        """Handle file creation events"""
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        filename = file_path.name
        
        # Check if the file matches our pattern
        file_info = self.parse_filename(filename)
        if file_info:
            file_info['file_path'] = str(file_path)
            print(f"🔍 New product file detected: {filename}")
            self.log_file_info(file_info)
    
    def on_moved(self, event):
        """Handle file move events (sometimes downloads appear as moves)"""
        if event.is_directory:
            return
        
        dest_path = Path(event.dest_path)
        filename = dest_path.name
        
        # Check if the destination file matches our pattern
        file_info = self.parse_filename(filename)
        if file_info:
            file_info['file_path'] = str(dest_path)
            print(f"🔍 New product file moved to Downloads: {filename}")
            self.log_file_info(file_info)

def get_downloads_folder():
    """Get the Downloads folder path"""
    home = Path.home()
    downloads = home / "Downloads"
    
    if not downloads.exists():
        raise FileNotFoundError(f"Downloads folder not found: {downloads}")
    
    return str(downloads)

def scan_existing_files(monitor):
    """Scan existing files in Downloads folder on startup"""
    downloads_path = Path(get_downloads_folder())
    print(f"🔄 Scanning existing files in {downloads_path}")
    
    count = 0
    for file_path in downloads_path.glob("*.png"):
        filename = file_path.name
        file_info = monitor.parse_filename(filename)
        if file_info:
            file_info['file_path'] = str(file_path)
            file_info['detected_at'] = datetime.now().isoformat() + " (existing)"
            monitor.log_file_info(file_info)
            count += 1
    
    print(f"📊 Found {count} existing product files")

def main():
    """Main function to start monitoring"""
    try:
        downloads_folder = get_downloads_folder()
        print(f"📁 Monitoring Downloads folder: {downloads_folder}")
        
        # Create log file path in the current working directory
        log_file_path = Path.cwd() / "product_files_log.json"
        
        # Create monitor instance
        event_handler = DownloadMonitor(log_file_path)
        
        # Scan existing files first
        scan_existing_files(event_handler)
        
        # Set up file system observer
        observer = Observer()
        observer.schedule(event_handler, downloads_folder, recursive=False)
        
        # Start monitoring
        observer.start()
        print("🚀 Started monitoring... Press Ctrl+C to stop")
        print(f"📄 Log file: {log_file_path}")
        print("🎯 Looking for files matching pattern: seller-#XXX-YYYYMMDD-HHMMSS.png")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Stopping monitor...")
            observer.stop()
        
        observer.join()
        print("✅ Monitor stopped successfully")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
