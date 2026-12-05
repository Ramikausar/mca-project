import os
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget,
    QTableWidgetItem, QPushButton, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt
from database.repository import SecureScanRepository
from core.config import config
from core.logger import logger

class ReportsPage(QWidget):
    """Report management panel tracking generated documents (PDF, Excel, HTML) with digital verification."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header Info Card
        header_frame = QFrame()
        header_frame.setProperty("class", "CardFrame")
        header_hbox = QHBoxLayout(header_frame)
        header_hbox.setContentsMargins(15, 15, 15, 15)
        
        info_label = QLabel(
            "<b>Confidential Audit Logs Manager</b><br>"
            "This panel tracks exported vulnerability assessments. All records are cryptographic hashes calculated using SHA-256 for compliance verification."
        )
        info_label.setWordWrap(True)
        header_hbox.addWidget(info_label)
        layout.addWidget(header_frame)

        # Reports Table
        self.table_reports = QTableWidget(0, 5)
        self.table_reports.setHorizontalHeaderLabels([
            "ID", "Document Name", "Format", "Cryptographic Signature Hash (SHA-256)", "Generated Timestamp"
        ])
        self.table_reports.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        # Force column 3 (hash) to be wider
        self.table_reports.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table_reports.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_reports.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_reports.setFocusPolicy(Qt.NoFocus)
        self.table_reports.doubleClicked.connect(self.open_selected_report)
        layout.addWidget(self.table_reports)

        # Action Buttons
        actions_hbox = QHBoxLayout()
        
        self.btn_open = QPushButton("Open Selected Document")
        self.btn_open.setProperty("class", "PrimaryButton")
        self.btn_open.clicked.connect(self.open_selected_report)
        actions_hbox.addWidget(self.btn_open)

        self.btn_show_folder = QPushButton("Open Exports Directory")
        self.btn_show_folder.setProperty("class", "SecondaryButton")
        self.btn_show_folder.clicked.connect(self.open_exports_directory)
        actions_hbox.addWidget(self.btn_show_folder)

        self.btn_refresh = QPushButton("Refresh Table")
        self.btn_refresh.setProperty("class", "SecondaryButton")
        self.btn_refresh.clicked.connect(self.load_reports)
        actions_hbox.addWidget(self.btn_refresh)

        actions_hbox.addStretch()
        layout.addLayout(actions_hbox)

        # Initial load
        self.load_reports()

    def load_reports(self):
        """Fetches generated reports and updates UI table."""
        self.table_reports.setRowCount(0)
        
        # We can query all scans and fetch their reports
        scans = SecureScanRepository.list_scans()
        for scan in scans:
            # Refresh scan details to populate reports
            detailed_scan = SecureScanRepository.get_scan(scan.id)
            if not detailed_scan or not detailed_scan.reports:
                continue
                
            for rep in detailed_scan.reports:
                row = self.table_reports.rowCount()
                self.table_reports.insertRow(row)
                
                self.table_reports.setItem(row, 0, QTableWidgetItem(str(rep.id)))
                
                name_item = QTableWidgetItem(rep.file_name)
                # Store absolute path inside item user data
                name_item.setData(Qt.UserRole, rep.file_path)
                self.table_reports.setItem(row, 1, name_item)
                
                self.table_reports.setItem(row, 2, QTableWidgetItem(rep.file_type))
                self.table_reports.setItem(row, 3, QTableWidgetItem(rep.digital_signature or "Unsigned"))
                
                dt_str = rep.created_at.strftime("%Y-%m-%d %H:%M:%S") if rep.created_at else "N/A"
                self.table_reports.setItem(row, 4, QTableWidgetItem(dt_str))

    def get_selected_report_path(self):
        selected_ranges = self.table_reports.selectedRanges()
        if not selected_ranges:
            return None
        row = selected_ranges[0].topRow()
        name_item = self.table_reports.item(row, 1)
        if name_item:
            return name_item.data(Qt.UserRole)
        return None

    def open_selected_report(self):
        path_str = self.get_selected_report_path()
        if not path_str:
            QMessageBox.warning(self, "No Selection", "Please select a report document to open.")
            return

        path = Path(path_str)
        if not path.exists():
            QMessageBox.critical(self, "File Not Found", f"The report file could not be found at: {path}\nIt may have been deleted or moved.")
            return

        try:
            # Windows command to open file in system default viewer
            os.startfile(str(path))
        except Exception as e:
            logger.error(f"Error opening report file: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open report: {e}")

    def open_exports_directory(self):
        export_dir = Path(config.get("export_path"))
        export_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(export_dir))
        except Exception as e:
            logger.error(f"Error opening exports directory: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open folder: {e}")

    def refresh_data(self):
        self.load_reports()
