from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit,
    QPushButton, QCheckBox, QComboBox, QMessageBox, QGroupBox, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt
from core.config import config
from database.repository import SecureScanRepository
from core.helpers import get_tool_version, create_card_title
from core.logger import logger

class SettingsPage(QWidget):
    """Configuration control panel managing scanner paths, notifications, database backups and restorations."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 1. Tools Executable Configurations Card
        paths_frame = QFrame()
        paths_frame.setProperty("class", "CardFrame")
        paths_vbox = QVBoxLayout(paths_frame)
        paths_vbox.addWidget(create_card_title("Scanner Tools Configuration", paths_frame))

        # Nmap
        nmap_hbox = QHBoxLayout()
        nmap_hbox.addWidget(QLabel("Nmap Executable Name/Path:", paths_frame))
        self.edit_nmap_path = QLineEdit()
        nmap_hbox.addWidget(self.edit_nmap_path)
        self.lbl_nmap_ver = QLabel("Detecting...")
        nmap_hbox.addWidget(self.lbl_nmap_ver)
        paths_vbox.addLayout(nmap_hbox)


        layout.addWidget(paths_frame)

        # 2. General Preferences Card
        pref_frame = QFrame()
        pref_frame.setProperty("class", "CardFrame")
        pref_vbox = QVBoxLayout(pref_frame)
        pref_vbox.addWidget(create_card_title("General Preferences", pref_frame))

        # Default Scan Type
        scan_hbox = QHBoxLayout()
        scan_hbox.addWidget(QLabel("Default Scan Configuration:"))
        self.combo_default_scan = QComboBox()
        self.combo_default_scan.addItems(["Quick Scan", "Full Scan", "Stealth Scan", "Version Detection", "OS Detection", "Aggressive Scan"])
        scan_hbox.addWidget(self.combo_default_scan)
        pref_vbox.addLayout(scan_hbox)

        # Enable notification alerts
        self.chk_notifications = QCheckBox("Enable Notification popup alerts on scan completions")
        pref_vbox.addWidget(self.chk_notifications)
        
        # Auto-save setting
        self.chk_autosave = QCheckBox("Auto-save configuration settings changes instantly")
        pref_vbox.addWidget(self.chk_autosave)

        layout.addWidget(pref_frame)

        # 3. Database Management Card (Backup / Restore)
        db_frame = QFrame()
        db_frame.setProperty("class", "CardFrame")
        db_vbox = QVBoxLayout(db_frame)
        db_vbox.addWidget(create_card_title("Database Management", db_frame))

        db_vbox.addWidget(QLabel(f"Active SQLite DB File: {config.get('db_path')}"))

        # Backup & Restore buttons
        db_actions = QHBoxLayout()
        
        self.btn_backup = QPushButton("Create Database Backup")
        self.btn_backup.setProperty("class", "SecondaryButton")
        self.btn_backup.clicked.connect(self.create_db_backup)
        db_actions.addWidget(self.btn_backup)

        self.btn_restore = QPushButton("Restore Selected Backup")
        self.btn_restore.setProperty("class", "SecondaryButton")
        self.btn_restore.clicked.connect(self.restore_db_backup)
        db_actions.addWidget(self.btn_restore)
        
        db_actions.addStretch()
        db_vbox.addLayout(db_actions)

        # Table showing backups
        self.table_backups = QTableWidget(0, 4)
        self.table_backups.setHorizontalHeaderLabels(["ID", "Backup Filename", "File Size (KB)", "Created At"])
        self.table_backups.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_backups.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_backups.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_backups.setFocusPolicy(Qt.NoFocus)
        self.table_backups.setMaximumHeight(150)
        db_vbox.addWidget(self.table_backups)

        layout.addWidget(db_frame)

        # 4. Save and Defaults controls
        bottom_hbox = QHBoxLayout()
        
        self.btn_save = QPushButton("Save Settings")
        self.btn_save.setProperty("class", "PrimaryButton")
        self.btn_save.clicked.connect(self.save_settings)
        bottom_hbox.addWidget(self.btn_save)

        self.btn_defaults = QPushButton("Reset to Defaults")
        self.btn_defaults.setProperty("class", "SecondaryButton")
        self.btn_defaults.clicked.connect(self.reset_settings)
        bottom_hbox.addWidget(self.btn_defaults)

        bottom_hbox.addStretch()
        layout.addLayout(bottom_hbox)

        # Initial load
        self.load_settings()

    def load_settings(self):
        """Loads configuration configurations from config file into widgets."""
        self.edit_nmap_path.setText(config.get("nmap_path"))

        
        default_scan = config.get("default_scan_type")
        idx = self.combo_default_scan.findText(default_scan)
        if idx >= 0:
            self.combo_default_scan.setCurrentIndex(idx)
            
        self.chk_notifications.setChecked(config.get("notifications_enabled"))
        self.chk_autosave.setChecked(config.get("auto_save"))

        # Detect tool versions
        self.detect_tool_versions()

        # Load backups list
        self.load_backups_table()

    def detect_tool_versions(self):
        """Attempts to execute --version for local paths and outputs details."""
        nmap_path = self.edit_nmap_path.text().strip()
        nmap_ver = get_tool_version(nmap_path)
        self.lbl_nmap_ver.setText(f"Status: {nmap_ver[:25]}..." if len(nmap_ver) > 25 else f"Status: {nmap_ver}")
        


    def load_backups_table(self):
        """Populates backups list from repository backups list."""
        backups = SecureScanRepository.get_backups()
        self.table_backups.setRowCount(0)
        for b in backups:
            row = self.table_backups.rowCount()
            self.table_backups.insertRow(row)
            self.table_backups.setItem(row, 0, QTableWidgetItem(str(b.id)))
            
            name_item = QTableWidgetItem(b.file_name)
            name_item.setData(Qt.UserRole, b.file_path)
            self.table_backups.setItem(row, 1, name_item)
            
            kb_size = round(b.file_size / 1024.0, 1)
            self.table_backups.setItem(row, 2, QTableWidgetItem(str(kb_size)))
            
            ts_str = b.created_at.strftime("%Y-%m-%d %H:%M:%S") if b.created_at else "N/A"
            self.table_backups.setItem(row, 3, QTableWidgetItem(ts_str))

    def save_settings(self):
        """Saves values back to config and database settings log."""
        config.set("nmap_path", self.edit_nmap_path.text().strip())

        config.set("default_scan_type", self.combo_default_scan.currentText())
        config.set("notifications_enabled", self.chk_notifications.isChecked())
        config.set("auto_save", self.chk_autosave.isChecked())

        if config.save():
            QMessageBox.information(self, "Success", "Configuration settings saved successfully.")
            self.detect_tool_versions()
            SecureScanRepository.log_audit("Configuration Saved", "User saved updated application preferences.")
        else:
            QMessageBox.critical(self, "Error", "Failed to save configuration settings.")

    def reset_settings(self):
        confirm = QMessageBox.question(
            self, "Reset Settings", "Are you sure you want to reset all configurations to their default values?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            config.reset_to_defaults()
            self.load_settings()
            QMessageBox.information(self, "Reset Success", "All configurations set back to initial installation defaults.")

    def create_db_backup(self):
        success, details = SecureScanRepository.backup_database()
        if success:
            QMessageBox.information(self, "Backup Success", f"Database successfully backed up.\nDestination: {details}")
            self.load_backups_table()
        else:
            QMessageBox.critical(self, "Backup Failed", f"Database backup failed. Details: {details}")

    def restore_db_backup(self):
        selected_ranges = self.table_backups.selectedRanges()
        if not selected_ranges:
            QMessageBox.warning(self, "No Selection", "Please select a backup file from the backups table first.")
            return

        row = selected_ranges[0].topRow()
        path_item = self.table_backups.item(row, 1)
        backup_path = path_item.data(Qt.UserRole)
        backup_name = path_item.text()

        confirm = QMessageBox.question(
            self, "Confirm Restore",
            f"Are you sure you want to restore the database from backup: {backup_name}?\n"
            "This will overwrite the current database and cause the application data to reload.",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            success, msg = SecureScanRepository.restore_database(backup_path)
            if success:
                QMessageBox.information(self, "Restore Success", "Database restore completed. Please restart the application for the changes to take full effect.")
                self.load_backups_table()
                if self.main_window:
                    self.main_window.refresh_data()
            else:
                QMessageBox.critical(self, "Restore Failed", f"Failed to restore database: {msg}")

    def refresh_data(self):
        self.load_backups_table()
        self.detect_tool_versions()
