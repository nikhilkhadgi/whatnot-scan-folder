#!/usr/bin/env python3
"""
Create a simple app icon for Product Monitor
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_app_icon():
    """Create a simple app icon"""
    
    # Icon sizes for macOS
    sizes = [16, 32, 64, 128, 256, 512, 1024]
    
    for size in sizes:
        # Create image
        img = Image.new('RGB', (size, size), color='#2196F3')
        draw = ImageDraw.Draw(img)
        
        # Calculate dimensions
        margin = size // 8
        inner_size = size - (margin * 2)
        
        # Draw background circle
        draw.ellipse([margin, margin, size-margin, size-margin], 
                    fill='#1976D2', outline='#0D47A1', width=max(1, size//64))
        
        # Draw monitor icon (simplified)
        monitor_margin = size // 4
        monitor_width = size - (monitor_margin * 2)
        monitor_height = int(monitor_width * 0.7)
        monitor_x = monitor_margin
        monitor_y = (size - monitor_height) // 2
        
        # Monitor screen
        draw.rectangle([monitor_x, monitor_y, 
                       monitor_x + monitor_width, monitor_y + monitor_height],
                      fill='#FFFFFF', outline='#666666', width=max(1, size//128))
        
        # Monitor base
        base_width = monitor_width // 3
        base_height = size // 16
        base_x = monitor_x + (monitor_width - base_width) // 2
        base_y = monitor_y + monitor_height + size // 32
        
        draw.rectangle([base_x, base_y, base_x + base_width, base_y + base_height],
                      fill='#666666')
        
        # Add text for larger sizes
        if size >= 64:
            try:
                # Try to use a system font
                font_size = max(8, size // 16)
                font = ImageFont.load_default()
                text = "PM"
                
                # Get text dimensions
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                # Center text in monitor screen
                text_x = monitor_x + (monitor_width - text_width) // 2
                text_y = monitor_y + (monitor_height - text_height) // 2
                
                draw.text((text_x, text_y), text, fill='#2196F3', font=font)
                
            except Exception:
                pass  # Skip text if font loading fails
        
        # Save PNG
        img.save(f'icon_{size}x{size}.png', 'PNG')
        print(f"Created icon_{size}x{size}.png")
    
    print("✅ App icons created successfully!")
    print("💡 To create an .icns file for macOS:")
    print("   1. Install iconutil (comes with Xcode)")
    print("   2. Create iconset folder structure")
    print("   3. Use: iconutil -c icns icon.iconset")

if __name__ == "__main__":
    create_app_icon()
