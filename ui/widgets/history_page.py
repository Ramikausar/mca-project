from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QPushButton, QHeaderView,
    QMessageBox, QMenu
)
from PySide6.QtCore import Qt, Slot
from database.repository import SecureScanRepository
from reports.pdf_report import PDFReportGenerator
from reports.html_report import HTMLReportGenerator
from reports.excel_report import ExcelReportGenerator
from core.logger import logger

class HistoryPage(QWidget):
    """Scan History panel enabling searching, filtering, deleting, and generating reports for past assessments."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Filter Options Bar
        filter_frame = QFrame()
        filter_frame.setProperty("class", "CardFrame")
        filter_hbox = QHBoxLayout(filter_frame)
        filter_hbox.setContentsMargins(10, 10, 10, 10)
        filter_hbox.setSpacing(15)

        filter_hbox.addWidget(QLabel("Search Target:"))
        self.edit_search = QLineEdit()
        self.edit_search.setPlaceholderText("Enter Target or Project...")
        self.edit_search.textChanged.connect(self.load_history)
        filter_hbox.addWidget(self.edit_search)

        filter_hbox.addWidget(QLabel("Filter Type:"))
        self.combo_type = QComboBox()
        self.combo_type.addItems(["All Types", "Quick Scan", "Full Scan", "Stealth Scan", "Other"])
        self.combo_type.currentTextChanged.connect(self.load_history)
        filter_hbox.addWidget(self.combo_type)

        filter_hbox.addWidget(QLabel("Filter Status:"))
        self.combo_status = QComboBox()
        self.combo_status.addItems(["All Statuses", "Completed", "Failed", "Scanning", "Cancelled"])
        self.combo_status.currentTextChanged.connect(self.load_history)
        filter_hbox.addWidget(self.combo_status)

        self.btn_refresh = QPushButton("Refresh Table")
        self.btn_refresh.setProperty("class", "SecondaryButton")
        self.btn_refresh.clicked.connect(self.load_history)
        filter_hbox.addWidget(self.btn_refresh)

        layout.addWidget(filter_frame)

        # Scans Data Table
        self.table_history = QTableWidget(0, 7)
        self.table_history.setHorizontalHeaderLabels([
            "ID", "Project", "Target Host", "Scan Type", "Status", "Duration", "Executed On"
        ])
        self.table_history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_history.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_history.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_history.setFocusPolicy(Qt.NoFocus)
        self.table_history.doubleClicked.connect(self.view_scan_details)
        self.table_history.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table_history.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.table_history)

        # Bottom Actions Bar
        actions_hbox = QHBoxLayout()
        
        self.btn_view = QPushButton("View Scan Details")
        self.btn_view.setProperty("class", "PrimaryButton")
        self.btn_view.clicked.connect(self.view_scan_details)
        actions_hbox.addWidget(self.btn_view)

        self.btn_report = QPushButton("Generate Report")
        self.btn_report.setProperty("class", "SecondaryButton")
        self.btn_report.clicked.connect(self.generate_report_from_selected)
        actions_hbox.addWidget(self.btn_report)

        self.btn_rerun = QPushButton("Re-run Scan")
        self.btn_rerun.setProperty("class", "SecondaryButton")
        self.btn_rerun.clicked.connect(self.rerun_scan)
        actions_hbox.addWidget(self.btn_rerun)

        self.btn_delete = QPushButton("Delete Record")
        self.btn_delete.setProperty("class", "DangerButton")
        self.btn_delete.clicked.connect(self.delete_scan)
        actions_hbox.addWidget(self.btn_delete)

        actions_hbox.addStretch()
        layout.addLayout(actions_hbox)

        # Initial data load
        self.load_history()

    def load_history(self):
        """Queries repository scans and updates table, applying live filtering."""
        scans = SecureScanRepository.list_scans()
        self.table_history.setRowCount(0)

        search_query = self.edit_search.text().strip().lower()
        filter_type = self.combo_type.currentText()
        filter_status = self.combo_status.currentText()

        for s in scans:
            target = s.target.address
            project_name = s.project.name
            scan_type = s.scan_type
            status = s.status
            
            # Apply text search filter
            if search_query and not (search_query in target.lower() or search_query in project_name.lower()):
                continue

            # Apply type filter
            if filter_type != "All Types":
                if filter_type == "Other" and scan_type in ["Quick Scan", "Full Scan", "Stealth Scan"]:
                    continue
                elif filter_type != "Other" and filter_type != scan_type:
                    continue

            # Apply status filter
            if filter_status != "All Statuses" and filter_status != status:
                continue

            row = self.table_history.rowCount()
            self.table_history.insertRow(row)
            
            self.table_history.setItem(row, 0, QTableWidgetItem(str(s.id)))
            self.table_history.setItem(row, 1, QTableWidgetItem(project_name))
            self.table_history.setItem(row, 2, QTableWidgetItem(target))
            self.table_history.setItem(row, 3, QTableWidgetItem(scan_type))
            self.table_history.setItem(row, 4, QTableWidgetItem(status))
            self.table_history.setItem(row, 5, QTableWidgetItem(f"{s.elapsed_time}s"))
            
            created_str = s.created_at.strftime("%Y-%m-%d %H:%M") if s.created_at else "N/A"
            self.table_history.setItem(row, 6, QTableWidgetItem(created_str))

    def get_selected_scan_id(self):
        selected_ranges = self.table_history.selectedRanges()
        if not selected_ranges:
            return None
        row = selected_ranges[0].topRow()
        scan_id_item = self.table_history.item(row, 0)
        if scan_id_item:
            return int(scan_id_item.text())
        return None

    def view_scan_details(self):
        scan_id = self.get_selected_scan_id()
        if not scan_id:
            QMessageBox.warning(self, "No Selection", "Please select a scan record to view details.")
            return

        # Redirect Main Window Stacked Widget to Host Details Page
        if self.main_window:
            self.main_window.show_host_details_page(scan_id)

    def rerun_scan(self):
        scan_id = self.get_selected_scan_id()
        if not scan_id:
            QMessageBox.warning(self, "No Selection", "Please select a scan record to re-run.")
            return

        scan = SecureScanRepository.get_scan(scan_id)
        if scan:
            target = scan.target.address
            scan_type = scan.scan_type
            custom_args = scan.custom_arguments

            if self.main_window:
                self.main_window.open_new_scan_with_params(target, scan_type, custom_args)

    def delete_scan(self):
        scan_id = self.get_selected_scan_id()
        if not scan_id:
            QMessageBox.warning(self, "No Selection", "Please select a scan record to delete.")
            return

        confirm = QMessageBox.question(
            self, "Confirm Delete", 
            f"Are you sure you want to permanently delete Scan ID {scan_id} and all its discovery data?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            success = SecureScanRepository.delete_scan(scan_id)
            if success:
                QMessageBox.information(self, "Success", "Scan record successfully deleted.")
                self.load_history()
                if self.main_window:
                    self.main_window.refresh_data()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete the scan record.")

    def generate_report_from_selected(self):
        scan_id = self.get_selected_scan_id()
        if not scan_id:
            QMessageBox.warning(self, "No Selection", "Please select a scan record to generate reports.")
            return

        menu = QMenu(self)
        pdf_action = menu.addAction("Export PDF Report")
        html_action = menu.addAction("Export HTML Report")
        excel_action = menu.addAction("Export Excel Spreadsheet")
        
        # Display menu below button
        action = menu.exec_(self.btn_report.mapToGlobal(self.btn_report.rect().bottomLeft()))
        if not action:
            return

        path = None
        err = None
        
        if action == pdf_action:
            path, err = PDFReportGenerator.generate(scan_id)
        elif action == html_action:
            path, err = HTMLReportGenerator.generate(scan_id)
        elif action == excel_action:
            path, err = ExcelReportGenerator.generate(scan_id)

        if path:
            QMessageBox.information(self, "Report Generated", f"Vulnerability report generated successfully.\nSaved at: {path}")
            if self.main_window:
                self.main_window.refresh_data()
        else:
            QMessageBox.critical(self, "Report Failed", f"Failed to generate report. Details: {err}")

    def show_context_menu(self, pos):
        """Displays right-click context menu options."""
        scan_id = self.get_selected_scan_id()
        if not scan_id:
            return
            
        menu = QMenu(self)
        view_action = menu.addAction("View Discovered Details")
        rerun_action = menu.addAction("Re-run Scan Task")
        pdf_action = menu.addAction("Export PDF Report")
        html_action = menu.addAction("Export HTML Report")
        excel_action = menu.addAction("Export Excel Spreadsheet")
        menu.addSeparator()
        delete_action = menu.addAction("Delete Scan Record")

        action = menu.exec(self.table_history.viewport().mapToGlobal(pos))
        if not action:
            return

        if action == view_action:
            self.view_scan_details()
        elif action == rerun_action:
            self.rerun_scan()
        elif action == pdf_action:
            path, err = PDFReportGenerator.generate(scan_id)
            self._handle_menu_report(path, err)
        elif action == html_action:
            path, err = HTMLReportGenerator.generate(scan_id)
            self._handle_menu_report(path, err)
        elif action == excel_action:
            path, err = ExcelReportGenerator.generate(scan_id)
            self._handle_menu_report(path, err)
        elif action == delete_action:
            self.delete_scan()

    def _handle_menu_report(self, path, err):
        if path:
            QMessageBox.information(self, "Report Generated", f"Vulnerability report generated successfully.\nSaved at: {path}")
            if self.main_window:
                self.main_window.refresh_data()
        else:
            QMessageBox.critical(self, "Report Failed", f"Failed to generate report. Details: {err}")

    def refresh_data(self):
        self.load_history()
