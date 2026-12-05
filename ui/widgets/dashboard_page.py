from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QTableWidget, 
    QTableWidgetItem, QHeaderView, QPushButton, QGridLayout
)
from PySide6.QtCore import Qt, QTimer
import pyqtgraph as pg
from database.repository import SecureScanRepository
from core.logger import logger
from core.constants import THEME_DARK
from core.helpers import create_card_title

class DashboardPage(QWidget):
    """Dashboard view showcasing vulnerability metrics, recent scans, and live analytics charts."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # 1. Top Title (optional, handled by Main Window topbar, but local sub-header is fine)
        # 2. Metric Grid
        metric_layout = QHBoxLayout()
        metric_layout.setSpacing(15)

        self.card_total_scans = self.create_metric_card("Total Scans", "0", THEME_DARK["accent"])
        self.card_live_hosts = self.create_metric_card("Live Hosts", "0", THEME_DARK["success"])
        self.card_open_ports = self.create_metric_card("Open Ports", "0", THEME_DARK["info"])
        self.card_critical = self.create_metric_card("Critical Risks", "0", THEME_DARK["danger"])

        metric_layout.addWidget(self.card_total_scans)
        metric_layout.addWidget(self.card_live_hosts)
        metric_layout.addWidget(self.card_open_ports)
        metric_layout.addWidget(self.card_critical)
        layout.addLayout(metric_layout)

        # 3. Charts & Analytics Section
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)

        # Chart 1 Card: Vulnerability Severity
        self.chart1_card = QFrame()
        self.chart1_card.setObjectName("Chart1Card")
        self.chart1_card.setProperty("class", "CardFrame")
        c1_vbox = QVBoxLayout(self.chart1_card)
        c1_vbox.addWidget(create_card_title("Vulnerability Severity Profile", self.chart1_card))
        
        # PyQtGraph Plot
        pg.setConfigOption('background', '#111827')
        pg.setConfigOption('foreground', '#9CA3AF')
        self.vuln_plot = pg.PlotWidget()
        self.vuln_plot.setMaximumHeight(220)
        self.vuln_plot.showGrid(x=False, y=True, alpha=0.3)
        c1_vbox.addWidget(self.vuln_plot)
        charts_layout.addWidget(self.chart1_card)

        # Chart 2 Card: Scan Timeline
        self.chart2_card = QFrame()
        self.chart2_card.setObjectName("Chart2Card")
        self.chart2_card.setProperty("class", "CardFrame")
        c2_vbox = QVBoxLayout(self.chart2_card)
        c2_vbox.addWidget(create_card_title("Scan History (Last 7 Days)", self.chart2_card))
        
        self.timeline_plot = pg.PlotWidget()
        self.timeline_plot.setMaximumHeight(220)
        self.timeline_plot.showGrid(x=True, y=True, alpha=0.3)
        c2_vbox.addWidget(self.timeline_plot)
        charts_layout.addWidget(self.chart2_card)

        layout.addLayout(charts_layout)

        # 4. Recent Scans & Reports (Side-by-side)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)

        # Recent Scans Table Card
        self.scans_card = QFrame()
        self.scans_card.setProperty("class", "CardFrame")
        scans_vbox = QVBoxLayout(self.scans_card)
        scans_vbox.addWidget(create_card_title("Recent Scans", self.scans_card))
        
        self.table_scans = QTableWidget(0, 4)
        self.table_scans.setHorizontalHeaderLabels(["Target", "Type", "Status", "Date"])
        self.table_scans.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_scans.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_scans.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_scans.setFocusPolicy(Qt.NoFocus)
        self.table_scans.setMaximumHeight(200)
        scans_vbox.addWidget(self.table_scans)
        bottom_layout.addWidget(self.scans_card)

        # Recent Reports Table Card
        self.reports_card = QFrame()
        self.reports_card.setProperty("class", "CardFrame")
        reports_vbox = QVBoxLayout(self.reports_card)
        reports_vbox.addWidget(create_card_title("Recent Reports", self.reports_card))
        
        self.table_reports = QTableWidget(0, 3)
        self.table_reports.setHorizontalHeaderLabels(["Filename", "Type", "Generated At"])
        self.table_reports.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_reports.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_reports.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_reports.setFocusPolicy(Qt.NoFocus)
        self.table_reports.setMaximumHeight(200)
        reports_vbox.addWidget(self.table_reports)
        bottom_layout.addWidget(self.reports_card)

        layout.addLayout(bottom_layout)

        # Setup Auto-refresh Timer (every 10 seconds)
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.load_data)
        self.refresh_timer.start(10000)

        # Load initial data
        self.load_data()

    def create_metric_card(self, label_text, value_text, color_hex):
        card = QFrame()
        card.setProperty("class", "CardFrame")
        
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(15, 15, 15, 15)
        
        val_label = QLabel(value_text, card)
        val_label.setObjectName("MetricValue")
        val_label.setProperty("class", "MetricValue")
        val_label.setStyleSheet(f"color: {color_hex};")
        
        lbl_label = QLabel(label_text, card)
        lbl_label.setObjectName("MetricLabel")
        lbl_label.setProperty("class", "MetricLabel")
        
        vbox.addWidget(val_label)
        vbox.addWidget(lbl_label)
        
        # Save reference to label so we can update it
        card.value_label = val_label
        return card

    def load_data(self):
        """Fetches latest dashboard statistics and updates UI."""
        stats = SecureScanRepository.get_dashboard_stats()
        if not stats:
            return

        # Update KPIs
        self.card_total_scans.value_label.setText(str(stats.get("total_scans", 0)))
        self.card_live_hosts.value_label.setText(str(stats.get("live_hosts", 0)))
        self.card_open_ports.value_label.setText(str(stats.get("open_ports", 0)))
        
        vulns = stats.get("vulnerabilities", {})
        crit_count = vulns.get("critical", 0)
        self.card_critical.value_label.setText(str(crit_count))

        # Update Recent Scans Table
        recent_scans = stats.get("recent_scans", [])
        self.table_scans.setRowCount(0)
        for s in recent_scans:
            row = self.table_scans.rowCount()
            self.table_scans.insertRow(row)
            self.table_scans.setItem(row, 0, QTableWidgetItem(s["target"]))
            self.table_scans.setItem(row, 1, QTableWidgetItem(s["scan_type"]))
            self.table_scans.setItem(row, 2, QTableWidgetItem(s["status"]))
            created_str = s["created_at"].strftime("%Y-%m-%d %H:%M") if s["created_at"] else "N/A"
            self.table_scans.setItem(row, 3, QTableWidgetItem(created_str))

        # Update Recent Reports Table
        recent_reports = stats.get("recent_reports", [])
        self.table_reports.setRowCount(0)
        for r in recent_reports:
            row = self.table_reports.rowCount()
            self.table_reports.insertRow(row)
            self.table_reports.setItem(row, 0, QTableWidgetItem(r["file_name"]))
            self.table_reports.setItem(row, 1, QTableWidgetItem(r["file_type"]))
            created_str = r["created_at"].strftime("%Y-%m-%d %H:%M") if r["created_at"] else "N/A"
            self.table_reports.setItem(row, 2, QTableWidgetItem(created_str))

        # Update PyQtGraph charts
        self.update_charts()

    def update_charts(self):
        """Renders analytics graphs inside PyQtGraph views."""
        charts_data = SecureScanRepository.get_charts_data()
        if not charts_data:
            return

        # 1. Vulnerability distribution bar chart
        self.vuln_plot.clear()
        vulns = charts_data.get("vuln_distribution", {})
        categories = ["Critical", "High", "Medium", "Low", "Info"]
        values = [vulns.get(c, 0) for c in categories]
        
        # Map values to positions
        x = list(range(len(categories)))
        
        # Color palettes matching theme
        # Critical=Red, High=Orange, Medium=Blue, Low=Green, Info=Gray
        colors_map = [
            (239, 68, 68),   # Critical
            (245, 158, 11),  # High
            (59, 130, 246),  # Medium
            (16, 185, 129),  # Low
            (156, 163, 175)  # Info
        ]
        
        # Add bar items
        for i, val in enumerate(values):
            bg_bar = pg.BarGraphItem(x=[i], height=[val], width=0.6, brush=pg.mkBrush(*colors_map[i]), pen=pg.mkPen('w', width=0.5))
            self.vuln_plot.addItem(bg_bar)

        # Set X Axis Labels
        ax = self.vuln_plot.getAxis('bottom')
        ax.setTicks([[(i, cat) for i, cat in enumerate(categories)]])

        # 2. Timeline Line Chart
        self.timeline_plot.clear()
        timeline = charts_data.get("timeline", {})
        if timeline:
            dates = list(timeline.keys())
            scan_counts = list(timeline.values())
            
            x_time = list(range(len(dates)))
            # Draw line plot
            self.timeline_plot.plot(
                x_time, scan_counts, 
                pen=pg.mkPen('#00E5FF', width=3), 
                symbol='o', symbolSize=8, 
                symbolBrush='#0B1120', symbolPen='#00E5FF'
            )
            
            # Label axes
            ax_t = self.timeline_plot.getAxis('bottom')
            ax_t.setTicks([[(i, dt) for i, dt in enumerate(dates)]])
