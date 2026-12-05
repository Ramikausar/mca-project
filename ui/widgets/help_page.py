from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QScrollArea
from PySide6.QtCore import Qt
from core.helpers import create_card_title

class HelpPage(QWidget):
    """Help/User Guide page outlining scan types, CVSS values, input validation configurations, and tool usage."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Base layout with scrollability
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background-color: transparent; border: none;")

        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background-color: transparent;")
        scroll_vbox = QVBoxLayout(scroll_widget)
        scroll_vbox.setContentsMargins(20, 20, 20, 20)
        scroll_vbox.setSpacing(20)

        # Help Card 1: Nmap Scanning
        card_nmap = QFrame()
        card_nmap.setProperty("class", "CardFrame")
        nmap_vbox = QVBoxLayout(card_nmap)
        nmap_vbox.setContentsMargins(20, 20, 20, 20)
        nmap_vbox.addWidget(create_card_title("Nmap Scan Configuration Guide", card_nmap))
        
        nmap_text = (
            "Network scans allow you to map network interfaces, open ports, and active services. Below are the supported options:<br><br>"
            "<b>Quick Scan:</b> Checks top 100 common ports quickly using default arguments. Good for rapid discovery.<br>"
            "<b>Full Scan:</b> Probes all 65,535 TCP ports. Very comprehensive, but takes longer depending on network latency.<br>"
            "<b>Stealth Scan (SYN):</b> Sends half-open SYN packets to identify port status without completing TCP handshakes, reducing detection by basic firewalls. (Requires administrative rights).<br>"
            "<b>OS Detection:</b> Attempts to map TCP/IP stack signatures to operating systems (e.g. Linux Kernels, Windows versions).<br>"
            "<b>Aggressive Scan:</b> Combines OS detection, version scanning, script engine runs, and traceroutes.<br><br>"
            "<i>Note: Target IP forms can be CIDR notation (e.g. 192.168.1.0/24) or range notation (e.g. 10.0.0.1-50) for subnet checks.</i>"
        )
        n_lbl = QLabel(nmap_text)
        n_lbl.setWordWrap(True)
        n_lbl.setStyleSheet("font-size: 13px; line-height: 1.6; color: #9CA3AF;")
        nmap_vbox.addWidget(n_lbl)
        scroll_vbox.addWidget(card_nmap)


        # Help Card 3: Vulnerability Analysis & Risk Scores
        card_score = QFrame()
        card_score.setProperty("class", "CardFrame")
        score_vbox = QVBoxLayout(card_score)
        score_vbox.setContentsMargins(20, 20, 20, 20)
        score_vbox.addWidget(create_card_title("Vulnerability Risk Classification & Scores", card_score))
        
        score_text = (
            "SecureScan Pro assigns CVSS-based severity labels to discovered security issues:<br><br>"
            "🔴 <b>Critical Severity (9.0 - 10.0):</b> Insecure Telnet open, end-of-life OS systems. Immediate actions needed.<br>"
            "🟠 <b>High Severity (7.0 - 8.9):</b> SMB port open, unauthenticated FTP service, outdated critical service layers. High risk of exploitation.<br>"
            "🟡 <b>Medium Severity (4.0 - 6.9):</b> SSH port exposed, outdated general services. Require config auditing.<br>"
            "🟢 <b>Low Severity (0.1 - 3.9):</b> Missing HTTP security headers, SMTP mail relays.<br>"
            "⚪ <b>Informational (0.0):</b> Active open port or service detected. Normal networking status.<br><br>"
            "<b>Risk Score:</b> Host risk scores are calculated based on the accumulation of severities of vulnerabilities identified on that node."
        )
        s_lbl = QLabel(score_text)
        s_lbl.setWordWrap(True)
        s_lbl.setStyleSheet("font-size: 13px; line-height: 1.6; color: #9CA3AF;")
        score_vbox.addWidget(s_lbl)
        scroll_vbox.addWidget(card_score)

        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)
