from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QPushButton, QHeaderView
)
from PySide6.QtCore import Qt
from database.repository import SecureScanRepository
from core.logger import logger

class LogsPage(QWidget):
    """Logs view displaying audit trail logs with levels filtering and query search."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Filters Bar
        filter_frame = QFrame()
        filter_frame.setProperty("class", "CardFrame")
        filter_hbox = QHBoxLayout(filter_frame)
        filter_hbox.setContentsMargins(10, 10, 10, 10)
        filter_hbox.setSpacing(15)

        filter_hbox.addWidget(QLabel("Search Logs:"))
        self.edit_search = QLineEdit()
        self.edit_search.setPlaceholderText("Search actions or messages...")
        self.edit_search.textChanged.connect(self.load_logs)
        filter_hbox.addWidget(self.edit_search)

        filter_hbox.addWidget(QLabel("Audit Severity:"))
        self.combo_severity = QComboBox()
        self.combo_severity.addItems(["All Severities", "INFO", "WARNING", "ERROR", "CRITICAL"])
        self.combo_severity.currentTextChanged.connect(self.load_logs)
        filter_hbox.addWidget(self.combo_severity)

        self.btn_refresh = QPushButton("Refresh Logs")
        self.btn_refresh.setProperty("class", "SecondaryButton")
        self.btn_refresh.clicked.connect(self.load_logs)
        filter_hbox.addWidget(self.btn_refresh)

        layout.addWidget(filter_frame)

        # Audit Logs Table
        self.table_logs = QTableWidget(0, 4)
        self.table_logs.setHorizontalHeaderLabels([
            "Timestamp", "Audit Action", "Severity Level", "Audit Message Details"
        ])
        self.table_logs.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        # Resize message column to fill extra space
        self.table_logs.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self.table_logs.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table_logs.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_logs.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_logs.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_logs.setFocusPolicy(Qt.NoFocus)
        layout.addWidget(self.table_logs)

        # Initial load
        self.load_logs()

    def load_logs(self):
        """Queries database audit logs and updates table."""
        logs = SecureScanRepository.get_audit_logs(limit=200)
        self.table_logs.setRowCount(0)

        search_query = self.edit_search.text().strip().lower()
        filter_sev = self.combo_severity.currentText()

        for l in logs:
            action = l.action
            severity = l.severity
            message = l.message
            
            # Apply search filter
            if search_query and not (search_query in action.lower() or search_query in message.lower()):
                continue

            # Apply severity filter
            if filter_sev != "All Severities" and filter_sev != severity:
                continue

            row = self.table_logs.rowCount()
            self.table_logs.insertRow(row)
            
            ts_str = l.timestamp.strftime("%Y-%m-%d %H:%M:%S") if l.timestamp else "N/A"
            self.table_logs.setItem(row, 0, QTableWidgetItem(ts_str))
            self.table_logs.setItem(row, 1, QTableWidgetItem(action))
            
            sev_item = QTableWidgetItem(severity)
            if severity in ["ERROR", "CRITICAL"]:
                sev_item.setForeground(Qt.red)
            elif severity == "WARNING":
                # Dark Orange / Yellow
                sev_item.setForeground(Qt.yellow)
            self.table_logs.setItem(row, 2, sev_item)
            
            self.table_logs.setItem(row, 3, QTableWidgetItem(message))

    def refresh_data(self):
        self.load_logs()
