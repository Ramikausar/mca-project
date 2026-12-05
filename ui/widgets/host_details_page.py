from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QTextEdit,
    QMessageBox, QComboBox
)
from PySide6.QtCore import Qt, Slot
from database.repository import SecureScanRepository
from core.logger import logger
from core.constants import THEME_DARK

class HostDetailsPage(QWidget):
    """Host Details panel showing open ports, OS family details, risk scores, and vulnerabilities."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.current_scan_id = None
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header Bar with Back Button
        header_hbox = QHBoxLayout()
        self.btn_back = QPushButton("← Back to History")
        self.btn_back.setProperty("class", "SecondaryButton")
        self.btn_back.clicked.connect(self.go_back)
        header_hbox.addWidget(self.btn_back)
        
        self.lbl_title = QLabel("Host Assessment Disclosures")
        self.lbl_title.setStyleSheet("font-size: 18px; font-weight: bold;")
        header_hbox.addWidget(self.lbl_title)
        
        header_hbox.addStretch()

        # Host selector dropdown (visible only for multi-host scans)
        self.lbl_select_host = QLabel("Select Host:")
        self.lbl_select_host.setVisible(False)
        header_hbox.addWidget(self.lbl_select_host)
        
        self.combo_hosts = QComboBox()
        self.combo_hosts.setVisible(False)
        self.combo_hosts.currentIndexChanged.connect(self.select_host_changed)
        header_hbox.addWidget(self.combo_hosts)
        
        layout.addLayout(header_hbox)

        # Main Info Grid (IP, Hostname, MAC, OS, Risk Score)
        info_frame = QFrame()
        info_frame.setProperty("class", "CardFrame")
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(15, 15, 15, 15)
        info_layout.setSpacing(25)

        # Left Info block
        self.lbl_host_ip = QLabel("Target IP: N/A")
        self.lbl_host_ip.setStyleSheet("font-size: 14px; font-weight: bold; color: #00E5FF;")
        self.lbl_hostname = QLabel("Hostname: N/A")
        self.lbl_mac = QLabel("MAC: N/A | Vendor: N/A")
        self.lbl_os = QLabel("OS Detected: N/A")
        self.lbl_latency = QLabel("Latency: N/A")

        vbox_left = QVBoxLayout()
        vbox_left.addWidget(self.lbl_host_ip)
        vbox_left.addWidget(self.lbl_hostname)
        vbox_left.addWidget(self.lbl_mac)
        vbox_left.addWidget(self.lbl_os)
        vbox_left.addWidget(self.lbl_latency)
        info_layout.addLayout(vbox_left)

        info_layout.addStretch()

        # Right Risk Score indicator
        risk_vbox = QVBoxLayout()
        risk_vbox.setAlignment(Qt.AlignCenter)
        self.lbl_risk_title = QLabel("Risk Score")
        self.lbl_risk_title.setStyleSheet("font-size: 12px; text-transform: uppercase; color: #9CA3AF;")
        
        self.lbl_risk_value = QLabel("0.0")
        self.lbl_risk_value.setStyleSheet("font-size: 48px; font-weight: bold; color: #10B981;")
        
        self.lbl_risk_label = QLabel("SAFE")
        self.lbl_risk_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #10B981;")

        risk_vbox.addWidget(self.lbl_risk_title, alignment=Qt.AlignCenter)
        risk_vbox.addWidget(self.lbl_risk_value, alignment=Qt.AlignCenter)
        risk_vbox.addWidget(self.lbl_risk_label, alignment=Qt.AlignCenter)
        info_layout.addLayout(risk_vbox)

        layout.addWidget(info_frame)

        # Tabs for Discovered data details (Ports & Services, Vulnerabilities, Nikto Web Audit)
        self.tabs = QTabWidget()

        # Tab 1: Ports & Services
        self.tab_ports = QWidget()
        ports_vbox = QVBoxLayout(self.tab_ports)
        ports_vbox.setContentsMargins(10, 10, 10, 10)
        
        self.table_ports = QTableWidget(0, 7)
        self.table_ports.setHorizontalHeaderLabels([
            "Port", "Protocol", "State", "Service Name", "Product", "Version", "CPE"
        ])
        self.table_ports.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_ports.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_ports.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_ports.setFocusPolicy(Qt.NoFocus)
        ports_vbox.addWidget(self.table_ports)
        self.tabs.addTab(self.tab_ports, "Open Ports & Services")

        # Tab 2: Vulnerabilities
        self.tab_vulns = QWidget()
        vulns_vbox = QVBoxLayout(self.tab_vulns)
        vulns_vbox.setContentsMargins(10, 10, 10, 10)
        
        self.table_vulns = QTableWidget(0, 6)
        self.table_vulns.setHorizontalHeaderLabels([
            "Severity", "CVSS Score", "Vulnerability Discovered", "Detection Source", "CVE ID", "Remediation Recommendation"
        ])
        self.table_vulns.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_vulns.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_vulns.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_vulns.setFocusPolicy(Qt.NoFocus)
        self.table_vulns.doubleClicked.connect(self.show_vulnerability_description)
        vulns_vbox.addWidget(self.table_vulns)
        self.tabs.addTab(self.tab_vulns, "Vulnerabilities Identified")



        layout.addWidget(self.tabs)

    def load_scan_details(self, scan_id):
        """Fetches scan details from SQLite repository and updates UI tables."""
        self.current_scan_id = scan_id
        scan = SecureScanRepository.get_scan(scan_id)
        if not scan:
            QMessageBox.warning(self, "Error", f"Could not find scan record {scan_id} in database.")
            return

        self.lbl_title.setText(f"Scan Details: {scan.target.address} ({scan.scan_type})")

        # Check if hosts are present
        if not scan.hosts:
            # Set default values for empty scan
            self.lbl_host_ip.setText(f"Target IP: {scan.target.address}")
            self.lbl_hostname.setText("Hostname: N/A")
            self.lbl_mac.setText("MAC: N/A | Vendor: N/A")
            self.lbl_os.setText("OS Detected: N/A")
            self.lbl_latency.setText("Latency: N/A")
            self.lbl_risk_value.setText("0.0")
            self.lbl_risk_label.setText("SAFE")
            self.lbl_risk_value.setStyleSheet("font-size: 48px; font-weight: bold; color: #10B981;")
            self.lbl_risk_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #10B981;")
            
            self.table_ports.setRowCount(0)
            self.table_vulns.setRowCount(0)
            self.lbl_select_host.setVisible(False)
            self.combo_hosts.setVisible(False)
            return

        # Setup hosts dropdown
        self.combo_hosts.blockSignals(True)
        self.combo_hosts.clear()
        
        # Populate combo box with host records
        for host in scan.hosts:
            self.combo_hosts.addItem(f"{host.ip_address} ({host.hostname or 'No Name'})", host)
            
        self.combo_hosts.blockSignals(False)
        
        # Show dropdown only if there are multiple hosts
        has_multiple = len(scan.hosts) > 1
        self.lbl_select_host.setVisible(has_multiple)
        self.combo_hosts.setVisible(has_multiple)

        # Populate with the first host details
        self.populate_host_details(scan.hosts[0])

    def populate_host_details(self, host):
        """Fills the UI controls with the specific host's scan data."""
        self.lbl_host_ip.setText(f"Target IP: {host.ip_address}")
        self.lbl_hostname.setText(f"Hostname: {host.hostname or 'N/A'}")
        
        mac_vendor = f"MAC: {host.mac_address or 'N/A'}"
        if host.vendor:
            mac_vendor += f" ({host.vendor})"
        self.lbl_mac.setText(mac_vendor)

        os_name = "N/A"
        if host.operating_systems:
            os_name = host.operating_systems[0].name
        self.lbl_os.setText(f"OS Detected: {os_name}")
        self.lbl_latency.setText(f"Latency: {host.latency}s")

        # Update Risk Score card
        score = host.risk_score
        self.lbl_risk_value.setText(f"{score:.1f}")
        
        # Color coding risk score
        if score >= 8.0:
            self.lbl_risk_value.setStyleSheet("font-size: 48px; font-weight: bold; color: #EF4444;")
            self.lbl_risk_label.setText("CRITICAL RISK")
            self.lbl_risk_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #EF4444;")
        elif score >= 5.0:
            self.lbl_risk_value.setStyleSheet("font-size: 48px; font-weight: bold; color: #F59E0B;")
            self.lbl_risk_label.setText("HIGH/MEDIUM RISK")
            self.lbl_risk_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #F59E0B;")
        elif score >= 2.0:
            self.lbl_risk_value.setStyleSheet("font-size: 48px; font-weight: bold; color: #3B82F6;")
            self.lbl_risk_label.setText("MODERATE RISK")
            self.lbl_risk_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #3B82F6;")
        else:
            self.lbl_risk_value.setStyleSheet("font-size: 48px; font-weight: bold; color: #10B981;")
            self.lbl_risk_label.setText("SAFE")
            self.lbl_risk_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #10B981;")

        # Populate Ports
        self.table_ports.setRowCount(0)
        for port in host.ports:
            row = self.table_ports.rowCount()
            self.table_ports.insertRow(row)
            
            self.table_ports.setItem(row, 0, QTableWidgetItem(str(port.port_number)))
            self.table_ports.setItem(row, 1, QTableWidgetItem(port.protocol))
            self.table_ports.setItem(row, 2, QTableWidgetItem(port.state))
            
            srv = port.service
            self.table_ports.setItem(row, 3, QTableWidgetItem(srv.name if srv else "unknown"))
            self.table_ports.setItem(row, 4, QTableWidgetItem(srv.product if srv else "N/A"))
            self.table_ports.setItem(row, 5, QTableWidgetItem(srv.version if srv else "N/A"))
            self.table_ports.setItem(row, 6, QTableWidgetItem(srv.cpe if srv else "N/A"))

        # Populate Vulnerabilities
        self.table_vulns.setRowCount(0)
        for vuln in host.vulnerabilities:
            row = self.table_vulns.rowCount()
            self.table_vulns.insertRow(row)
            
            # Severity item with styling
            sev_item = QTableWidgetItem(vuln.severity)
            if vuln.severity == "Critical":
                sev_item.setForeground(Qt.red)
            elif vuln.severity == "High":
                # Dark Orange
                sev_item.setForeground(Qt.yellow)
            self.table_vulns.setItem(row, 0, sev_item)
            
            self.table_vulns.setItem(row, 1, QTableWidgetItem(f"{vuln.cvss_score:.1f}"))
            self.table_vulns.setItem(row, 2, QTableWidgetItem(vuln.title))
            self.table_vulns.setItem(row, 3, QTableWidgetItem(vuln.source))
            self.table_vulns.setItem(row, 4, QTableWidgetItem(vuln.cve_id or "N/A"))
            self.table_vulns.setItem(row, 5, QTableWidgetItem(vuln.recommendation or "N/A"))
            
            # Store full vulnerability objects internally for reference if double-clicked
            self.table_vulns.item(row, 2).setData(Qt.UserRole, vuln.description)

    @Slot(int)
    def select_host_changed(self, index):
        """Slot called when host selection combo box index is modified."""
        if index < 0:
            return
        host = self.combo_hosts.itemData(index)
        if host:
            self.populate_host_details(host)





    def show_vulnerability_description(self, index):
        """Displays dialog with full vulnerability descriptions on double-click."""
        row = index.row()
        title_item = self.table_vulns.item(row, 2)
        desc = title_item.data(Qt.UserRole)
        title = title_item.text()
        recom = self.table_vulns.item(row, 5).text()
        
        QMessageBox.information(
            self, "Vulnerability Breakdown",
            f"<b>Vulnerability:</b> {title}\n\n"
            f"<b>Details:</b>\n{desc or 'No description details available.'}\n\n"
            f"<b>Remediation:</b>\n{recom}"
        )



    def go_back(self):
        if self.main_window:
            self.main_window.switch_page("History")
