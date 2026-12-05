from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QGridLayout, QPushButton
)
from PySide6.QtCore import Qt
import pyqtgraph as pg
from database.repository import SecureScanRepository
from core.logger import logger
from core.constants import THEME_DARK
from core.helpers import create_card_title

class AnalyticsPage(QWidget):
    """Analytics view detailing statistical graphs and pie charts for service, ports, and OS distributions."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Main stats summary card
        stats_frame = QFrame()
        stats_frame.setProperty("class", "CardFrame")
        stats_grid = QGridLayout(stats_frame)
        stats_grid.setContentsMargins(15, 15, 15, 15)
        
        # Add labels
        self.lbl_total_scans = QLabel("Total Scans: 0")
        self.lbl_active_hosts = QLabel("Total Live Targets: 0")
        self.lbl_unique_services = QLabel("Unique Services Discovered: 0")
        self.lbl_critical_count = QLabel("Critical Vulnerabilities: 0")

        stats_grid.addWidget(self.lbl_total_scans, 0, 0)
        stats_grid.addWidget(self.lbl_active_hosts, 0, 1)
        stats_grid.addWidget(self.lbl_unique_services, 1, 0)
        stats_grid.addWidget(self.lbl_critical_count, 1, 1)
        
        layout.addWidget(stats_frame)

        # Plot Grid (2x2)
        grid_layout = QGridLayout()
        grid_layout.setSpacing(20)

        # 1. Port Distribution Plot
        self.card_ports = QFrame()
        self.card_ports.setProperty("class", "CardFrame")
        cp_vbox = QVBoxLayout(self.card_ports)
        cp_vbox.addWidget(create_card_title("Top 10 Open Ports Distribution", self.card_ports))
        self.plot_ports = pg.PlotWidget()
        self.plot_ports.showGrid(y=True, alpha=0.3)
        cp_vbox.addWidget(self.plot_ports)
        grid_layout.addWidget(self.card_ports, 0, 0)

        # 2. Service Distribution Plot
        self.card_services = QFrame()
        self.card_services.setProperty("class", "CardFrame")
        cs_vbox = QVBoxLayout(self.card_services)
        cs_vbox.addWidget(create_card_title("Common Running Services", self.card_services))
        self.plot_services = pg.PlotWidget()
        self.plot_services.showGrid(y=True, alpha=0.3)
        cs_vbox.addWidget(self.plot_services)
        grid_layout.addWidget(self.card_services, 0, 1)

        # 3. OS Family Distribution Plot
        self.card_os = QFrame()
        self.card_os.setProperty("class", "CardFrame")
        co_vbox = QVBoxLayout(self.card_os)
        co_vbox.addWidget(create_card_title("Operating System Platform Footprints", self.card_os))
        self.plot_os = pg.PlotWidget()
        self.plot_os.showGrid(y=True, alpha=0.3)
        co_vbox.addWidget(self.plot_os)
        grid_layout.addWidget(self.card_os, 1, 0)

        # 4. Risk Profile Plot
        self.card_risk = QFrame()
        self.card_risk.setProperty("class", "CardFrame")
        cr_vbox = QVBoxLayout(self.card_risk)
        cr_vbox.addWidget(create_card_title("Overall Risk Profile by Severity", self.card_risk))
        self.plot_risk = pg.PlotWidget()
        self.plot_risk.showGrid(y=True, alpha=0.3)
        cr_vbox.addWidget(self.plot_risk)
        grid_layout.addWidget(self.card_risk, 1, 1)

        layout.addLayout(grid_layout)

        # Initial load
        self.load_analytics()

    def load_analytics(self):
        """Fetches values from DB, updating labels and redraws all charts."""
        stats = SecureScanRepository.get_dashboard_stats()
        charts_data = SecureScanRepository.get_charts_data()
        
        if not stats or not charts_data:
            return

        # Update text labels
        self.lbl_total_scans.setText(f"Total Scans Performed: {stats.get('total_scans', 0)}")
        self.lbl_active_hosts.setText(f"Total Live Host Nodes: {stats.get('live_hosts', 0)}")
        self.lbl_unique_services.setText(f"Unique Services Discovered: {stats.get('services_count', 0)}")
        
        vulns = stats.get("vulnerabilities", {})
        crit = vulns.get("critical", 0)
        self.lbl_critical_count.setText(f"Critical Vulnerabilities Logged: {crit}")
        self.lbl_critical_count.setStyleSheet(f"color: {THEME_DARK['danger'] if crit > 0 else 'white'};")

        # 1. Ports Chart
        self.plot_ports.clear()
        ports_dist = charts_data.get("port_distribution", {})
        if ports_dist:
            x_vals = list(range(len(ports_dist)))
            ports = list(ports_dist.keys())
            counts = list(ports_dist.values())
            
            bar = pg.BarGraphItem(x=x_vals, height=counts, width=0.5, brush=pg.mkBrush('#00E5FF'))
            self.plot_ports.addItem(bar)
            
            ax = self.plot_ports.getAxis('bottom')
            ax.setTicks([[(i, f"Port {p}") for i, p in enumerate(ports)]])

        # 2. Services Chart
        self.plot_services.clear()
        services_dist = charts_data.get("service_distribution", {})
        if services_dist:
            x_vals = list(range(len(services_dist)))
            services = list(services_dist.keys())
            counts = list(services_dist.values())
            
            bar = pg.BarGraphItem(x=x_vals, height=counts, width=0.5, brush=pg.mkBrush('#3B82F6'))
            self.plot_services.addItem(bar)
            
            ax = self.plot_services.getAxis('bottom')
            ax.setTicks([[(i, s) for i, s in enumerate(services)]])

        # 3. OS Platform Chart
        self.plot_os.clear()
        os_dist = charts_data.get("os_distribution", {})
        if os_dist:
            x_vals = list(range(len(os_dist)))
            os_families = list(os_dist.keys())
            counts = list(os_dist.values())
            
            bar = pg.BarGraphItem(x=x_vals, height=counts, width=0.5, brush=pg.mkBrush('#10B981'))
            self.plot_os.addItem(bar)
            
            ax = self.plot_os.getAxis('bottom')
            ax.setTicks([[(i, o) for i, o in enumerate(os_families)]])

        # 4. Risk Profile Chart
        self.plot_risk.clear()
        vuln_dist = charts_data.get("vuln_distribution", {})
        if vuln_dist:
            sevs = ["Critical", "High", "Medium", "Low", "Info"]
            counts = [vuln_dist.get(s, 0) for s in sevs]
            x_vals = list(range(len(sevs)))
            
            colors = [
                (239, 68, 68),   # Critical
                (245, 158, 11),  # High
                (59, 130, 246),  # Medium
                (16, 185, 129),  # Low
                (156, 163, 175)  # Info
            ]
            for i in range(len(sevs)):
                bg = pg.BarGraphItem(x=[i], height=[counts[i]], width=0.5, brush=pg.mkBrush(*colors[i]))
                self.plot_risk.addItem(bg)
                
            ax = self.plot_risk.getAxis('bottom')
            ax.setTicks([[(i, s) for i, s in enumerate(sevs)]])

    def refresh_data(self):
        self.load_analytics()
