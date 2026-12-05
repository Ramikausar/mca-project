from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QPushButton, QStackedWidget, QLineEdit, QSplitter, QMessageBox, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QColor

# Widgets Imports
from ui.widgets.dashboard_page import DashboardPage
from ui.widgets.projects_page import ProjectsPage
from ui.widgets.scan_page import ScanPage
from ui.widgets.history_page import HistoryPage
from ui.widgets.host_details_page import HostDetailsPage
from ui.widgets.analytics_page import AnalyticsPage
from ui.widgets.reports_page import ReportsPage
from ui.widgets.logs_page import LogsPage
from ui.widgets.settings_page import SettingsPage
from ui.widgets.help_page import HelpPage
from ui.widgets.about_page import AboutPage

# Central Styles
from ui.resources.styles import GLOBAL_STYLE
from core.helpers import get_system_metrics
from core.constants import APP_NAME

class MainWindow(QMainWindow):
    """Main window shell containing navigation sidebar, top system performance status, and pages container."""

    def __init__(self, current_user=None):
        super().__init__()
        self.current_user = current_user or {"username": "admin", "role": "admin"}
        self.setWindowTitle(f"{APP_NAME} - Enterprise Desktop Vulnerability Assessment")
        self.resize(1280, 800)
        self.init_ui()

    def init_ui(self):
        # Apply QSS globally
        self.setStyleSheet(GLOBAL_STYLE)

        # Central Widget
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        # Main Layout: Sidebar on Left, Content Panel on Right
        main_hbox = QHBoxLayout(central_widget)
        main_hbox.setContentsMargins(0, 0, 0, 0)
        main_hbox.setSpacing(0)

        # ---------------------------------------------
        # LEFT COLUMN: Sidebar Navigation Panel
        # ---------------------------------------------
        sidebar_frame = QFrame(central_widget)
        sidebar_frame.setObjectName("SidebarFrame")
        sidebar_frame.setFixedWidth(240)
        
        sidebar_vbox = QVBoxLayout(sidebar_frame)
        sidebar_vbox.setContentsMargins(0, 0, 0, 10)
        sidebar_vbox.setSpacing(2)

        # Logo Area
        logo_lbl = QLabel("SECURESCAN PRO", sidebar_frame)
        logo_lbl.setObjectName("SidebarTitle")
        logo_lbl.setAlignment(Qt.AlignCenter)
        sidebar_vbox.addWidget(logo_lbl)

        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #1F2937;")
        sidebar_vbox.addWidget(line)

        # Navigation Buttons Setup
        self.nav_buttons = {}
        self.pages_mapping = [
            ("Dashboard", "🛡️ Dashboard"),
            ("Projects", "📁 Projects Manager"),
            ("New Scan", "⚡ Nmap Port Scan"),
            ("History", "📜 Scan History"),
            ("Analytics", "📊 Graphs & Analytics"),
            ("Reports", "📄 Report Archive"),
            ("Logs", "📋 System Audit Logs"),
            ("Settings", "⚙️ Preferences"),
            ("Help", "❓ User Manual"),
            ("About", "ℹ️ About System")
        ]

        for page_id, label in self.pages_mapping:
            btn = QPushButton(label, sidebar_frame)
            btn.setObjectName(f"NavBtn_{page_id}")
            btn.setCheckable(True)
            btn.setProperty("class", "SidebarButton")
            btn.clicked.connect(lambda checked=False, pid=page_id: self.switch_page(pid))
            sidebar_vbox.addWidget(btn)
            self.nav_buttons[page_id] = btn

        # Make Dashboard active by default
        self.nav_buttons["Dashboard"].setChecked(True)

        sidebar_vbox.addStretch()

        # User Profile & Logout Box in Sidebar
        user_card = QFrame(sidebar_frame)
        user_card.setStyleSheet("""
            QFrame {
                background-color: #111827;
                border: 1px solid #1F2937;
                border-radius: 10px;
                margin: 4px 8px;
                padding: 4px;
            }
        """)
        user_vbox = QVBoxLayout(user_card)
        user_vbox.setContentsMargins(8, 8, 8, 8)
        user_vbox.setSpacing(4)

        self.lbl_sidebar_user = QLabel(f"👤 {self.current_user.get('username', 'admin')}", user_card)
        self.lbl_sidebar_user.setStyleSheet("color: #00E5FF; font-weight: bold; font-size: 12px;")
        
        self.lbl_sidebar_role = QLabel(f"Role: {str(self.current_user.get('role', 'Admin')).capitalize()}", user_card)
        self.lbl_sidebar_role.setStyleSheet("color: #9CA3AF; font-size: 11px;")

        btn_logout = QPushButton("🔒 Logout / Switch", user_card)
        btn_logout.setCursor(Qt.PointingHandCursor)
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: rgba(239, 68, 68, 0.12);
                color: #EF4444;
                border: 1px solid rgba(239, 68, 68, 0.3);
                border-radius: 6px;
                padding: 6px 10px;
                font-size: 11px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #EF4444;
                color: #FFFFFF;
                border-color: #EF4444;
            }
        """)
        btn_logout.clicked.connect(self.handle_logout)

        user_vbox.addWidget(self.lbl_sidebar_user)
        user_vbox.addWidget(self.lbl_sidebar_role)
        user_vbox.addWidget(btn_logout)
        sidebar_vbox.addWidget(user_card)

        main_hbox.addWidget(sidebar_frame)

        # ---------------------------------------------
        # RIGHT COLUMN: Content Panel (Top bar + Stacked Pages)
        # ---------------------------------------------
        content_widget = QWidget(central_widget)
        content_vbox = QVBoxLayout(content_widget)
        content_vbox.setContentsMargins(0, 0, 0, 0)
        content_vbox.setSpacing(0)

        # Top Bar Frame
        top_bar_frame = QFrame(content_widget)
        top_bar_frame.setObjectName("TopBarFrame")
        top_bar_hbox = QHBoxLayout(top_bar_frame)
        top_bar_hbox.setContentsMargins(20, 10, 20, 10)

        # Title Info
        title_vbox = QVBoxLayout()
        self.lbl_page_title = QLabel("Dashboard Summary", top_bar_frame)
        self.lbl_page_title.setObjectName("TopBarTitle")
        self.lbl_page_subtitle = QLabel("Overview of network vulnerabilities and scan inventory", top_bar_frame)
        self.lbl_page_subtitle.setObjectName("TopBarSubtitle")
        title_vbox.addWidget(self.lbl_page_title)
        title_vbox.addWidget(self.lbl_page_subtitle)
        top_bar_hbox.addLayout(title_vbox)

        top_bar_hbox.addStretch()

        # Top Bar Session Indicator & System Metrics
        metrics_hbox = QHBoxLayout()
        metrics_hbox.setSpacing(14)
        
        self.lbl_user_badge = QLabel(f"👤 {self.current_user.get('username', 'admin')} [{self.current_user.get('role', 'Admin').upper()}]", top_bar_frame)
        self.lbl_user_badge.setStyleSheet("""
            QLabel {
                background-color: rgba(0, 229, 255, 0.12);
                color: #00E5FF;
                border: 1px solid rgba(0, 229, 255, 0.35);
                border-radius: 12px;
                padding: 4px 10px;
                font-size: 11px;
                font-weight: 600;
            }
        """)
        metrics_hbox.addWidget(self.lbl_user_badge)

        self.lbl_cpu = QLabel("CPU: 0%", top_bar_frame)
        self.lbl_cpu.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        self.lbl_mem = QLabel("RAM: 0%", top_bar_frame)
        self.lbl_mem.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        
        metrics_hbox.addWidget(self.lbl_cpu)
        metrics_hbox.addWidget(self.lbl_mem)
        top_bar_hbox.addLayout(metrics_hbox)

        content_vbox.addWidget(top_bar_frame)

        # Stacked Pages Widget
        self.stacked_pages = QStackedWidget(content_widget)

        # Instantiate page widgets
        self.page_dashboard = DashboardPage(self)
        self.page_projects = ProjectsPage(self)
        self.page_scan = ScanPage(self)
        self.page_history = HistoryPage(self)
        self.page_host_details = HostDetailsPage(self)
        self.page_analytics = AnalyticsPage(self)
        self.page_reports = ReportsPage(self)
        self.page_logs = LogsPage(self)
        self.page_settings = SettingsPage(self)
        self.page_help = HelpPage(self)
        self.page_about = AboutPage(self)

        # Add to stack
        self.stacked_pages.addWidget(self.page_dashboard)    # Index 0
        self.stacked_pages.addWidget(self.page_projects)     # Index 1
        self.stacked_pages.addWidget(self.page_scan)         # Index 2
        self.stacked_pages.addWidget(self.page_history)      # Index 3
        self.stacked_pages.addWidget(self.page_host_details) # Index 4
        self.stacked_pages.addWidget(self.page_analytics)     # Index 5
        self.stacked_pages.addWidget(self.page_reports)       # Index 6
        self.stacked_pages.addWidget(self.page_logs)          # Index 7
        self.stacked_pages.addWidget(self.page_settings)      # Index 8
        self.stacked_pages.addWidget(self.page_help)          # Index 9
        self.stacked_pages.addWidget(self.page_about)         # Index 10

        content_vbox.addWidget(self.stacked_pages)
        main_hbox.addWidget(content_widget)

        # Setup System performance refresh timer (every 3 seconds)
        self.metrics_timer = QTimer()
        self.metrics_timer.timeout.connect(self.update_system_metrics)
        self.metrics_timer.start(3000)

        # Initial metrics load
        self.update_system_metrics()

    def update_system_metrics(self):
        metrics = get_system_metrics()
        self.lbl_cpu.setText(f"CPU: {metrics['cpu']:.1f}%")
        self.lbl_mem.setText(f"RAM: {metrics['memory']:.1f}%")

    def switch_page(self, page_id):
        """Switches stacked widget active index and updates titles and sidebar button highlight states."""
        # Uncheck all buttons except the clicked one
        for pid, btn in self.nav_buttons.items():
            btn.setChecked(pid == page_id)

        # Select index based on page_id
        index = 0
        subtitle = ""
        title = ""

        if page_id == "Dashboard":
            index = 0
            title = "Dashboard Summary"
            subtitle = "Overview of network vulnerabilities and scan inventory"
            self.page_dashboard.load_data()
        elif page_id == "Projects":
            index = 1
            title = "Projects Manager"
            subtitle = "Organize security scans and targets by scopes"
            self.page_projects.load_projects()
        elif page_id == "New Scan":
            index = 2
            title = "Nmap Port Scanner"
            subtitle = "Launch single/range host port scans and service detection"
            self.page_scan.load_projects()
        elif page_id == "History":
            index = 3
            title = "Scan History Archive"
            subtitle = "Search, review, delete or export past scan records"
            self.page_history.load_history()
        elif page_id == "HostDetails":
            index = 4
            title = "Host Assessment Disclosures"
            subtitle = "Detailed vulnerabilities breakdown, open ports, and remediation suggestions"
        elif page_id == "Analytics":
            index = 5
            title = "Graphs & Visual Analytics"
            subtitle = "Comprehensive distribution plots of ports, services, operating systems, and risks"
            self.page_analytics.load_analytics()
        elif page_id == "Reports":
            index = 6
            title = "Report Archive & Audit Logs"
            subtitle = "Exported assessment sheets and cryptographically signed PDF documents"
            self.page_reports.load_reports()
        elif page_id == "Logs":
            index = 7
            title = "System Audit Logs"
            subtitle = "Internal security audit trail and system logging details"
            self.page_logs.load_logs()
        elif page_id == "Settings":
            index = 8
            title = "Application Settings"
            subtitle = "Configure executable paths, databases, exports, and backup restorations"
            self.page_settings.load_settings()
        elif page_id == "Help":
            index = 9
            title = "User Manual & Reference"
            subtitle = "Reference guides for CVSS matrices, scan parameters, and tool guides"
        elif page_id == "About":
            index = 10
            title = "About System"
            subtitle = "MCA Final Year Project information and software specifications"

        self.lbl_page_title.setText(title)
        self.lbl_page_subtitle.setText(subtitle)
        self.stacked_pages.setCurrentIndex(index)

    def show_host_details_page(self, scan_id):
        """Allows detail redirection from History or Dashboard pages."""
        self.page_host_details.load_scan_details(scan_id)
        self.switch_page("HostDetails")

    def open_new_scan_with_params(self, target, scan_type, custom_args=None):
        """Allows duplicate scan task setups."""
        self.page_scan.edit_target.setText(target)
        idx = self.page_scan.combo_scan_type.findText(scan_type)
        if idx >= 0:
            self.page_scan.combo_scan_type.setCurrentIndex(idx)
        if custom_args:
            self.page_scan.edit_custom_args.setText(custom_args)
            
        self.switch_page("New Scan")

    def refresh_data(self):
        """Triggers updates across widgets when scans or database states change."""
        self.page_dashboard.load_data()
        self.page_projects.refresh_data()
        self.page_scan.load_projects()
        self.page_history.load_history()
        self.page_analytics.refresh_data()
        self.page_reports.refresh_data()
        self.page_logs.refresh_data()
        self.page_settings.refresh_data()

    def handle_logout(self):
        """Logs out the current operator and presents the login authentication dialog."""
        reply = QMessageBox.question(
            self,
            "Confirm Logout",
            f"Are you sure you want to log out from SecureScan Pro (Operator: {self.current_user.get('username', 'admin')})?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            from database.repository import SecureScanRepository
            from ui.windows.login_window import LoginWindow
            username = self.current_user.get("username", "admin")
            SecureScanRepository.log_audit("User Logout", f"Operator '{username}' logged out successfully.")
            self.hide()
            self.login_window = LoginWindow(on_success_callback=self.on_relogin_success)
            self.login_window.show()

    def on_relogin_success(self, user_data):
        """Handles session reload after successful re-authentication."""
        self.current_user = user_data or {"username": "admin", "role": "admin"}
        self.lbl_sidebar_user.setText(f"👤 {self.current_user.get('username', 'admin')}")
        self.lbl_sidebar_role.setText(f"Role: {str(self.current_user.get('role', 'Admin')).capitalize()}")
        self.lbl_user_badge.setText(f"👤 {self.current_user.get('username', 'admin')} [{self.current_user.get('role', 'Admin').upper()}]")
        self.show()
        self.refresh_data()

