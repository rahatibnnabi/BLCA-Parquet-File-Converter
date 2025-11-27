@echo off
echo Building Parquet Converter with Icon Support...

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat call venv\Scripts\activate.bat

REM Install dependencies if needed
pip install -r requirements.txt
pip install pyinstaller

REM Verify icon files exist
echo Checking icon files...
if exist src\resources\icons\app_icon.ico (
    echo Icon file found: src\resources\icons\app_icon.ico
) else (
    echo WARNING: Icon file not found at src\resources\icons\app_icon.ico
    echo The build will continue but the application won't have an icon.
)

REM Run PyInstaller with the updated spec file
echo Building with icon support...
python -m PyInstaller --noconfirm --name "Parquet Converter" --windowed --onefile --add-data "src/resources;resources" --icon "src/resources/icons/app_icon.ico" src/parquet_converter_app.py

echo Build complete! The executable is in the dist/parquet_converter directory.
pause