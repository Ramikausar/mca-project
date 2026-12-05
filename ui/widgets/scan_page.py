import time
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit,
    QComboBox, QPushButton, QProgressBar, QTextEdit, QListWidget,
    QListWidgetItem, QMessageBox, QGroupBox, QSplitter
)
from PySide6.QtCore import Qt, Slot, QTimer
from core.helpers import validate_target, check_command_installed, create_card_title
from scanner.nmap_engine import NmapScanWorker
from database.repository import SecureScanRepository
from core.logger import logger

class ScanPage(QWidget):
    """Panel for configuring and running Nmap vulnerability scans, showing live logs and discovered targets."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.scan_worker = None
        self.active_scan_id = None
        self.scan_start_time = 0
        self.elapsed_timer = QTimer()
        self.elapsed_timer.timeout.connect(self.update_elapsed_time)
        self.init_ui()

    def init_ui(self):
        # Base horizontal layout with splitter for resizability
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        splitter = QSplitter(Qt.Horizontal)

        # ---------------------------------------------
        # LEFT PANEL: Scan Configuration
        # ---------------------------------------------
        config_widget = QWidget()
        config_vbox = QVBoxLayout(config_widget)
        config_vbox.setContentsMargins(0, 0, 0, 0)
        config_vbox.setSpacing(15)

        # Project Selection Box
        proj_frame = QFrame()
        proj_frame.setProperty("class", "CardFrame")
        proj_vbox = QVBoxLayout(proj_frame)
        proj_vbox.addWidget(create_card_title("Select Active Project", proj_frame))
        self.combo_project = QComboBox()
        proj_vbox.addWidget(self.combo_project)
        config_vbox.addWidget(proj_frame)

        # Target Configurations Card
        target_frame = QFrame()
        target_frame.setProperty("class", "CardFrame")
        target_vbox = QVBoxLayout(target_frame)
        target_vbox.addWidget(create_card_title("Target Setup", target_frame))
        
        target_vbox.addWidget(QLabel("IP / Hostname / CIDR / Range", target_frame))
        self.edit_target = QLineEdit()
        self.edit_target.setPlaceholderText("e.g. 192.168.1.1 or scanme.nmap.org or 192.168.1.0/24")
        self.edit_target.textChanged.connect(self.validate_target_input)
        target_vbox.addWidget(self.edit_target)
        
        self.lbl_validation_msg = QLabel("")
        self.lbl_validation_msg.setStyleSheet("color: #EF4444; font-size: 11px;")
        target_vbox.addWidget(self.lbl_validation_msg)
        config_vbox.addWidget(target_frame)

        # Scan Type & Arguments Card
        type_frame = QFrame()
        type_frame.setProperty("class", "CardFrame")
        type_vbox = QVBoxLayout(type_frame)
        type_vbox.addWidget(create_card_title("Scan Type Details", type_frame))
        
        self.combo_scan_type = QComboBox()
        self.combo_scan_type.addItems([
            "Quick Scan",
            "Full Scan",
            "Stealth Scan",
            "Version Detection",
            "OS Detection",
            "Aggressive Scan",
            "UDP Scan",
            "Custom Scan"
        ])
        self.combo_scan_type.currentTextChanged.connect(self.toggle_custom_arguments)
        type_vbox.addWidget(self.combo_scan_type)
        
        self.lbl_custom_args = QLabel("Custom Nmap Arguments:")
        self.lbl_custom_args.setVisible(False)
        type_vbox.addWidget(self.lbl_custom_args)
        
        self.edit_custom_args = QLineEdit()
        self.edit_custom_args.setPlaceholderText("e.g. -T4 -A -v --script vuln")
        self.edit_custom_args.setVisible(False)
        type_vbox.addWidget(self.edit_custom_args)
        config_vbox.addWidget(type_frame)

        # Action Buttons
        self.btn_start = QPushButton("Start Scan")
        self.btn_start.setProperty("class", "PrimaryButton")
        self.btn_start.clicked.connect(self.start_scan)
        
        self.btn_cancel = QPushButton("Cancel Scan")
        self.btn_cancel.setProperty("class", "DangerButton")
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_scan)

        config_vbox.addWidget(self.btn_start)
        config_vbox.addWidget(self.btn_cancel)
        config_vbox.addStretch()

        splitter.addWidget(config_widget)

        # ---------------------------------------------
        # RIGHT PANEL: Live Log and Progress Monitor
        # ---------------------------------------------
        monitor_widget = QWidget()
        monitor_vbox = QVBoxLayout(monitor_widget)
        monitor_vbox.setContentsMargins(0, 0, 0, 0)
        monitor_vbox.setSpacing(15)

        # Live Progress Header Card
        progress_frame = QFrame()
        progress_frame.setProperty("class", "CardFrame")
        prog_hbox = QHBoxLayout(progress_frame)
        
        self.lbl_status = QLabel("Status: Idle")
        self.lbl_elapsed = QLabel("Elapsed Time: 0s")
        prog_hbox.addWidget(self.lbl_status)
        prog_hbox.addStretch()
        prog_hbox.addWidget(self.lbl_elapsed)
        monitor_vbox.addWidget(progress_frame)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(12)
        monitor_vbox.addWidget(self.progress_bar)

        # Split log terminal and findings lists
        mid_splitter = QSplitter(Qt.Vertical)

        # Findings lists card
        findings_frame = QFrame()
        findings_frame.setProperty("class", "CardFrame")
        find_vbox = QVBoxLayout(findings_frame)
        find_vbox.addWidget(create_card_title("Live Findings Disclosures", findings_frame))
        
        lists_hbox = QHBoxLayout()
        
        # Discovered Hosts List
        self.list_hosts = QListWidget()
        self.list_hosts.setFocusPolicy(Qt.NoFocus)
        lists_hbox.addWidget(self.list_hosts)

        # Discovered Ports List
        self.list_ports = QListWidget()
        self.list_ports.setFocusPolicy(Qt.NoFocus)
        lists_hbox.addWidget(self.list_ports)

        find_vbox.addLayout(lists_hbox)
        mid_splitter.addWidget(findings_frame)

        # Logging Terminal Panel
        log_frame = QFrame()
        log_frame.setProperty("class", "CardFrame")
        log_vbox = QVBoxLayout(log_frame)
        log_vbox.addWidget(create_card_title("Vulnerability Engine Output Logs", log_frame))
        
        self.text_terminal = QTextEdit()
        self.text_terminal.setReadOnly(True)
        self.text_terminal.setStyleSheet("background-color: #030712; font-family: Consolas, monospace; color: #10B981;")
        log_vbox.addWidget(self.text_terminal)
        
        mid_splitter.addWidget(log_frame)
        monitor_vbox.addWidget(mid_splitter)

        splitter.addWidget(monitor_widget)
        
        # Set splitter sizes
        splitter.setSizes([300, 700])
        layout.addWidget(splitter)

        # Load projects list
        self.load_projects()

    def load_projects(self):
        """Loads available projects into combo box, creates Default if none."""
        self.combo_project.clear()
        projects = SecureScanRepository.list_projects()
        if not projects:
            SecureScanRepository.get_or_create_project("Default Project", "Auto-generated default project.")
            projects = SecureScanRepository.list_projects()
            
        for proj in projects:
            self.combo_project.addItem(proj.name, proj.id)

    def validate_target_input(self):
        """Validates target input matching format and updates view error borders."""
        target = self.edit_target.text().strip()
        if not target:
            self.lbl_validation_msg.setText("")
            self.edit_target.setStyleSheet("")
            return False
            
        t_type, cleaned = validate_target(target)
        if t_type:
            self.lbl_validation_msg.setText(f"Valid {t_type} configuration.")
            self.lbl_validation_msg.setStyleSheet("color: #10B981; font-size: 11px;")
            self.edit_target.setStyleSheet("border: 1px solid #10B981;")
            return True
        else:
            self.lbl_validation_msg.setText("Invalid IP address, range, CIDR or domain name structure.")
            self.lbl_validation_msg.setStyleSheet("color: #EF4444; font-size: 11px;")
            self.edit_target.setStyleSheet("border: 1px solid #EF4444;")
            return False

    def toggle_custom_arguments(self, text):
        is_custom = text == "Custom Scan"
        self.lbl_custom_args.setVisible(is_custom)
        self.edit_custom_args.setVisible(is_custom)

    def start_scan(self):
        """Triggers nmap scan workflow."""
        if not self.validate_target_input():
            QMessageBox.warning(self, "Invalid Parameters", "Please enter a valid target IP, Hostname, or Range before scanning.")
            return

        target = self.edit_target.text().strip()
        t_type, _ = validate_target(target)
        scan_type = self.combo_scan_type.currentText()
        custom_args = self.edit_custom_args.text().strip()
        project_id = self.combo_project.currentData()

        # Check if scanner tool is ready
        if not check_command_installed("nmap"):
            QMessageBox.critical(self, "Nmap Not Found", "Nmap is not installed or accessible in system path. Please install Nmap.")
            return

        # Disable start, enable cancel
        self.btn_start.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.combo_project.setEnabled(False)
        self.edit_target.setEnabled(False)
        self.combo_scan_type.setEnabled(False)
        self.edit_custom_args.setEnabled(False)

        # Clear logs and discovery lists
        self.text_terminal.clear()
        self.list_hosts.clear()
        self.list_ports.clear()
        self.progress_bar.setValue(0)

        # Save to DB
        self.active_scan_id = SecureScanRepository.create_scan(
            project_id=project_id,
            target_address=target,
            target_type=t_type,
            scan_type=scan_type,
            custom_args=custom_args if scan_type == "Custom Scan" else None
        )

        # Initialize elapsed time counters
        self.scan_start_time = time.time()
        self.lbl_elapsed.setText("Elapsed Time: 0s")
        self.elapsed_timer.start(1000)
        self.lbl_status.setText("Status: Scanning...")

        # Run Scan Worker thread
        self.scan_worker = NmapScanWorker(self.active_scan_id, target, scan_type, custom_args)
        self.scan_worker.log_message.connect(self.handle_log_message)
        self.scan_worker.progress_updated.connect(self.handle_progress)
        self.scan_worker.host_found.connect(self.handle_host_discovered)
        self.scan_worker.port_found.connect(self.handle_port_discovered)
        self.scan_worker.scan_finished.connect(self.handle_scan_finished)
        self.scan_worker.start()

    def cancel_scan(self):
        """Signals worker cancellation."""
        if self.scan_worker and self.scan_worker.isRunning():
            self.scan_worker.cancel()
            self.btn_cancel.setEnabled(False)
            self.lbl_status.setText("Status: Cancelling...")
            self.handle_log_message("[!] User requested scan cancellation. Terminating...")

    def update_elapsed_time(self):
        elapsed = int(time.time() - self.scan_start_time)
        self.lbl_elapsed.setText(f"Elapsed Time: {elapsed}s")

    @Slot(str)
    def handle_log_message(self, message):
        self.text_terminal.append(message)
        # Scroll to bottom
        self.text_terminal.verticalScrollBar().setValue(
            self.text_terminal.verticalScrollBar().maximum()
        )

    @Slot(int)
    def handle_progress(self, progress):
        self.progress_bar.setValue(progress)

    @Slot(str, str)
    def handle_host_discovered(self, host_ip, status):
        item = QListWidgetItem(f"Host: {host_ip} ({status})")
        self.list_hosts.addItem(item)

    @Slot(str, int, str, str)
    def handle_port_discovered(self, host_ip, port_number, service_name, state):
        item = QListWidgetItem(f"{host_ip} -> Port {port_number} ({service_name}) [{state}]")
        self.list_ports.addItem(item)

    @Slot(int, bool, str)
    def handle_scan_finished(self, scan_id, success, message):
        self.elapsed_timer.stop()
        self.btn_start.setEnabled(True)
        self.btn_cancel.setEnabled(False)
        self.combo_project.setEnabled(True)
        self.edit_target.setEnabled(True)
        self.combo_scan_type.setEnabled(True)
        self.edit_custom_args.setEnabled(True)
        
        if success:
            self.lbl_status.setText("Status: Completed")
            QMessageBox.information(self, "Scan Completed", "Network vulnerability scan finished successfully. Results saved to database.")
            # Notify Main window to refresh other pages
            if self.main_window:
                self.main_window.refresh_data()
        else:
            if message == "Scan Cancelled":
                self.lbl_status.setText("Status: Cancelled")
                self.edit_target.clear()
                self.lbl_validation_msg.setText("")
                self.edit_target.setStyleSheet("")
                self.progress_bar.setValue(0)
                self.text_terminal.clear()
                self.list_hosts.clear()
                self.list_ports.clear()
                self.lbl_elapsed.setText("Elapsed Time: 0s")
                QMessageBox.information(self, "Scan Cancelled", "The scan task was cancelled successfully. All inputs and discovery results have been cleared.")
            else:
                self.lbl_status.setText("Status: Failed")
                QMessageBox.warning(self, "Scan Failed", f"Vulnerability scan terminated. Reason: {message}")
