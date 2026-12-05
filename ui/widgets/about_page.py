from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel
from PySide6.QtCore import Qt
from core.constants import APP_NAME, APP_VERSION, APP_DESCRIPTION, DEVELOPER

class AboutPage(QWidget):
    """About page displaying final year project details, architecture metadata, and developer information."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # About Card
        card = QFrame()
        card.setProperty("class", "CardFrame")
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(30, 30, 30, 30)
        vbox.setSpacing(15)

        title_lbl = QLabel(f"🛡️ {APP_NAME} v{APP_VERSION}")
        title_lbl.setStyleSheet("font-size: 26px; font-weight: bold; color: #00E5FF;")
        vbox.addWidget(title_lbl)

        desc_lbl = QLabel(APP_DESCRIPTION)
        desc_lbl.setStyleSheet("font-size: 14px; color: #F9FAFB;")
        vbox.addWidget(desc_lbl)

        # Separator line
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #1F2937;")
        vbox.addWidget(line)

        # Project Details
        proj_info = (
            "<b>Final Year MCA Project</b><br><br>"
            "<b>Key Integrations:</b><br>"
            "• Network Discovery Engine: <code>nmap</code>, <code>python-nmap</code><br>"
            "• Structured Database: SQLAlchemy ORM / SQLite database engine<br>"
            "• Plotting & Charts: <code>pyqtgraph</code> data visualizer<br>"
            "• Compliance Reporting: PDF (ReportLab), Excel (openpyxl), HTML (Jinja2)<br>"
            "• Layout Shell & Styling: PySide6 (Qt for Python) with Dark Glassmorphism CSS<br><br>"
            "<b>Academic Context:</b><br>"
            "This application represents a comprehensive solution designed to audit, catalog, and report "
            "vulnerabilities across servers and clients locally or in enterprise network nodes. The solution uses Clean Architecture "
            "standards to maintain separation of concerns between core scanning utilities, models, and UI panels."
        )
        
        info_lbl = QLabel(proj_info)
        info_lbl.setWordWrap(True)
        info_lbl.setStyleSheet("font-size: 13px; line-height: 1.6; color: #9CA3AF;")
        vbox.addWidget(info_lbl)

        # Footer
        footer_lbl = QLabel("Developed for final academic evaluation. All rights reserved.")
        footer_lbl.setStyleSheet("font-size: 11px; italic: true; color: #6B7280;")
        vbox.addWidget(footer_lbl, alignment=Qt.AlignCenter)

        layout.addWidget(card)
        layout.addStretch()
