# Download Folder Monitor

This script continuously monitors your Downloads folder for new image files matching a specific pattern and logs them to a JSON file.

## Pattern Matching

The script looks for PNG files with the following naming pattern:
```
seller-#XXX-YYYYMMDD-HHMMSS.png
```

Example: `madsluxe-#455-20250726-143022.png`

Where:
- `seller`: Seller name (e.g., madsluxe)
- `#XXX`: Item number with # prefix (e.g., #455)
- `YYYYMMDD`: Date (e.g., 20250726)
- `HHMMSS`: Time (e.g., 143022)

## Features

- ✅ Continuous monitoring of Downloads folder
- ✅ Pattern matching for specific filename format
- ✅ Automatic parsing of date, time, and item number
- ✅ JSON logging with detailed information
- ✅ Duplicate detection (won't log the same file twice)
- ✅ Scans existing files on startup
- ✅ Handles both file creation and move events

## Installation

1. Install the required dependency:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the script:
```bash
python download_monitor.py
```

2. The script will:
   - Scan existing files in your Downloads folder
   - Start continuous monitoring
   - Create a `product_files_log.json` file to store the logs

3. To stop monitoring, press `Ctrl+C`

## JSON Log Format

The script creates a `product_files_log.json` file with entries like:

```json
[
  {
    "filename": "20250722-192745-product-357.png",
    "date": "2025-07-22",
    "time": "19:27:45",
    "date_raw": "20250722",
    "time_raw": "192745",
    "product_string": "product",
    "item_number": 357,
    "detected_at": "2025-07-22T10:30:15.123456",
    "file_path": "/Users/username/Downloads/20250722-192745-product-357.png"
  }
]
```

## Output

The script provides real-time console output:
- 📁 Shows the Downloads folder being monitored
- 🔄 Reports scanning of existing files
- 🔍 Alerts when new matching files are detected
- ✅ Confirms successful logging
- ⚠️ Warns about duplicate files

## Requirements

- Python 3.6 or higher
- `watchdog` library (for file system monitoring)

## Notes

- The script monitors only the Downloads folder (not subdirectories)
- Only PNG files matching the exact pattern are processed
- The JSON log file is created in the same directory as the script
- The script handles various file system events (creation, moves)
