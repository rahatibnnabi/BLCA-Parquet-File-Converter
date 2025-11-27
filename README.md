# BLCA Parquet File Converter

A cross-platform desktop application for converting Parquet files containing acceleration data of BUET Low Cost Accelerometers (BLCAs) to CSV/Excel (.xlsx) format.

![Application Screenshot](assets/screenshots/windows_app.png)

## Features

- Convert single Parquet file or batch convert all files in a directory
- Choose between CSV or Excel output formats
- Track progress with integrated progress bar
- Non-blocking UI with thread-based processing
- Detailed conversion logging
- Cross-platform (Windows, Linux, macOS)

## Requirements

For development:

- Python 3.8 or higher (tested with Python 3.13)
- Dependencies listed in `requirements.txt`

For running the compiled application:

- No special requirements, runs as a standalone application

## Building from Source

### Prerequisites

1. Install Python 3.8 or higher
2. Clone this repository
3. Icons are already included in `src/resources/icons/`

### Windows

1. Run the build script:

   ```bat
   build_scripts\build_windows.bat
   ```

2. The standalone executable will be created in `dist\` directory as `Parquet Converter.exe`
3. You can distribute the executable file

### Linux

1. Make the build script executable:

   ```bash
   chmod +x build_scripts/build_linux.sh
   ```

2. Run the build script:

   ```bash
   ./build_scripts/build_linux.sh
   ```

3. The standalone executable will be created in `dist/` directory as `Parquet Converter`
4. You can distribute the executable file

### macOS

1. Make the build script executable:

   ```bash
   chmod +x build_scripts/build_macos.sh
   ```

2. Run the build script:

   ```bash
   ./build_scripts/build_macos.sh
   ```

3. The standalone executable will be created in `dist/` directory as `Parquet Converter.app`
4. You can distribute the `.app` bundle directly

## Development

To run the application without building:

```bash
pip install -r requirements.txt
python src/parquet_converter_app.py
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
