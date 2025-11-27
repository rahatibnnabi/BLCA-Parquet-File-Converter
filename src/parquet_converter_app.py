"""
Parquet to CSV/Excel Converter
------------------------------
A GUI application for converting Parquet files to CSV or Excel format.
Supports single file or directory batch processing with progress indication.

Features:
- Convert single Parquet file or all Parquet files in a directory
- Choose between CSV or Excel output format
- Progress tracking for batch operations
- Non-blocking UI with thread-based processing
- Error handling and logging
"""

import os
import sys
import pandas as pd
import pyarrow.parquet as pq
import logging
from pathlib import Path
from datetime import datetime
from typing import Union, List, Tuple, Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QRadioButton, QButtonGroup, QFileDialog, QProgressBar,
    QLabel, QComboBox, QMessageBox, QDialog, QTextEdit, QSplitter,
    QListWidget, QGroupBox
)
from PySide6.QtCore import Qt, Signal, QObject, QThread, QSize
from PySide6.QtGui import QIcon, QFont, QTextCursor


# Set up logging
def setup_logger():
    """Configure the application logger"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"parquet_converter_{timestamp}.log"
    
    # Create logger
    logger = logging.getLogger("ParquetConverter")
    logger.setLevel(logging.INFO)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Global logger
logger = setup_logger()


class LoggerWidget(QTextEdit):
    """Widget that displays log messages in the UI"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont("Courier", 9))
        self.setMaximumHeight(150)
        
    def append_log(self, text, level="INFO"):
        """Add a new log entry to the widget"""
        color = {
            "INFO": "black",
            "WARNING": "orange",
            "ERROR": "red",
            "SUCCESS": "green"
        }.get(level, "black")
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_text = f'<span style="color:{color};">[{timestamp}] {level}: {text}</span>'
        
        self.append(formatted_text)
        # Autoscroll to the bottom
        self.moveCursor(QTextCursor.End)


class WorkerSignals(QObject):
    """Defines the signals available from the worker thread"""
    finished = Signal()
    error = Signal(str)
    progress = Signal(int, int)  # (current, total)
    result = Signal(list)  # List of success/error for each file
    log = Signal(str, str)  # (message, level)


class ParquetConverterWorker(QThread):
    """Worker thread for processing Parquet files"""
    
    def __init__(self, files_to_convert, output_format, output_dir):
        super().__init__()
        self.files_to_convert = files_to_convert
        self.output_format = output_format
        self.output_dir = output_dir
        self.signals = WorkerSignals()
        
    def run(self):
        """Process all files in a separate thread"""
        results = []
        total_files = len(self.files_to_convert)
        
        for i, file_path in enumerate(self.files_to_convert):
            try:
                self.signals.log.emit(f"Processing {file_path.name}...", "INFO")
                self.signals.progress.emit(i, total_files)
                
                # Read the parquet file
                table = pq.read_table(file_path)
                df = table.to_pandas()
                
                # Determine output path with new extension
                output_ext = ".xlsx" if self.output_format == "excel" else ".csv"
                output_path = Path(self.output_dir) / f"{file_path.stem}{output_ext}"
                
                # Save according to selected format
                if self.output_format == "excel":
                    df.to_excel(output_path, index=False, header=False)
                else:
                    df.to_csv(output_path, index=False, header=False)
                
                self.signals.log.emit(f"Successfully converted {file_path.name} to {output_path.name}", "SUCCESS")
                results.append((file_path, True, None))
                
            except Exception as e:
                error_msg = str(e)
                self.signals.log.emit(f"Error converting {file_path.name}: {error_msg}", "ERROR")
                logger.error(f"Error converting {file_path}: {error_msg}", exc_info=True)
                results.append((file_path, False, error_msg))
            
            # Emit progress update
            self.signals.progress.emit(i + 1, total_files)
        
        # When all files are processed
        self.signals.result.emit(results)
        self.signals.finished.emit()


class AboutDialog(QDialog):
    """Dialog showing information about the application"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About Parquet to CSV/Excel Converter")
        self.setMinimumSize(500, 300)
        
        layout = QVBoxLayout()
        
        # Application title
        title_label = QLabel("Parquet to CSV/Excel Converter")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        
        # Description
        description = QTextEdit()
        description.setReadOnly(True)
        description.setHtml("""
        <p>A utility for converting Parquet files to CSV or Excel format with the following features:</p>
        <ul>
            <li>Single file or batch directory processing</li>
            <li>Choice of CSV or Excel output format</li>
            <li>Progress tracking for batch operations</li>
            <li>Non-blocking UI with thread-based processing</li>
            <li>Error handling and logging</li>
        </ul>
        
        <p>This application uses:</p>
        <ul>
            <li>PySide6 for the GUI</li>
            <li>PyArrow for Parquet file handling</li>
            <li>Pandas for data manipulation</li>
        </ul>
        """)
        
        # Close button
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.accept)
        
        # Assemble layout
        layout.addWidget(title_label)
        layout.addWidget(description)
        layout.addWidget(close_button)
        
        self.setLayout(layout)


class ParquetConverterApp(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.set_app_icon()  # Add app icon to window
        self.initUI()
    
    def set_app_icon(self):
        """Set the application window icon for taskbar and titlebar"""
        # Determine the application base path (works in dev and PyInstaller)
        if getattr(sys, 'frozen', False):
            # If the application is run as a bundle (PyInstaller)
            basedir = sys._MEIPASS
        else:
            # If running in development
            basedir = os.path.dirname(os.path.abspath(__file__))
        
        # Try possible icon locations
        icon_paths = [
            os.path.join(basedir, "resources", "icons", "app_icon.ico"),
            os.path.join(basedir, "resources", "icons", "app_icon.png"),
            os.path.join(basedir, "icons", "app_icon.ico"),
            os.path.join(basedir, "icons", "app_icon.png"),
        ]
        
        # Use the first icon that exists
        for icon_path in icon_paths:
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                logger.info(f"Setting application icon: {icon_path}")
                break
        
    def initUI(self):
        """Initialize the user interface"""
        self.setWindowTitle("Parquet to CSV/Excel Converter")
        self.setMinimumSize(700, 500)
        
        # Main widget and layout
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # === Selection Mode Group ===
        selection_group = QGroupBox("File Selection Mode")
        selection_layout = QVBoxLayout()
        
        self.single_file_radio = QRadioButton("Single File Selection")
        self.directory_radio = QRadioButton("Directory Selection (All Parquet Files)")
        
        self.mode_group = QButtonGroup()
        self.mode_group.addButton(self.single_file_radio)
        self.mode_group.addButton(self.directory_radio)
        self.single_file_radio.setChecked(True)
        
        selection_layout.addWidget(self.single_file_radio)
        selection_layout.addWidget(self.directory_radio)
        selection_group.setLayout(selection_layout)
        
        # === File Selection Button ===
        browse_layout = QHBoxLayout()
        self.browse_button = QPushButton("Browse...")
        self.browse_button.clicked.connect(self.browse_files)
        self.path_label = QLabel("No file selected")
        
        browse_layout.addWidget(self.browse_button)
        browse_layout.addWidget(self.path_label, 1)
        
        # === Output Format Selection ===
        format_group = QGroupBox("Output Format")
        format_layout = QHBoxLayout()
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["CSV", "Excel"])
        format_layout.addWidget(QLabel("Convert to:"))
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        format_group.setLayout(format_layout)
        
        # === Selected Files List ===
        self.files_list = QListWidget()
        self.files_list.setMinimumHeight(150)
        
        # === Progress Bar ===
        progress_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%v/%m files (%p%)")
        self.progress_bar.setValue(0)
        
        progress_layout.addWidget(QLabel("Progress:"))
        progress_layout.addWidget(self.progress_bar)
        
        # === Convert Button ===
        self.convert_button = QPushButton("Convert And Save")
        self.convert_button.clicked.connect(self.start_conversion)
        self.convert_button.setEnabled(False)
        
        # === Log Display ===
        log_group = QGroupBox("Conversion Log")
        log_layout = QVBoxLayout()
        self.log_widget = LoggerWidget()
        log_layout.addWidget(self.log_widget)
        log_group.setLayout(log_layout)
        
        # === Add About Button ===
        about_button = QPushButton("About")
        about_button.clicked.connect(self.show_about_dialog)
        
        # === Assemble Main Layout ===
        main_layout.addWidget(selection_group)
        main_layout.addLayout(browse_layout)
        main_layout.addWidget(format_group)
        main_layout.addWidget(QLabel("Selected Files:"))
        main_layout.addWidget(self.files_list)
        main_layout.addLayout(progress_layout)
        
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.convert_button)
        button_layout.addWidget(about_button)
        main_layout.addLayout(button_layout)
        
        main_layout.addWidget(log_group)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
        
        # Initialize with a log message
        self.log_widget.append_log("Application started. Please select files to convert.", "INFO")
        
    def browse_files(self):
        """Open file/directory selection dialog based on selected mode"""
        if self.single_file_radio.isChecked():
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Select Parquet File", "", "Parquet Files (*.parquet)"
            )
            
            if file_path:
                self.selected_files = [Path(file_path)]
                self.path_label.setText(file_path)
                self.convert_button.setEnabled(True)
                
                # Update files list
                self.files_list.clear()
                self.files_list.addItem(file_path)
                
                self.log_widget.append_log(f"Selected file: {file_path}", "INFO")
        else:
            # Directory selection
            dir_path = QFileDialog.getExistingDirectory(
                self, "Select Directory with Parquet Files"
            )
            
            if dir_path:
                # Find all .parquet files in the directory
                parquet_files = list(Path(dir_path).glob("**/*.parquet"))
                
                if not parquet_files:
                    QMessageBox.warning(
                        self, "No Files Found", 
                        "No Parquet files found in the selected directory."
                    )
                    self.convert_button.setEnabled(False)
                    return
                
                self.selected_files = parquet_files
                self.path_label.setText(f"{dir_path} ({len(parquet_files)} files)")
                self.convert_button.setEnabled(True)
                
                # Update files list
                self.files_list.clear()
                for file in parquet_files:
                    self.files_list.addItem(str(file))
                
                self.log_widget.append_log(f"Selected directory: {dir_path} with {len(parquet_files)} Parquet files", "INFO")
    
    def start_conversion(self):
        """Initiate the conversion process"""
        # Select output directory
        output_dir = QFileDialog.getExistingDirectory(
            self, "Select Output Directory"
        )
        
        if not output_dir:
            return
        
        # Get selected output format
        output_format = self.format_combo.currentText().lower()
        
        # Disable UI elements during conversion
        self.convert_button.setEnabled(False)
        self.browse_button.setEnabled(False)
        self.format_combo.setEnabled(False)
        self.single_file_radio.setEnabled(False)
        self.directory_radio.setEnabled(False)
        
        # Reset progress bar
        self.progress_bar.setValue(0)
        
        # Log start of conversion
        self.log_widget.append_log(
            f"Starting conversion of {len(self.selected_files)} files to {output_format} format", "INFO"
        )
        
        # Create and start worker thread
        self.worker = ParquetConverterWorker(
            self.selected_files, 
            output_format, 
            output_dir
        )
        
        # Connect signals
        self.worker.signals.progress.connect(self.update_progress)
        self.worker.signals.log.connect(self.log_widget.append_log)
        self.worker.signals.finished.connect(self.conversion_finished)
        self.worker.signals.result.connect(self.show_conversion_results)
        
        # Start processing
        self.worker.start()
    
    def update_progress(self, current, total):
        """Update the progress bar"""
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
    
    def conversion_finished(self):
        """Actions after conversion is complete"""
        # Re-enable UI elements
        self.convert_button.setEnabled(True)
        self.browse_button.setEnabled(True)
        self.format_combo.setEnabled(True)
        self.single_file_radio.setEnabled(True)
        self.directory_radio.setEnabled(True)
        
        self.log_widget.append_log("Conversion process completed", "INFO")
    
    def show_conversion_results(self, results):
        """Display summary of conversion results"""
        success_count = sum(1 for _, success, _ in results if success)
        error_count = len(results) - success_count
        
        if error_count == 0:
            QMessageBox.information(
                self, "Conversion Complete",
                f"Successfully converted all {len(results)} files."
            )
        else:
            QMessageBox.warning(
                self, "Conversion Complete with Errors",
                f"Converted {success_count} files successfully.\n"
                f"Failed to convert {error_count} files.\n\n"
                f"Please check the log for details."
            )
    
    def show_about_dialog(self):
        """Show the about dialog"""
        dialog = AboutDialog(self)
        dialog.exec()


if __name__ == "__main__":
    # Enable High DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    window = ParquetConverterApp()
    window.show()
    sys.exit(app.exec())