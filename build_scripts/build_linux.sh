#!/bin/bash
echo "Building Parquet Converter with Icon Support for Linux..."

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
if [ -f "src/resources/icons/app_icon.png" ]; then
    echo "Icon file found: src/resources/icons/app_icon.png"
else
    echo "WARNING: Icon file not found at src/resources/icons/app_icon.png"
    echo "The build will continue but the application won't have an icon."
fi

# Run PyInstaller with the updated spec file
echo "Building with icon support..."
python3 -m PyInstaller --noconfirm --name "Parquet Converter" --windowed --onefile --add-data "src/resources:resources" --icon "src/resources/icons/app_icon.png" src/parquet_converter_app.py

echo "Build complete! The executable is in the dist/ directory."
echo "To run the application: ./dist/Parquet\\ Converter"