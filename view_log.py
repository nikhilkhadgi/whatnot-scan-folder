#!/usr/bin/env python3
"""
Log viewer utility for the download monitor.

This script displays the contents of the product_files_log.json file in a readable format.
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from PIL import Image as PILImage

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

def get_available_dates(data):
    """Get list of available dates from the data"""
    dates = set()
    for entry in data:
        date = entry.get('date')
        if date and date != 'Unknown':
            dates.add(date)
    return sorted(list(dates))

def find_missing_items(data, target_date):
    """Find missing product items for a specific date"""
    # Filter data for the target date
    filtered_data = [entry for entry in data if entry.get('date') == target_date]
    
    if not filtered_data:
        print(f"❌ No data found for date: {target_date}")
        return
    
    # Get all item numbers for the date
    item_numbers = [entry.get('item_number') for entry in filtered_data if entry.get('item_number')]
    
    if not item_numbers:
        print(f"❌ No valid item numbers found for date: {target_date}")
        return
    
    # Sort and find the range
    item_numbers.sort()
    min_item = min(item_numbers)
    max_item = max(item_numbers)
    
    # Find missing items in the range
    all_items = set(range(min_item, max_item + 1))
    present_items = set(item_numbers)
    missing_items = sorted(list(all_items - present_items))
    
    # Display results
    print(f"\n🔍 MISSING ITEMS ANALYSIS for {target_date}")
    print("=" * 50)
    print(f"📊 Item Range:        {min_item} - {max_item}")
    print(f"📦 Total Expected:    {max_item - min_item + 1}")
    print(f"✅ Items Present:     {len(present_items)}")
    print(f"❌ Items Missing:     {len(missing_items)}")
    
    if missing_items:
        print(f"\n🚨 Missing Item Numbers:")
        # Group consecutive numbers for better readability
        ranges = []
        start = missing_items[0]
        end = start
        
        for i in range(1, len(missing_items)):
            if missing_items[i] == end + 1:
                end = missing_items[i]
            else:
                if start == end:
                    ranges.append(str(start))
                else:
                    ranges.append(f"{start}-{end}")
                start = missing_items[i]
                end = start
        
        # Add the last range
        if start == end:
            ranges.append(str(start))
        else:
            ranges.append(f"{start}-{end}")
        
        print(f"   {', '.join(ranges)}")
        
        # Show completion percentage
        completion_rate = (len(present_items) / len(all_items)) * 100
        print(f"\n📈 Completion Rate:   {completion_rate:.1f}%")
    else:
        print(f"\n✅ No missing items! All items from {min_item} to {max_item} are present.")
        print(f"🎉 100% completion rate!")

def resize_image_for_pdf(image_path, max_width=1.5*inch, max_height=1.5*inch):
    """Resize image to fit in PDF table cell while maintaining aspect ratio"""
    try:
        if not os.path.exists(image_path):
            return None
        
        with PILImage.open(image_path) as img:
            # Calculate the scaling factor
            width_ratio = max_width / img.width
            height_ratio = max_height / img.height
            scale_factor = min(width_ratio, height_ratio)
            
            new_width = img.width * scale_factor
            new_height = img.height * scale_factor
            
            # Create reportlab Image object
            return Image(image_path, width=new_width, height=new_height)
    except Exception as e:
        print(f"⚠️  Could not process image {image_path}: {e}")
        return None

def export_date_to_pdf(data, target_date, output_filename=None):
    """Export data for a specific date to PDF with images"""
    
    # Filter data for the target date
    filtered_data = [entry for entry in data if entry.get('date') == target_date]
    
    if not filtered_data:
        print(f"❌ No data found for date: {target_date}")
        return False
    
    # Sort by time
    filtered_data.sort(key=lambda x: x.get('time', ''))
    
    # Generate output filename if not provided
    if not output_filename:
        # Create output directory if it doesn't exist
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        safe_date = target_date.replace('-', '')
        output_filename = output_dir / f"shipping_order_{safe_date}.pdf"
    
    try:
        # Create PDF document
        doc = SimpleDocTemplate(str(output_filename), pagesize=A4,
                              rightMargin=0.5*inch, leftMargin=0.5*inch,
                              topMargin=1*inch, bottomMargin=0.5*inch)
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        # Build document content
        story = []
        
        # Title
        title = Paragraph(f"Shipping Order - {target_date}", title_style)
        story.append(title)
        
        # Summary info
        summary_text = f"Total: {len(filtered_data)}"
        summary = Paragraph(summary_text, styles['Normal'])
        story.append(summary)
        story.append(Spacer(1, 20))
        
        # Prepare table data
        table_data = []
        
        # Table headers
        headers = ['Item#', 'Image', 'Date & Time']
        table_data.append(headers)
        
        # Add data rows
        for i, entry in enumerate(filtered_data, 1):
            row = []
            
            # Item number
            row.append(str(entry.get('item_number', 'N/A')))
            
            # Image
            image_path = entry.get('file_path')
            if image_path and os.path.exists(image_path):
                img = resize_image_for_pdf(image_path)
                if img:
                    row.append(img)
                else:
                    row.append("Image\nNot Available")
            else:
                row.append("Image\nNot Found")
            
            # Human readable date and time
            date_str = entry.get('date', 'N/A')
            time_str = entry.get('time', 'N/A')
            if date_str != 'N/A' and time_str != 'N/A':
                # Format as "Jul 23, 2025\n7:27:45 PM"
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
                    time_obj = datetime.strptime(time_str, '%H:%M:%S').time()
                    
                    formatted_date = date_obj.strftime('%b %d, %Y')
                    formatted_time = time_obj.strftime('%I:%M:%S %p').lstrip('0')
                    
                    datetime_str = f"{formatted_date}\n{formatted_time}"
                except ValueError:
                    datetime_str = f"{date_str}\n{time_str}"
            else:
                datetime_str = f"{date_str}\n{time_str}"
            
            row.append(datetime_str)
            
            table_data.append(row)
        
        # Create table
        table = Table(table_data, colWidths=[1*inch, 2*inch, 1.5*inch])
        
        # Table style
        table.setStyle(TableStyle([
            # Header styling
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            
            # Body styling
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            
            # Grid and borders
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # Padding
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(table)
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ PDF shipping order generated: {output_filename}")
        print(f"📊 Exported {len(filtered_data)} items for date {target_date}")
        return True
        
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        return False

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
    print("5. Export shipping order (PDF)")
    print("6. Find missing items for date")
    
    choice = input("\nSelect option (1-6): ").strip()
    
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
            
    elif choice == "5":
        # Export shipping order
        available_dates = get_available_dates(data)
        
        if not available_dates:
            print("❌ No valid dates found in the data")
            return 1
        
        print(f"\n📅 Available dates:")
        for i, date in enumerate(available_dates, 1):
            count = len([entry for entry in data if entry.get('date') == date])
            print(f"  {i}. {date} ({count} files)")
        
        try:
            date_choice = input(f"\nSelect date (1-{len(available_dates)}): ").strip()
            date_index = int(date_choice) - 1
            
            if date_index < 0 or date_index >= len(available_dates):
                print("❌ Invalid date selection")
                return 1
            
            selected_date = available_dates[date_index]
            
            print(f"\n📄 Generating PDF shipping order for {selected_date}...")
            
            success = export_date_to_pdf(data, selected_date)
            
            if success:
                print("🎉 Export completed successfully!")
            else:
                print("❌ Export failed")
                return 1
                
        except ValueError:
            print("❌ Invalid selection")
            return 1
        except KeyboardInterrupt:
            print("\n🛑 Export cancelled")
            return 0
            
    elif choice == "6":
        # Find missing items for date
        available_dates = get_available_dates(data)
        
        if not available_dates:
            print("❌ No valid dates found in the data")
            return 1
        
        print(f"\n📅 Available dates:")
        for i, date in enumerate(available_dates, 1):
            count = len([entry for entry in data if entry.get('date') == date])
            print(f"  {i}. {date} ({count} files)")
        
        try:
            date_choice = input(f"\nSelect date to analyze (1-{len(available_dates)}): ").strip()
            date_index = int(date_choice) - 1
            
            if date_index < 0 or date_index >= len(available_dates):
                print("❌ Invalid date selection")
                return 1
            
            selected_date = available_dates[date_index]
            find_missing_items(data, selected_date)
                
        except ValueError:
            print("❌ Invalid selection")
            return 1
        except KeyboardInterrupt:
            print("\n🛑 Analysis cancelled")
            return 0
    else:
        print("❌ Invalid option")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
