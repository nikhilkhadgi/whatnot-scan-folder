# Export Guide - PDF Shipping Orders

This guide explains how to use the export functionality in the `view_log.py` script to generate PDF shipping orders for specific dates.

## 🎯 Feature: Export PDF Shipping Orders

The `view_log.py` script includes **Option 5: Export shipping order (PDF)** which allows you to:

- ✅ **Export PDF shipping orders for a specific date**
- ✅ **Generate orders with embedded product images**
- ✅ **Auto-save to organized output folder**
- ✅ **Perfect for printing and fulfillment**

## 📋 How to Use

### Step 1: Run the View Log Script
```bash
/Users/nikhilkhadgi/Projects/whatnot-scan-folder/.venv/bin/python view_log.py
```

### Step 2: Select Export Option
When prompted, choose **Option 5: Export shipping order (PDF)**

### Step 3: Choose Date
The script will show all available dates with file counts:
```
📅 Available dates:
  1. 2025-07-22 (50 files)
  2. 2025-07-23 (13 files)
```

### Step 4: Automatic Generation
The PDF shipping order will be automatically generated and saved to the `output/` folder.

## 📄 PDF Shipping Order Format
- **📸 Product images embedded** in each table row
- **🎨 Professional table formatting** with alternating row colors
- **📊 Summary statistics** at the top
- **🖨️ Print-ready** A4 format
- **🔄 Automatic image resizing** to fit table cells
- **📁 Auto-saved to output folder**

#### PDF Table Columns:
| Item# | Image | Date & Time |
|-------|-------|-------------|
| 357 | [IMG] | Jul 22, 2025<br>7:27:45 PM |

### TXT Shipping Order Features
- **📝 Clean tabular format** for easy reading
- **📊 Summary statistics** included
- **🔍 Sortable by time** (chronological order)
- **💾 Lightweight file size**
- **📅 Human-readable date/time** format

#### TXT Table Columns:
```
Item#    Date & Time               Filename
357      Jul 22, 2025 7:27:45 PM   20250722-192745-product-357.png
```

## 📁 Output Files

PDF shipping orders are automatically saved to the `output/` folder:

- **PDF**: `output/shipping_order_YYYYMMDD.pdf` (e.g., `output/shipping_order_20250722.pdf`)

## 🎨 PDF Shipping Order Sample

The PDF shipping order includes:

1. **Header Section**
   - Shipping order title with date
   - Total item count

2. **Data Table**
   - Item numbers (for easy reference)
   - Actual product images (resized to fit)
   - Human-readable date and time (e.g., "Jul 22, 2025 7:27:45 PM")

3. **Professional Styling**
   - Alternating row colors (beige/white)
   - Bordered table cells
   - Centered alignment
   - Proper spacing for readability

## 🖨️ Printing Tips

### For PDF Shipping Orders:
- Use **A4 paper size**
- **Portrait orientation**
- **Fit to page** scaling if needed
- Images will print clearly in **color or black & white**
- Files are organized in the **output/** folder for easy access

## ⚡ Performance Notes

- **PDF generation** may take a few seconds for large datasets due to image processing
- **Images are automatically resized** to optimize PDF file size
- **Missing images** are handled gracefully with placeholder text
- **Output folder** is created automatically if it doesn't exist

## 🔧 Technical Requirements

The export functionality requires these packages (automatically installed):
- `reportlab` - PDF generation with images
- `Pillow` - Image processing and resizing

## 🎉 Use Cases

- **📋 Daily shipping orders**
- **📊 Order fulfillment lists**
- **🖨️ Physical printouts for packing**
- **📁 Shipping documentation**
- **📈 Order tracking**
- **🔍 Fulfillment verification**
