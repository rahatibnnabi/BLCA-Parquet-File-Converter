#!/bin/bash
echo "Building Parquet Converter with Icon Support for macOS..."

# Activate virtual environment if it exists
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "No virtual environment found. Consider creating one with: python3 -m venv venv"
fi

# Install dependencies if needed
pip install -r requirements.txt
pip install pyinstaller

# Verify icon files exist
echo "Checking icon files..."
if [ -f "src/resources/icons/app_icon.icns" ]; then
    echo "Icon file found: src/resources/icons/app_icon.icns"
else
    # Check if we have a PNG that we can convert to ICNS
    if [ -f "src/resources/icons/app_icon.png" ]; then
        echo "Found PNG icon. Checking if we can create an ICNS file..."
        
        # Check if required tools are available
        if command -v sips &> /dev/null && command -v iconutil &> /dev/null; then
            echo "Creating ICNS file from PNG..."
            
            # Create temporary iconset directory
            mkdir -p src/resources/icons/MyIcon.iconset
            
            # Generate different sized icons
            sips -z 16 16 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_16x16.png
            sips -z 32 32 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_16x16@2x.png
            sips -z 32 32 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_32x32.png
            sips -z 64 64 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_32x32@2x.png
            sips -z 128 128 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_128x128.png
            sips -z 256 256 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_128x128@2x.png
            sips -z 256 256 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_256x256.png
            sips -z 512 512 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_256x256@2x.png
            sips -z 512 512 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_512x512.png
            sips -z 1024 1024 src/resources/icons/app_icon.png --out src/resources/icons/MyIcon.iconset/icon_512x512@2x.png
            
            # Convert iconset to icns
            iconutil -c icns src/resources/icons/MyIcon.iconset -o src/resources/icons/app_icon.icns
            
            # Clean up
            rm -rf src/resources/icons/MyIcon.iconset
            
            echo "ICNS file created at src/resources/icons/app_icon.icns"
        else
            echo "WARNING: Could not create ICNS file. Missing required tools (sips, iconutil)."
            echo "The build will continue but the application won't have a proper icon."
        fi
    else
        echo "WARNING: No icon files found. The build will continue but the application won't have an icon."
    fi
fi

# Run PyInstaller with the updated spec file
echo "Building with icon support..."
python3 -m PyInstaller --noconfirm --name "Parquet Converter" --windowed --onefile --add-data "src/resources:resources" --icon "src/resources/icons/app_icon.icns" src/parquet_converter_app.py

echo "Build complete! The executable is in the dist/ directory."
echo "To run the application: open dist/Parquet\\ Converter.app"