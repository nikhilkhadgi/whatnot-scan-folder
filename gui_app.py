#!/usr/bin/env python3
"""
GUI Application for Product File Monitor and Log Viewer

This provides a graphical interface for:
- Starting/stopping the download monitor
- Viewing logged product files
- Generating PDF shipping orders
- Finding missing items analysis
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import subprocess
import threading
import os
import sys
import re
from pathlib import Path
from datetime import datetime
import webbrowser
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class DownloadMonitorHandler(FileSystemEventHandler):
    """Integrated file monitoring handler for the GUI"""
    
    def __init__(self, gui_instance, log_file=None):
        self.gui = gui_instance
        # Use Documents folder for writable access
        if log_file is None:
            documents_path = Path.home() / "Documents" / "ProductMonitor"
            documents_path.mkdir(exist_ok=True)
            log_file = documents_path / "product_files_log.json"
        self.log_file = Path(log_file)
        self.pattern = re.compile(r'^([^-]+)-#(\d+)-(\d{8})-(\d{6})\.png$')
        self.ensure_log_file_exists()
    
    def ensure_log_file_exists(self):
        """Create the JSON log file if it doesn't exist"""
        if not self.log_file.exists():
            with open(self.log_file, 'w') as f:
                json.dump([], f, indent=2)
    
    def parse_filename(self, filename):
        """Parse the filename and extract components"""
        match = self.pattern.match(filename)
        if not match:
            return None
        
        seller_name, item_number, date_str, time_str = match.groups()
        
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
                'file_path': None
            }
        except ValueError as e:
            self.log_to_gui(f"Error parsing date/time from {filename}: {e}")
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
            message = f"✓ Added: {file_info['filename']} (Item #{file_info['item_number']})"
            self.log_to_gui(message)
            return True  # File was added
        else:
            # Don't spam log for existing files during initial scan
            return False  # File already existed
    
    def log_to_gui(self, message):
        """Send log message to GUI (thread-safe)"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        full_message = f"[{timestamp}] {message}\n"
        
        # Use after() to safely update GUI from background thread
        self.gui.root.after(0, lambda: self.gui.log_text.insert('end', full_message))
        self.gui.root.after(0, lambda: self.gui.log_text.see('end'))
    
    def scan_existing_files(self, directory_path):
        """Scan for existing files in the directory when monitoring starts"""
        try:
            directory = Path(directory_path)
            if not directory.exists():
                self.log_to_gui(f"Directory not found: {directory_path}")
                return
            
            self.log_to_gui("🔍 Scanning existing files in Downloads folder...")
            
            # Find all PNG files matching our pattern
            existing_files = []
            all_png_files = list(directory.glob("*.png"))
            
            for file_path in all_png_files:
                file_info = self.parse_filename(file_path.name)
                if file_info:
                    file_info['file_path'] = str(file_path)
                    existing_files.append(file_info)
            
            if existing_files:
                # Sort by date and time for better logging
                existing_files.sort(key=lambda x: (x['date'], x['time']))
                
                self.log_to_gui(f"📁 Found {len(existing_files)} product files (out of {len(all_png_files)} PNG files)")
                
                # Add each file to the log
                new_files_added = 0
                for file_info in existing_files:
                    if self.log_file_info(file_info):
                        new_files_added += 1
                
                if new_files_added > 0:
                    self.log_to_gui(f"✅ Added {new_files_added} new files to log")
                else:
                    self.log_to_gui("ℹ️ All product files were already in the log")
                    
                self.log_to_gui("🎉 Initial scan completed - monitoring for new files...")
            else:
                if all_png_files:
                    self.log_to_gui(f"📄 Found {len(all_png_files)} PNG files but none match product pattern")
                else:
                    self.log_to_gui("📂 No PNG files found in Downloads folder")
                self.log_to_gui("👀 Monitoring for new product files...")
                
        except Exception as e:
            self.log_to_gui(f"❌ Error during initial scan: {e}")
    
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
            self.log_file_info(file_info)

class ProductMonitorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Product File Monitor & Log Viewer")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Variables
        self.monitor_process = None
        self.log_data = []
        self.filtered_data = []
        
        # File monitoring setup
        self.observer = None
        self.monitor_handler = None
        self.downloads_path = Path.home() / "Downloads"
        
        # Create main interface
        self.setup_ui()
        
        # Load initial data
        self.load_log_data()
        
        # Auto-refresh every 5 seconds
        self.auto_refresh()
        
        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        """Setup the main user interface"""
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Tab 1: Monitor Control
        self.setup_monitor_tab()
        
        # Tab 2: Log Viewer
        self.setup_log_viewer_tab()
        
        # Tab 3: Missing Items Analysis
        self.setup_analysis_tab()
        
        # Tab 4: PDF Export
        self.setup_export_tab()
    
    def setup_monitor_tab(self):
        """Setup the monitor control tab"""
        monitor_frame = ttk.Frame(self.notebook)
        self.notebook.add(monitor_frame, text="📡 Monitor Control")
        
        # Title
        title_label = ttk.Label(monitor_frame, text="Download Folder Monitor", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=20)
        
        # Status frame
        status_frame = ttk.LabelFrame(monitor_frame, text="Status", padding=10)
        status_frame.pack(fill='x', padx=20, pady=10)
        
        self.status_label = ttk.Label(status_frame, text="Monitor Status: Stopped", 
                                     font=('Arial', 12))
        self.status_label.pack()
        
        self.files_count_label = ttk.Label(status_frame, text="Total Files Logged: 0")
        self.files_count_label.pack(pady=5)
        
        # Control buttons
        button_frame = ttk.Frame(monitor_frame)
        button_frame.pack(pady=20)
        
        self.start_button = ttk.Button(button_frame, text="🚀 Start Monitor", 
                                      command=self.start_monitor, style='Accent.TButton')
        self.start_button.pack(side='left', padx=10)
        
        self.stop_button = ttk.Button(button_frame, text="⏹️ Stop Monitor", 
                                     command=self.stop_monitor, state='disabled')
        self.stop_button.pack(side='left', padx=10)
        
        # Log output
        log_frame = ttk.LabelFrame(monitor_frame, text="Monitor Log", padding=10)
        log_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap='word')
        self.log_text.pack(fill='both', expand=True)
        
        # Instructions
        instructions = ttk.Label(monitor_frame, 
                               text=f"The monitor watches your Downloads folder ({self.downloads_path}) for files matching: seller-#XXX-YYYYMMDD-HHMMSS.png",
                               wraplength=800, justify='center')
        instructions.pack(pady=10)
    
    def setup_log_viewer_tab(self):
        """Setup the log viewer tab"""
        log_frame = ttk.Frame(self.notebook)
        self.notebook.add(log_frame, text="📋 Log Viewer")
        
        # Controls frame
        controls_frame = ttk.Frame(log_frame)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        # Filter controls
        filter_frame = ttk.LabelFrame(controls_frame, text="Filters", padding=10)
        filter_frame.pack(fill='x', pady=5)
        
        # Date filter
        ttk.Label(filter_frame, text="Date:").grid(row=0, column=0, sticky='w', padx=5)
        self.date_var = tk.StringVar(value="All Dates")
        self.date_combo = ttk.Combobox(filter_frame, textvariable=self.date_var, 
                                      state='readonly', width=15)
        self.date_combo.grid(row=0, column=1, padx=5)
        self.date_combo.bind('<<ComboboxSelected>>', self.filter_data)
        
        # Item search
        ttk.Label(filter_frame, text="Item #:").grid(row=0, column=2, sticky='w', padx=5)
        self.item_search_var = tk.StringVar()
        self.item_entry = ttk.Entry(filter_frame, textvariable=self.item_search_var, width=10)
        self.item_entry.grid(row=0, column=3, padx=5)
        self.item_entry.bind('<KeyRelease>', self.filter_data)
        
        # Refresh button
        ttk.Button(filter_frame, text="🔄 Refresh", 
                  command=self.load_log_data).grid(row=0, column=4, padx=10)
        
        # Summary frame
        summary_frame = ttk.LabelFrame(controls_frame, text="Summary", padding=10)
        summary_frame.pack(fill='x', pady=5)
        
        self.summary_label = ttk.Label(summary_frame, text="No data loaded")
        self.summary_label.pack()
        
        # Data table
        table_frame = ttk.LabelFrame(log_frame, text="Product Files", padding=10)
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Treeview for data display
        columns = ('Seller', 'Item #', 'Date', 'Time', 'Filename', 'Path')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.tree.heading('Seller', text='Seller')
        self.tree.heading('Item #', text='Item #')
        self.tree.heading('Date', text='Date')
        self.tree.heading('Time', text='Time')
        self.tree.heading('Filename', text='Filename')
        self.tree.heading('Path', text='Path')
        
        self.tree.column('Seller', width=100)
        self.tree.column('Item #', width=80)
        self.tree.column('Date', width=100)
        self.tree.column('Time', width=80)
        self.tree.column('Filename', width=300)
        self.tree.column('Path', width=200)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.tree.grid(row=0, column=0, sticky='nsew')
        v_scrollbar.grid(row=0, column=1, sticky='ns')
        h_scrollbar.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Context menu for opening files
        self.tree.bind('<Double-1>', self.open_selected_file)
    
    def setup_analysis_tab(self):
        """Setup the missing items analysis tab"""
        analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(analysis_frame, text="🔍 Missing Items")
        
        # Controls
        controls_frame = ttk.LabelFrame(analysis_frame, text="Analysis Controls", padding=10)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(controls_frame, text="Select Date:").pack(side='left', padx=5)
        
        self.analysis_date_var = tk.StringVar()
        self.analysis_date_combo = ttk.Combobox(controls_frame, textvariable=self.analysis_date_var, 
                                              state='readonly', width=15)
        self.analysis_date_combo.pack(side='left', padx=5)
        
        ttk.Button(controls_frame, text="🔍 Analyze", 
                  command=self.run_missing_items_analysis).pack(side='left', padx=10)
        
        # Results
        results_frame = ttk.LabelFrame(analysis_frame, text="Analysis Results", padding=10)
        results_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.analysis_text = scrolledtext.ScrolledText(results_frame, height=20, wrap='word',
                                                      font=('Courier', 10))
        self.analysis_text.pack(fill='both', expand=True)
    
    def setup_export_tab(self):
        """Setup the PDF export tab"""
        export_frame = ttk.Frame(self.notebook)
        self.notebook.add(export_frame, text="📄 PDF Export")
        
        # Controls
        controls_frame = ttk.LabelFrame(export_frame, text="Export Controls", padding=10)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(controls_frame, text="Select Date:").pack(side='left', padx=5)
        
        self.export_date_var = tk.StringVar()
        self.export_date_combo = ttk.Combobox(controls_frame, textvariable=self.export_date_var, 
                                            state='readonly', width=15)
        self.export_date_combo.pack(side='left', padx=5)
        
        ttk.Button(controls_frame, text="📄 Generate PDF", 
                  command=self.export_pdf).pack(side='left', padx=10)
        
        ttk.Button(controls_frame, text="📁 Open Output Folder", 
                  command=self.open_output_folder).pack(side='left', padx=5)
        
        # Preview/Info
        info_frame = ttk.LabelFrame(export_frame, text="Export Information", padding=10)
        info_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.export_info_text = scrolledtext.ScrolledText(info_frame, height=20, wrap='word')
        self.export_info_text.pack(fill='both', expand=True)
        
        # Add some initial info
        documents_path = Path.home() / "Documents" / "ProductMonitor"
        self.export_info_text.insert('1.0', 
            "PDF Export Information:\n\n"
            "• Generates separate PDF shipping orders for each seller\n"
            "• Each PDF contains items for one seller with missing items analysis\n"
            "• Includes item numbers, timestamps, and embedded photos\n"
            f"• Files are saved to: {documents_path / 'output'}\n"
            "• Images are automatically resized for optimal PDF layout\n"
            "• File naming: shipping_order_[seller]_[date].pdf\n\n"
            "Select a date and click 'Generate PDF' to create seller-specific shipping orders.\n")
        self.export_info_text.config(state='disabled')
    
    def load_log_data(self):
        """Load data from the JSON log file"""
        # Use Documents folder for writable access
        documents_path = Path.home() / "Documents" / "ProductMonitor"
        documents_path.mkdir(exist_ok=True)
        log_file = documents_path / "product_files_log.json"
        
        try:
            if log_file.exists():
                with open(log_file, 'r') as f:
                    self.log_data = json.load(f)
            else:
                self.log_data = []
                # Try to migrate from old location if it exists
                old_log_file = Path("product_files_log.json")
                if old_log_file.exists():
                    try:
                        with open(old_log_file, 'r') as f:
                            self.log_data = json.load(f)
                        # Save to new location
                        with open(log_file, 'w') as f:
                            json.dump(self.log_data, f, indent=2)
                        print(f"📁 Migrated log data to: {log_file}")
                    except Exception as e:
                        print(f"⚠️ Could not migrate old log file: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load log data: {e}")
            self.log_data = []
        
        # Update UI
        self.update_status()
        self.update_date_combos()
        self.filter_data()
        self.update_summary()
    
    def update_status(self):
        """Update the status display"""
        total_files = len(self.log_data)
        self.files_count_label.config(text=f"Total Files Logged: {total_files}")
        
        # Check if monitor is running
        if self.observer and self.observer.is_alive():
            self.status_label.config(text="Monitor Status: Running ✅")
        else:
            self.status_label.config(text="Monitor Status: Stopped ⏹️")
    
    def update_date_combos(self):
        """Update the date combo boxes with available dates"""
        dates = set()
        for entry in self.log_data:
            date = entry.get('date')
            if date and date != 'Unknown':
                dates.add(date)
        
        sorted_dates = sorted(list(dates))
        all_dates = ["All Dates"] + sorted_dates
        
        # Update all date combos
        for combo in [self.date_combo, self.analysis_date_combo, self.export_date_combo]:
            combo['values'] = all_dates if combo == self.date_combo else sorted_dates
            if not combo.get() or combo.get() not in combo['values']:
                combo.set(combo['values'][0] if combo['values'] else "")
    
    def filter_data(self, event=None):
        """Filter the data based on current selections"""
        filtered = self.log_data.copy()
        
        # Filter by date
        selected_date = self.date_var.get()
        if selected_date and selected_date != "All Dates":
            filtered = [entry for entry in filtered if entry.get('date') == selected_date]
        
        # Filter by item number
        item_search = self.item_search_var.get().strip()
        if item_search:
            try:
                item_num = int(item_search)
                filtered = [entry for entry in filtered if entry.get('item_number') == item_num]
            except ValueError:
                pass  # Invalid number, show all
        
        self.filtered_data = filtered
        self.update_tree()
        self.update_summary()
    
    def update_tree(self):
        """Update the treeview with filtered data"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add filtered data
        for entry in self.filtered_data:
            values = (
                entry.get('seller', 'Unknown'),  # Handle missing seller field
                entry.get('item_number', 'N/A'),
                entry.get('date', 'N/A'),
                entry.get('time', 'N/A'),
                entry.get('filename', 'N/A'),
                entry.get('file_path', 'N/A')
            )
            self.tree.insert('', 'end', values=values)
    
    def update_summary(self):
        """Update the summary information"""
        total = len(self.filtered_data)
        if total == 0:
            self.summary_label.config(text="No data to display")
            return
        
        item_numbers = [entry.get('item_number') for entry in self.filtered_data 
                       if entry.get('item_number')]
        
        if item_numbers:
            min_item = min(item_numbers)
            max_item = max(item_numbers)
            unique_items = len(set(item_numbers))
            summary_text = f"Showing {total} files | Items: {min_item}-{max_item} | Unique: {unique_items}"
        else:
            summary_text = f"Showing {total} files"
        
        self.summary_label.config(text=summary_text)
    
    def start_monitor(self):
        """Start the download monitor"""
        try:
            if self.observer and self.observer.is_alive():
                self.log_text.insert('end', f"[{datetime.now().strftime('%H:%M:%S')}] Monitor is already running\n")
                self.log_text.see('end')
                return
            
            # Create the monitor handler
            self.monitor_handler = DownloadMonitorHandler(self)
            
            # Set up the observer
            self.observer = Observer()
            self.observer.schedule(self.monitor_handler, str(self.downloads_path), recursive=False)
            
            # Start monitoring
            self.observer.start()
            
            self.start_button.config(state='disabled')
            self.stop_button.config(state='normal')
            
            self.log_text.insert('end', f"[{datetime.now().strftime('%H:%M:%S')}] Monitor started - watching {self.downloads_path}\n")
            self.log_text.see('end')
            
            # Perform initial scan of existing files in a background thread
            threading.Thread(target=self.monitor_handler.scan_existing_files, 
                           args=(str(self.downloads_path),), daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start monitor: {e}")
            self.log_text.insert('end', f"[{datetime.now().strftime('%H:%M:%S')}] Error starting monitor: {e}\n")
            self.log_text.see('end')
    
    def stop_monitor(self):
        """Stop the download monitor"""
        try:
            if self.observer and self.observer.is_alive():
                self.observer.stop()
                self.observer.join()
            
            self.observer = None
            self.monitor_handler = None
            
            self.start_button.config(state='normal')
            self.stop_button.config(state='disabled')
            
            self.log_text.insert('end', f"[{datetime.now().strftime('%H:%M:%S')}] Monitor stopped\n")
            self.log_text.see('end')
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to stop monitor: {e}")
            self.log_text.insert('end', f"[{datetime.now().strftime('%H:%M:%S')}] Error stopping monitor: {e}\n")
            self.log_text.see('end')
    
    def read_monitor_output(self):
        """This method is no longer needed as monitoring is integrated"""
        pass
    
    def run_missing_items_analysis(self):
        """Run missing items analysis for selected date - now shows per seller"""
        selected_date = self.analysis_date_var.get()
        if not selected_date:
            messagebox.showwarning("Warning", "Please select a date to analyze")
            return
        
        # Clear previous results
        self.analysis_text.delete('1.0', 'end')
        
        # Filter data for the selected date
        filtered_data = [entry for entry in self.log_data if entry.get('date') == selected_date]
        
        if not filtered_data:
            self.analysis_text.insert('end', f"❌ No data found for date: {selected_date}")
            return
        
        # Get sellers for this date
        sellers = set()
        for entry in filtered_data:
            seller = entry.get('seller')
            if seller:
                sellers.add(seller)
            else:
                # Handle entries without seller information (old format)
                sellers.add('Unknown')
        sellers = sorted(list(sellers))
        
        if not sellers:
            self.analysis_text.insert('end', f"❌ No sellers found for date: {selected_date}")
            return
        
        # Display header
        result_text = f"🔍 MISSING ITEMS ANALYSIS by SELLER for {selected_date}\n"
        result_text += "=" * 70 + "\n"
        result_text += f"📅 Date: {selected_date}\n"
        result_text += f"🏪 Found {len(sellers)} seller(s): {', '.join(sellers)}\n\n"
        
        # Analyze each seller separately
        total_found = 0
        total_missing = 0
        
        for seller in sellers:
            # Filter data for this seller
            seller_data = [entry for entry in filtered_data 
                          if entry.get('seller', 'Unknown') == seller]
            
            # Get item numbers for this seller
            item_numbers = []
            for entry in seller_data:
                item_num = entry.get('item_number')
                if item_num and isinstance(item_num, int):
                    item_numbers.append(item_num)
            
            if not item_numbers:
                result_text += f"🏷️  {seller}:\n"
                result_text += f"   ❌ No valid item numbers found\n\n"
                continue
            
            # Find the range and missing items for this seller
            min_item = min(item_numbers)
            max_item = max(item_numbers)
            
            all_items = set(range(min_item, max_item + 1))
            present_items = set(item_numbers)
            missing_items = sorted(list(all_items - present_items))
            
            total_found += len(present_items)
            total_missing += len(missing_items)
            
            # Display results for this seller
            result_text += f"🏷️  {seller}:\n"
            result_text += f"   � Range: #{min_item} - #{max_item}\n"
            result_text += f"   ✅ Found: {len(present_items)}\n"
            result_text += f"   ❌ Missing: {len(missing_items)}\n"
            
            if missing_items:
                # Group consecutive numbers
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
                
                result_text += f"   📋 Missing: {', '.join(ranges[:10])}"  # Show first 10 ranges
                if len(ranges) > 10:
                    result_text += f" ... ({len(ranges)-10} more)"
                result_text += "\n"
                
                # Show completion percentage
                completion_rate = (len(present_items) / len(all_items)) * 100
                result_text += f"   📈 Completion: {completion_rate:.1f}%\n"
            else:
                result_text += f"   ✅ Complete! No missing items\n"
            
            result_text += "\n"
        
        # Overall summary
        result_text += "📊 OVERALL SUMMARY:\n"
        result_text += "=" * 25 + "\n"
        result_text += f"🏪 Total Sellers: {len(sellers)}\n"
        result_text += f"✅ Total Found Items: {total_found}\n"
        result_text += f"❌ Total Missing Items: {total_missing}\n"
        if total_found + total_missing > 0:
            overall_completion = (total_found / (total_found + total_missing)) * 100
            result_text += f"📈 Overall Completion: {overall_completion:.1f}%\n"
        
        self.analysis_text.insert('end', result_text)
    
    def export_pdf(self):
        """Export PDF for selected date"""
        selected_date = self.export_date_var.get()
        if not selected_date:
            messagebox.showwarning("Warning", "Please select a date to export")
            return
        
        # Clear previous info and show starting message
        self.export_info_text.config(state='normal')
        self.export_info_text.delete('1.0', 'end')
        
        self.export_info_text.insert('end', f"🚀 Starting PDF export for {selected_date}...\n")
        self.export_info_text.insert('end', "📊 This may take a few moments for large datasets.\n\n")
        self.export_info_text.config(state='disabled')
        
        # Force GUI update to show the message immediately
        self.root.update_idletasks()
        
        # Run PDF export in background thread
        threading.Thread(target=self._export_pdf_background, args=(selected_date,), daemon=True).start()
    
    def _export_pdf_background(self, selected_date):
        """Background PDF export process with progress updates - now generates per-seller PDFs"""
        try:
            # Filter data for the target date first to get count
            filtered_data = [entry for entry in self.log_data if entry.get('date') == selected_date]
            total_items = len(filtered_data)
            
            # Update progress
            self.root.after(0, lambda: self._update_pdf_progress(f"🔍 Found {total_items} items for {selected_date}\n"))
            
            if not filtered_data:
                self.root.after(0, lambda: self._pdf_export_error("No data found for selected date"))
                return
            
            # Get sellers for this date
            sellers = set()
            for entry in filtered_data:
                seller = entry.get('seller')
                if seller:
                    sellers.add(seller)
                else:
                    # Handle entries without seller information (old format)
                    sellers.add('Unknown')
            sellers = sorted(list(sellers))
            
            if not sellers:
                self.root.after(0, lambda: self._pdf_export_error("No sellers found for selected date"))
                return
            
            self.root.after(0, lambda: self._update_pdf_progress(f"👥 Found {len(sellers)} seller(s): {', '.join(sellers)}\n"))
            self.root.after(0, lambda: self._update_pdf_progress("📄 Generating separate PDFs for each seller...\n"))
            
            # Use Documents folder for output
            documents_path = Path.home() / "Documents" / "ProductMonitor"
            documents_path.mkdir(exist_ok=True)
            output_dir = documents_path / "output"
            output_dir.mkdir(exist_ok=True)
            
            # Generate PDF for each seller
            success_count = 0
            generated_files = []
            
            for i, seller in enumerate(sellers, 1):
                self.root.after(0, lambda s=seller, idx=i, total=len(sellers): 
                               self._update_pdf_progress(f"📋 Processing seller {idx}/{total}: {s}...\n"))
                
                success = self._export_seller_pdf_with_progress(filtered_data, selected_date, seller, str(output_dir))
                if success:
                    success_count += 1
                    safe_date = selected_date.replace('-', '')
                    safe_seller = seller.replace(' ', '_').replace('/', '_')
                    filename = f"shipping_order_{safe_seller}_{safe_date}.pdf"
                    generated_files.append(filename)
            
            # Update UI on main thread
            if success_count > 0:
                self.root.after(0, lambda: self._pdf_export_success_multiple(selected_date, success_count, len(sellers), generated_files, str(output_dir)))
            else:
                self.root.after(0, lambda: self._pdf_export_error("All PDF exports failed"))
                
        except Exception as e:
            self.root.after(0, lambda: self._pdf_export_error(str(e)))
    
    def _update_pdf_progress(self, message):
        """Update PDF export progress in the GUI"""
        self.export_info_text.config(state='normal')
        self.export_info_text.insert('end', message)
        self.export_info_text.see('end')  # Auto-scroll to show latest
        self.export_info_text.config(state='disabled')
        self.root.update_idletasks()  # Force GUI update
    
    def _export_seller_pdf_with_progress(self, filtered_data, target_date, seller_name, output_dir):
        """Export PDF for a specific seller with progress updates"""
        try:
            # Filter data for this seller
            seller_data = [entry for entry in filtered_data 
                          if entry.get('seller', 'Unknown') == seller_name]
            
            if not seller_data:
                self.root.after(0, lambda: self._update_pdf_progress(f"❌ No data found for seller {seller_name}\n"))
                return False
            
            # Sort by item number
            seller_data.sort(key=lambda x: x.get('item_number', 0))
            
            # Analyze missing items for this seller
            self.root.after(0, lambda: self._update_pdf_progress(f"🔍 Analyzing missing items for {seller_name}...\n"))
            
            item_numbers = []
            for entry in seller_data:
                item_num = entry.get('item_number')
                if item_num and isinstance(item_num, int):
                    item_numbers.append(item_num)
            
            found_items = set(item_numbers)
            missing_items = []
            total_range_items = len(seller_data)
            
            if item_numbers:
                min_item = min(item_numbers)
                max_item = max(item_numbers)
                complete_range = set(range(min_item, max_item + 1))
                missing_items = sorted(list(complete_range - found_items))
                total_range_items = len(complete_range)
                
                if missing_items:
                    self.root.after(0, lambda: self._update_pdf_progress(f"📋 Found {len(missing_items)} missing items for {seller_name}\n"))
            
            # Import view_log functions
            from view_log import export_seller_date_to_pdf
            
            # Generate PDF using the view_log function
            success = export_seller_date_to_pdf(filtered_data, target_date, seller_name, output_dir)
            
            if success:
                self.root.after(0, lambda: self._update_pdf_progress(f"✅ PDF generated for {seller_name}\n"))
            else:
                self.root.after(0, lambda: self._update_pdf_progress(f"❌ Failed to generate PDF for {seller_name}\n"))
            
            return success
            
        except Exception as e:
            self.root.after(0, lambda: self._update_pdf_progress(f"❌ Error generating PDF for {seller_name}: {str(e)}\n"))
            return False

    def _pdf_export_success_multiple(self, selected_date, success_count, total_count, generated_files, output_dir):
        """Handle successful PDF export for multiple sellers"""
        self.export_info_text.config(state='normal')
        self.export_info_text.insert('end', f"\n🎉 PDF Export Complete!\n")
        self.export_info_text.insert('end', f"✅ Generated {success_count}/{total_count} PDFs for {selected_date}\n\n")
        
        self.export_info_text.insert('end', f"📁 Output folder: {output_dir}\n")
        self.export_info_text.insert('end', f"📄 Generated files:\n")
        
        for filename in generated_files:
            self.export_info_text.insert('end', f"  • {filename}\n")
        
        self.export_info_text.insert('end', f"\n💡 Each PDF contains items for one seller with missing items analysis.\n")
        self.export_info_text.config(state='disabled')
        self.export_info_text.see('end')
        
        # Success message box
        messagebox.showinfo("PDF Export Complete", 
                           f"Successfully generated {success_count} PDF(s) for {selected_date}!\n\n"
                           f"Location: {output_dir}\n\n"
                           f"Files: {', '.join(generated_files)}")

    def _export_pdf_with_progress(self, filtered_data, target_date, output_filename):
        """DEPRECATED: Export PDF with progress updates - use per-seller export instead"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib import colors
            from datetime import datetime
            import os
            
            self.root.after(0, lambda: self._update_pdf_progress("📄 Setting up PDF document...\n"))
            
            # Sort by time
            filtered_data.sort(key=lambda x: x.get('time', ''))
            
            # Analyze missing items
            self.root.after(0, lambda: self._update_pdf_progress("🔍 Analyzing missing items...\n"))
            
            item_numbers = []
            for entry in filtered_data:
                item_num = entry.get('item_number')
                if item_num and isinstance(item_num, int):
                    item_numbers.append(item_num)
            
            found_items = set(item_numbers)
            missing_items = []
            total_range_items = len(filtered_data)  # Default to found items
            
            if item_numbers:
                min_item = min(item_numbers)
                max_item = max(item_numbers)
                complete_range = set(range(min_item, max_item + 1))
                missing_items = sorted(list(complete_range - found_items))
                total_range_items = len(complete_range)
                
                if missing_items:
                    self.root.after(0, lambda: self._update_pdf_progress(f"📋 Found {len(missing_items)} missing items in range {min_item}-{max_item}\n"))
            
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
            
            # Enhanced summary info with missing items
            if missing_items:
                summary_text = f"Found: {len(filtered_data)} | Missing: {len(missing_items)} | Total Range: {total_range_items}"
            else:
                summary_text = f"Total: {len(filtered_data)} (Complete - No Missing Items)"
            
            summary = Paragraph(summary_text, styles['Normal'])
            story.append(summary)
            story.append(Spacer(1, 20))
            
            self.root.after(0, lambda: self._update_pdf_progress("🖼️ Processing images and building table...\n"))
            
            # Prepare table data with missing items
            table_data = []
            
            # Table headers
            headers = ['Item#', 'Image', 'Date & Time']  
            table_data.append(headers)
            
            # Create combined list of found and missing items
            combined_items = []
            
            # Add found items
            for entry in filtered_data:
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
            
            # Process all items with progress updates
            total_items = len(combined_items)
            for i, item in enumerate(combined_items, 1):
                # Update progress every 5 items or on last item
                if i % 5 == 0 or i == total_items:
                    progress_msg = f"📷 Processing item {i}/{total_items} (Item #{item['item_number']})...\n"
                    self.root.after(0, lambda msg=progress_msg: self._update_pdf_progress(msg))
                
                row = []
                
                # Item number
                row.append(str(item['item_number'] or 'N/A'))
                
                if item['type'] == 'missing':
                    # Missing item row
                    row.append("❌ MISSING")
                    row.append("Not Found")
                else:
                    # Found item row
                    entry = item['entry']
                    
                    # Image
                    image_path = entry.get('file_path')
                    if image_path and os.path.exists(image_path):
                        img = self._resize_image_for_pdf(image_path)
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
            
            self.root.after(0, lambda: self._update_pdf_progress("📋 Building PDF table with missing items...\n"))
            
            # Create table with larger image column for original quality images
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
            
            self.root.after(0, lambda: self._update_pdf_progress("💾 Generating final PDF...\n"))
            
            # Build PDF
            doc.build(story)
            
            return True
            
        except Exception as e:
            self.root.after(0, lambda: self._update_pdf_progress(f"❌ Error: {e}\n"))
            return False
    
    def _resize_image_for_pdf(self, image_path, max_width=300, max_height=200):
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
    
    def _pdf_export_success(self, selected_date, output_filename):
        """Handle successful PDF export"""
        self.export_info_text.config(state='normal')
        self.export_info_text.insert('end', f"✅ PDF shipping order generated successfully!\n")
        self.export_info_text.insert('end', f"📁 Saved to: {output_filename}\n\n")
        
        # Count exported items
        count = len([entry for entry in self.log_data if entry.get('date') == selected_date])
        self.export_info_text.insert('end', f"📊 Exported {count} items for {selected_date}\n")
        self.export_info_text.config(state='disabled')
        
        messagebox.showinfo("Success", f"PDF shipping order generated successfully!\n\nSaved to:\n{output_filename}")
    
    def _pdf_export_error(self, error_msg):
        """Handle PDF export error"""
        self.export_info_text.config(state='normal')
        self.export_info_text.insert('end', f"❌ Export failed: {error_msg}\n")
        self.export_info_text.config(state='disabled')
        
        messagebox.showerror("Error", f"PDF export failed: {error_msg}")
    
    def open_output_folder(self):
        """Open the output folder"""
        documents_path = Path.home() / "Documents" / "ProductMonitor"
        output_dir = documents_path / "output"
        
        if output_dir.exists():
            if sys.platform == "darwin":  # macOS
                subprocess.run(["open", str(output_dir)])
            elif sys.platform == "win32":  # Windows
                subprocess.run(["explorer", str(output_dir)])
            else:  # Linux
                subprocess.run(["xdg-open", str(output_dir)])
        else:
            messagebox.showinfo("Info", f"Output folder doesn't exist yet. Generate a PDF first.\n\nIt will be created at:\n{output_dir}")
    
    def open_selected_file(self, event):
        """Open the selected file in the default application"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            file_path = item['values'][5]  # Path is the 6th column (index 5)
            
            if file_path and file_path != 'N/A' and Path(file_path).exists():
                if sys.platform == "darwin":  # macOS
                    subprocess.run(["open", file_path])
                elif sys.platform == "win32":  # Windows
                    subprocess.run(["start", file_path], shell=True)
                else:  # Linux
                    subprocess.run(["xdg-open", file_path])
            else:
                messagebox.showwarning("Warning", "File not found or path is invalid")
    
    def auto_refresh(self):
        """Auto-refresh data every 5 seconds"""
        self.load_log_data()
        self.root.after(5000, self.auto_refresh)  # Schedule next refresh
    
    def on_closing(self):
        """Handle application closing"""
        try:
            # Stop the monitor if it's running
            if self.observer and self.observer.is_alive():
                self.observer.stop()
                self.observer.join()
        except Exception:
            pass  # Ignore errors during shutdown
        
        # Close the application
        self.root.destroy()

def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    
    # Set up styling
    style = ttk.Style()
    
    # Try to use a modern theme
    try:
        style.theme_use('clam')  # Modern looking theme
    except:
        pass  # Use default theme if not available
    
    app = ProductMonitorGUI(root)
    
    # Center the window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        # Graceful shutdown
        if hasattr(app, 'observer') and app.observer and app.observer.is_alive():
            app.observer.stop()
            app.observer.join()

if __name__ == "__main__":
    main()
