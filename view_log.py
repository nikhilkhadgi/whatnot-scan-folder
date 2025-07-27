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
    print(f"Seller:       {entry.get('seller', 'Unknown')}")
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

def find_missing_items_by_seller(data, target_date, seller_name):
    """Find missing product items for a specific date and seller"""
    
    # Filter data for the target date and seller
    seller_data = [entry for entry in data 
                   if entry.get('date') == target_date and entry.get('seller', 'Unknown') == seller_name]
    
    if not seller_data:
        print(f"❌ No data found for seller '{seller_name}' on date: {target_date}")
        return []
    
    # Extract item numbers
    item_numbers = []
    for entry in seller_data:
        item_num = entry.get('item_number')
        if item_num and isinstance(item_num, int):
            item_numbers.append(item_num)
    
    if not item_numbers:
        print(f"⚠️  No valid item numbers found for seller '{seller_name}' on {target_date}")
        return []
    
    # Find the range and missing items
    min_item = min(item_numbers)
    max_item = max(item_numbers)
    
    all_items = set(range(min_item, max_item + 1))
    present_items = set(item_numbers)
    
    # Find missing items in the range
    missing_items = sorted(list(all_items - present_items))
    
    print(f"\n🔍 MISSING ITEMS ANALYSIS for {seller_name} on {target_date}")
    print("=" * 60)
    print(f"🏷️  Seller:           {seller_name}")
    print(f"📅 Date:             {target_date}")
    print(f"� Items Found:      {len(item_numbers)}")
    print(f"🔢 Range:            {min_item} - {max_item}")
    print(f"📊 Total in Range:   {len(all_items)}")
    print(f"❌ Items Missing:    {len(missing_items)}")
    
    if missing_items:
        print(f"\n� Missing Items List:")
        # Group consecutive missing items for cleaner display
        ranges = []
        start = missing_items[0]
        end = start
        
        for i in range(1, len(missing_items)):
            if missing_items[i] == end + 1:
                end = missing_items[i]
            else:
                if start == end:
                    ranges.append(f"#{start}")
                else:
                    ranges.append(f"#{start}-#{end}")
                start = missing_items[i]
                end = start
        
        # Add the last range
        if start == end:
            ranges.append(f"#{start}")
        else:
            ranges.append(f"#{start}-#{end}")
        
        # Print ranges in groups of 10
        for i in range(0, len(ranges), 10):
            group = ranges[i:i+10]
            print(f"   {', '.join(group)}")
    else:
        print(f"\n✅ No missing items! All items from #{min_item} to #{max_item} are present for {seller_name}.")
    
    return missing_items

def get_sellers_for_date(data, target_date):
    """Get list of unique sellers for a specific date"""
    sellers = set()
    for entry in data:
        if entry.get('date') == target_date:
            seller = entry.get('seller')
            if seller:
                sellers.add(seller)
            else:
                # Handle entries without seller information (old format)
                sellers.add('Unknown')
    return sorted(list(sellers))

def find_missing_items(data, target_date):
    """Find missing product items for a specific date - now shows per seller"""
    # Filter data for the target date
    filtered_data = [entry for entry in data if entry.get('date') == target_date]
    
    if not filtered_data:
        print(f"❌ No data found for date: {target_date}")
        return
    
    # Get sellers for this date
    sellers = get_sellers_for_date(data, target_date)
    
    if not sellers:
        print(f"❌ No sellers found for date: {target_date}")
        return
    
    print(f"\n🔍 MISSING ITEMS ANALYSIS by SELLER for {target_date}")
    print("=" * 70)
    print(f"📅 Date: {target_date}")
    print(f"� Found {len(sellers)} seller(s): {', '.join(sellers)}")
    
    # Analyze each seller separately
    for seller in sellers:
        find_missing_items_by_seller(data, target_date, seller)

def resize_image_for_pdf(image_path, max_width=300, max_height=200):
    """Use original image with minimal processing for maximum quality"""
    try:
        from PIL import Image
        from reportlab.platypus import Image as ReportLabImage
        import shutil
        
        # Check file size first - if it's reasonable, use original
        file_size = os.path.getsize(image_path) / (1024 * 1024)  # Size in MB
        
        # For files under 5MB, use original image directly
        if file_size < 5.0:
            # Copy original to temp location (no processing)
            temp_path = f"/tmp/pdf_original_{os.path.basename(image_path)}"
            shutil.copy2(image_path, temp_path)
            
            # Get original dimensions for proper scaling
            with Image.open(image_path) as img:
                orig_width, orig_height = img.size
                
                # Scale down only if image is extremely large
                if orig_width > max_width or orig_height > max_height:
                    aspect = orig_width / orig_height
                    if orig_width > orig_height:
                        new_width = min(max_width, orig_width)
                        new_height = new_width / aspect
                    else:
                        new_height = min(max_height, orig_height)
                        new_width = new_height * aspect
                else:
                    new_width, new_height = orig_width, orig_height
            
            return ReportLabImage(temp_path, width=new_width, height=new_height)
        
        # For larger files, minimal processing with highest quality
        with Image.open(image_path) as img:
            # Only convert if absolutely necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            width, height = img.size
            aspect = width / height
            
            # Only resize if image is much larger than display area
            if width > max_width * 2 or height > max_height * 2:
                if width > height:
                    new_width = max_width
                    new_height = new_width / aspect
                else:
                    new_height = max_height
                    new_width = new_height * aspect
                
                # Use highest quality resampling
                img = img.resize((int(new_width), int(new_height)), Image.Resampling.LANCZOS)
            else:
                new_width, new_height = width, height
            
            # Save with maximum quality - use original format if possible
            temp_path = f"/tmp/pdf_hq_{os.path.basename(image_path)}"
            
            # Determine best format
            original_format = img.format or 'PNG'
            if original_format.upper() in ['JPEG', 'JPG']:
                img.save(temp_path, "JPEG", quality=100, optimize=False, subsampling=0)
            else:
                img.save(temp_path, "PNG", optimize=False, compress_level=0)
            
            return ReportLabImage(temp_path, width=new_width, height=new_height)
            
    except Exception as e:
        print(f"⚠️  Could not process image {image_path}: {e}")
        return None

def export_date_to_pdf_by_seller(data, target_date, output_dir=None):
    """Export separate PDFs for each seller for a specific date"""
    
    # Filter data for the target date
    filtered_data = [entry for entry in data if entry.get('date') == target_date]
    
    if not filtered_data:
        print(f"❌ No data found for date: {target_date}")
        return False
    
    # Get sellers for this date
    sellers = get_sellers_for_date(data, target_date)
    
    if not sellers:
        print(f"❌ No sellers found for date: {target_date}")
        return False
    
    # Create output directory if not provided
    if not output_dir:
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
    
    print(f"📊 Found {len(sellers)} seller(s) for {target_date}: {', '.join(sellers)}")
    print(f"📄 Generating separate PDFs for each seller...")
    
    success_count = 0
    
    # Generate PDF for each seller
    for seller in sellers:
        success = export_seller_date_to_pdf(data, target_date, seller, output_dir)
        if success:
            success_count += 1
    
    print(f"\n✅ Successfully generated {success_count}/{len(sellers)} PDF(s)")
    return success_count == len(sellers)

def export_seller_date_to_pdf(data, target_date, seller_name, output_dir=None):
    """Export PDF for a specific seller and date with missing items analysis"""
    
    # Filter data for the target date and seller
    seller_data = [entry for entry in data 
                   if entry.get('date') == target_date and entry.get('seller', 'Unknown') == seller_name]
    
    if not seller_data:
        print(f"❌ No data found for seller '{seller_name}' on date: {target_date}")
        return False
    
    # Sort by item number
    seller_data.sort(key=lambda x: x.get('item_number', 0))
    
    # Analyze missing items for this seller
    print(f"🔍 Analyzing missing items for {seller_name}...")
    item_numbers = []
    for entry in seller_data:
        item_num = entry.get('item_number')
        if item_num and isinstance(item_num, int):
            item_numbers.append(item_num)
    
    found_items = set(item_numbers)
    missing_items = []
    total_range_items = len(seller_data)  # Default to found items
    
    if item_numbers:
        min_item = min(item_numbers)
        max_item = max(item_numbers)
        complete_range = set(range(min_item, max_item + 1))
        missing_items = sorted(list(complete_range - found_items))
        total_range_items = len(complete_range)
        
        if missing_items:
            print(f"📋 Found {len(missing_items)} missing items for {seller_name} in range {min_item}-{max_item}")
    
    # Create output directory if not provided
    if not output_dir:
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
    
    # Generate output filename
    safe_date = target_date.replace('-', '')
    safe_seller = seller_name.replace(' ', '_').replace('/', '_')
    output_filename = Path(output_dir) / f"shipping_order_{safe_seller}_{safe_date}.pdf"
    
    try:
        print(f"📄 Creating PDF for {seller_name}...")
        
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
        
        # Title with seller name and date on same line
        title = Paragraph(f"Shipping Order - {seller_name} - {target_date}", title_style)
        story.append(title)
        
        # Enhanced summary info with missing items
        if missing_items:
            summary_text = f"Seller: {seller_name} | Found: {len(seller_data)} | Missing: {len(missing_items)} | Total Range: {total_range_items}"
        else:
            summary_text = f"Seller: {seller_name} | Total: {len(seller_data)} (Complete - No Missing Items)"
            
        summary = Paragraph(summary_text, styles['Normal'])
        story.append(summary)
        story.append(Spacer(1, 20))
        
        print(f"🖼️ Processing {len(seller_data)} images for {seller_name}...")
        
        # Prepare table data with missing items
        table_data = []
        
        # Table headers (removed seller column since it's the same for all items)
        headers = ['Item#', 'Image', 'Date & Time']
        table_data.append(headers)
        
        # Create combined list of found and missing items
        combined_items = []
        
        # Add found items
        for entry in seller_data:
            combined_items.append({
                'type': 'found',
                'item_number': entry.get('item_number'),
                'entry': entry
            })
        
        # Add missing items
        for missing_num in missing_items:
            combined_items.append({
                'type': 'missing',
                'item_number': missing_num,
                'entry': None
            })
        
        # Sort all items by item number
        combined_items.sort(key=lambda x: x.get('item_number', 0))
        
        # Process all items
        for i, item in enumerate(combined_items, 1):
            if i % 10 == 0:  # Progress update every 10 items
                print(f"📷 Processing item {i}/{len(combined_items)} for {seller_name}...")
            
            row = []
            
            if item['type'] == 'missing':
                # Missing item row
                row.append(str(item['item_number'] or 'N/A'))  # Item number
                row.append("❌ MISSING")
                row.append("Not Found")
            else:
                # Found item row
                entry = item['entry']
                
                # Item number
                row.append(str(item['item_number'] or 'N/A'))
                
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
        
        print(f"📋 Building PDF table for {seller_name}...")
        
        # Create table (adjusted column widths without seller column)
        table = Table(table_data, colWidths=[0.7*inch, 3.2*inch, 1.5*inch])
        
        # Table style optimized for high-quality images and missing items
        table_style = [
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
            
            # Generous padding for high-quality images
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]
        
        # Add highlighting for missing items
        if missing_items:
            for i, item in enumerate(combined_items, 1):  # +1 for header row
                if item['type'] == 'missing':
                    # Light red background for missing items
                    table_style.append(('BACKGROUND', (0, i), (-1, i), colors.mistyrose))
                    table_style.append(('TEXTCOLOR', (0, i), (-1, i), colors.red))
        
        table.setStyle(TableStyle(table_style))
        
        story.append(table)
        
        print(f"💾 Generating PDF for {seller_name}...")
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ PDF generated for {seller_name}: {output_filename}")
        if missing_items:
            print(f"📊 Exported {len(seller_data)} found items + {len(missing_items)} missing items = {total_range_items} total items")
        else:
            print(f"📊 Exported {len(seller_data)} items (Complete - No missing items)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating PDF for {seller_name}: {e}")
        return False

def export_date_to_pdf(data, target_date, output_filename=None):
    """Export data for a specific date to PDF with images and missing items analysis - DEPRECATED
    
    This function is deprecated. Use export_date_to_pdf_by_seller() instead for per-seller PDFs.
    """
    print("⚠️  WARNING: export_date_to_pdf() is deprecated.")
    print("📄 Use export_date_to_pdf_by_seller() for generating separate PDFs per seller.")
    
    # For backward compatibility, call the new function
    if output_filename:
        output_dir = Path(output_filename).parent
    else:
        output_dir = None
    
    return export_date_to_pdf_by_seller(data, target_date, output_dir)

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
