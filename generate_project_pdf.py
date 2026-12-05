import os
from pathlib import Path
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically calculate and draw page numbers, header, and footer."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        
        # Header (pages after title/first page)
        if self._pageNumber > 1:
            self.drawString(54, 750, "SECURESCAN PRO — COMPREHENSIVE PROJECT DOCUMENTATION")
            self.drawRightString(558, 750, "MCA FINAL YEAR PROJECT")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(54, 742, 558, 742)
        
        # Footer on all pages
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 45, 558, 45)
        
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748B"))
        self.drawString(54, 32, "SecureScan Pro Assessment System • Confidential & Academic Project Reference")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 32, page_text)
        
        self.restoreState()

def build_pdf():
    output_path = r"D:\mca project\New folder\nikto + namp\SecureScan_Pro_Comprehensive_Project_Documentation.pdf"
    
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    c_primary = colors.HexColor("#0B1120")
    c_secondary = colors.HexColor("#1E293B")
    c_accent = colors.HexColor("#0284C7")
    c_dark = colors.HexColor("#0F172A")
    c_light_bg = colors.HexColor("#F8FAFC")
    c_border = colors.HexColor("#CBD5E1")
    c_crit = colors.HexColor("#EF4444")
    c_high = colors.HexColor("#F59E0B")
    c_med = colors.HexColor("#3B82F6")
    c_low = colors.HexColor("#10B981")

    # Typography Styles
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'],
        fontName='Helvetica-Bold', fontSize=22, leading=26,
        textColor=c_primary, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSub', parent=styles['Normal'],
        fontName='Helvetica-Oblique', fontSize=11, leading=15,
        textColor=colors.HexColor("#475569"), spaceAfter=12
    )
    h1_style = ParagraphStyle(
        'SecH1', parent=styles['Heading2'],
        fontName='Helvetica-Bold', fontSize=13, leading=17,
        textColor=c_dark, spaceBefore=14, spaceAfter=6, keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'SecH2', parent=styles['Heading3'],
        fontName='Helvetica-Bold', fontSize=10.5, leading=14,
        textColor=c_accent, spaceBefore=8, spaceAfter=4, keepWithNext=True
    )
    body_style = ParagraphStyle(
        'BodyDark', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=colors.HexColor("#334155"), spaceAfter=5
    )
    bullet_style = ParagraphStyle(
        'BulletText', parent=body_style,
        leftIndent=12, firstLineIndent=-8, spaceAfter=3
    )
    code_style = ParagraphStyle(
        'CodeBlock', parent=styles['Code'],
        fontName='Courier', fontSize=7.5, leading=10,
        textColor=colors.HexColor("#0F172A")
    )
    callout_style = ParagraphStyle(
        'Callout', parent=body_style,
        fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=colors.HexColor("#1E293B"),
        backColor=colors.HexColor("#F0FDFA"),
        borderColor=colors.HexColor("#0D9488"),
        borderWidth=0.5, borderPadding=6, spaceBefore=4, spaceAfter=8
    )

    cell_text = ParagraphStyle(
        'Cell', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8, leading=10.5,
        textColor=colors.HexColor("#334155")
    )
    cell_bold = ParagraphStyle(
        'CellB', parent=cell_text,
        fontName='Helvetica-Bold', textColor=c_dark
    )
    cell_header = ParagraphStyle(
        'CellH', parent=cell_text,
        fontName='Helvetica-Bold', fontSize=8.5, leading=11,
        textColor=colors.white
    )

    story = []

    # ==========================================
    # HEADER / TITLE BLOCK
    # ==========================================
    story.append(Paragraph("SECURESCAN PRO", title_style))
    story.append(Paragraph("Enterprise Desktop Vulnerability Assessment & Security Management System", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=c_accent, spaceBefore=0, spaceAfter=10))

    meta_info = [
        [Paragraph("<b>Project Title:</b>", cell_bold), Paragraph("SecureScan Pro — Vulnerability Scanner & Assessment System", cell_text),
         Paragraph("<b>Academic Scope:</b>", cell_bold), Paragraph("MCA Final Year Project", cell_text)],
        [Paragraph("<b>Platform:</b>", cell_bold), Paragraph("Cross-Platform Desktop (Windows / Linux)", cell_text),
         Paragraph("<b>Core Stack:</b>", cell_bold), Paragraph("Python 3, PySide6, Nmap, SQLite, SQLAlchemy", cell_text)],
        [Paragraph("<b>Documentation Version:</b>", cell_bold), Paragraph("1.0.0 (Comprehensive Technical Specification)", cell_text),
         Paragraph("<b>Date Generated:</b>", cell_bold), Paragraph(datetime.now().strftime("%Y-%m-%d"), cell_text)]
    ]
    t_top = Table(meta_info, colWidths=[100, 150, 100, 150])
    t_top.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_light_bg),
        ('PADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_top)
    story.append(Spacer(1, 10))

    # ==========================================
    # 1. EXECUTIVE SUMMARY & OBJECTIVES
    # ==========================================
    story.append(Paragraph("1. Executive Summary & Project Purpose", h1_style))
    story.append(Paragraph(
        "<b>SecureScan Pro</b> is an enterprise-grade desktop security assessment and vulnerability management system. "
        "It provides cybersecurity professionals, network administrators, and security auditors with an automated, non-disruptive "
        "solution to map active networks, discover open ports, fingerprint operating systems, inspect service banners, "
        "correlate findings against CVSS vulnerability signatures, and compute authoritative host risk scores.",
        body_style
    ))
    story.append(Paragraph(
        "Unlike raw command-line tools that output unformatted console text, SecureScan Pro encapsulates the entire assessment lifecycle "
        "into a structured application with <b>Project Scopes</b>, <b>Persistent Database Audits</b>, <b>Multi-Tier Identity Resolution</b>, "
        "and <b>Cryptographically Signed Multi-Format Reports (PDF, Excel, HTML)</b>.",
        body_style
    ))
    story.append(Spacer(1, 8))

    # ==========================================
    # 2. SYSTEM ARCHITECTURE & DATA FLOW
    # ==========================================
    story.append(Paragraph("2. System Architecture & Workflow Pipeline", h1_style))
    story.append(Paragraph(
        "The system follows a modular 4-layer architecture separating GUI presentation, background scanning workers, "
        "persistence storage, and analysis engines:",
        body_style
    ))
    
    arch_steps = [
        [Paragraph("<b>Layer 1: Presentation (GUI)</b>", cell_bold), Paragraph("Built with <b>PySide6 (Qt6)</b> utilizing custom dark QSS themes, responsive QSplitters, and real-time GPU-accelerated PyQtGraph charts.", cell_text)],
        [Paragraph("<b>Layer 2: Scanner & Worker Engine</b>", cell_bold), Paragraph("Multithreaded <b>QThread background worker</b> orchestrating Nmap processes, parsing raw XML streams, and executing socket queries without UI lag.", cell_text)],
        [Paragraph("<b>Layer 3: Identity & OS Resolver</b>", cell_bold), Paragraph("4-Tier identity resolver (DNS + NetBIOS UDP 137 + mDNS + MAC Vendor OUI) + Multi-signal OS fingerprinting (Banners, TTL, and TCP heuristics).", cell_text)],
        [Paragraph("<b>Layer 4: Analysis & Persistence</b>", cell_bold), Paragraph("<b>SQLAlchemy ORM + SQLite (WAL Mode)</b> storing scans, hosts, ports, and services. Rule-based CVSS analyzer calculates risk scores (0.0–10.0).", cell_text)],
        [Paragraph("<b>Layer 5: Multi-Format Reporting</b>", cell_bold), Paragraph("Generates printable vector PDFs (ReportLab), multi-sheet spreadsheets (openpyxl), and standalone HTML reports signed with SHA-256 hashes.", cell_text)]
    ]
    t_arch = Table(arch_steps, colWidths=[160, 340])
    t_arch.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_light_bg),
        ('PADDING', (0,0), (-1,-1), 4.5),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_arch)
    story.append(Spacer(1, 10))

    # ==========================================
    # 3. TECHNOLOGIES & WHY WE CHOSE THEM
    # ==========================================
    story.append(Paragraph("3. Technologies & Languages (Why Chosen vs Alternatives)", h1_style))
    
    tech_table = [
        [Paragraph("Technology", cell_header), Paragraph("Alternative Considered", cell_header), Paragraph("Why Chosen for SecureScan Pro", cell_header)],
        [Paragraph("<b>Python 3</b>", cell_bold), Paragraph("C++, Java, Go", cell_text), Paragraph("Rich security libraries, native socket networking, rapid GUI bindings, and cross-platform reliability.", cell_text)],
        [Paragraph("<b>PySide6 (Qt6)</b>", cell_bold), Paragraph("Tkinter, Electron, JavaFX", cell_text), Paragraph("Native Qt performance, modern dark stylesheets, robust QThread signal system, using only ~80MB RAM vs Electron's 800MB+.", cell_text)],
        [Paragraph("<b>SQLite + SQLAlchemy</b>", cell_bold), Paragraph("MySQL, MongoDB, Raw SQL", cell_text), Paragraph("Zero-configuration embedded database; Write-Ahead Logging (WAL) enables concurrent UI and scanner writes without database locks.", cell_text)],
        [Paragraph("<b>ReportLab</b>", cell_bold), Paragraph("WeasyPrint, pdfkit, wkhtmltopdf", cell_text), Paragraph("100% pure Python vector PDF engine; does not require installing external browser binaries or WebKit runtimes.", cell_text)],
        [Paragraph("<b>openpyxl</b>", cell_bold), Paragraph("csv module, pandas", cell_text), Paragraph("Enables multi-sheet Excel generation with cell coloring, custom column widths, borders, and severity highlights.", cell_text)],
        [Paragraph("<b>PyQtGraph</b>", cell_bold), Paragraph("Matplotlib, Seaborn", cell_text), Paragraph("GPU-accelerated fast chart rendering built directly for Qt, updating live graphs with zero interface lag.", cell_text)],
        [Paragraph("<b>psutil</b>", cell_bold), Paragraph("os.system, WMI queries", cell_text), Paragraph("Lightweight, cross-platform hardware metrics provider for CPU, RAM, and disk utilization.", cell_text)]
    ]
    t_tech = Table(tech_table, colWidths=[110, 120, 270])
    t_tech.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_dark),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    for i in range(1, len(tech_table)):
        t_tech.setStyle(TableStyle([('BACKGROUND', (0, i), (-1, i), c_light_bg if i % 2 == 0 else colors.white)]))
    story.append(t_tech)
    story.append(Spacer(1, 10))

    # ==========================================
    # 4. ALL 8 SCAN TYPES IN DETAIL
    # ==========================================
    story.append(PageBreak())
    story.append(Paragraph("4. Scanning Profiles & Execution Parameters", h1_style))
    story.append(Paragraph(
        "SecureScan Pro provides 8 specialized scanning profiles engineered for specific assessment objectives:",
        body_style
    ))

    scan_data = [
        [Paragraph("Scan Profile", cell_header), Paragraph("Command Arguments", cell_header), Paragraph("Port Scope & Speed", cell_header), Paragraph("Primary Objective & Discovered Data", cell_header)],
        [Paragraph("<b>Quick Scan</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -F -sV --version-light</font>", cell_text), Paragraph("Top 100 fast ports<br/>⚡ ~15 seconds", cell_text), Paragraph("Fast asset discovery; maps online hosts, top ports, OS family, and lightweight service banners.", cell_text)],
        [Paragraph("<b>Full Scan</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -p- -sV</font>", cell_text), Paragraph("All 65,535 ports<br/>⏳ 5–15 minutes", cell_text), Paragraph("Exhaustive audit; uncovers hidden backdoors, alternate web ports (8080, 8443, 9000), and full service versions.", cell_text)],
        [Paragraph("<b>Stealth Scan</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -sS -Pn</font>", cell_text), Paragraph("Top 100 ports<br/>⚡ ~15 seconds", cell_text), Paragraph("TCP SYN half-open scan; probes firewalled targets without completing 3-way handshake and skips ping blocks.", cell_text)],
        [Paragraph("<b>Version Detection</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -sV --version-intensity 5</font>", cell_text), Paragraph("Top 100 ports<br/>⏱️ ~45 seconds", cell_text), Paragraph("Deep protocol interrogation; forces services to disclose exact version numbers and CPE strings for CVE lookup.", cell_text)],
        [Paragraph("<b>OS Detection</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -O --osscan-guess -sV --version-light</font>", cell_text), Paragraph("Top 100 ports<br/>⏱️ ~30 seconds", cell_text), Paragraph("Active TCP/IP stack fingerprinting; detects Windows/Linux/Darwin OS family and exact kernel version accuracy.", cell_text)],
        [Paragraph("<b>Aggressive Scan</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -A</font>", cell_text), Paragraph("Top 100 ports<br/>⏳ 2–4 minutes", cell_text), Paragraph("All-in-one audit; combines OS detection, version detection, NSE default scripts, and network traceroute.", cell_text)],
        [Paragraph("<b>UDP Scan</b>", cell_bold), Paragraph("<font name='Courier'>-T4 -sU -sV --version-light -F</font>", cell_text), Paragraph("Top 100 UDP ports<br/>⏱️ ~60 seconds", cell_text), Paragraph("Audits connectionless UDP services: DNS (53), DHCP (67/68), NTP (123), NetBIOS (137), SNMP (161), mDNS (5353).", cell_text)],
        [Paragraph("<b>Custom Scan</b>", cell_bold), Paragraph("User-defined parameters", cell_text), Paragraph("User-configured<br/>Variable", cell_text), Paragraph("Allows advanced security analysts to input custom Nmap scripts, timing templates, and port arguments.", cell_text)]
    ]
    t_scan = Table(scan_data, colWidths=[85, 140, 95, 180])
    t_scan.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_dark),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    for i in range(1, len(scan_data)):
        t_scan.setStyle(TableStyle([('BACKGROUND', (0, i), (-1, i), c_light_bg if i % 2 == 0 else colors.white)]))
    story.append(t_scan)
    story.append(Spacer(1, 10))

    # ==========================================
    # 5. 4-TIER HOST IDENTITY & OS RESOLUTION
    # ==========================================
    story.append(Paragraph("5. 4-Tier Identity & Multi-Signal OS Resolution Engine", h1_style))
    story.append(Paragraph(
        "To eliminate uninformative <b>N/A</b> and <b>Unknown</b> entries common in standard scanners, SecureScan Pro implements "
        "a multi-protocol discovery engine:",
        body_style
    ))
    
    id_steps = [
        [Paragraph("<b>Tier 1: Reverse DNS Lookup</b>", cell_bold), Paragraph("Queries standard PTR records via socket resolution. Resolves corporate domain names and configured DNS PTR mappings.", cell_text)],
        [Paragraph("<b>Tier 2: NetBIOS / NBNS (UDP 137)</b>", cell_bold), Paragraph("Sends native Node Status requests to UDP 137 / Windows <font name='Courier'>nbtstat</font> querying NetBIOS tables to extract exact Windows PC & workstation names.", cell_text)],
        [Paragraph("<b>Tier 3: mDNS / Bonjour Probing</b>", cell_bold), Paragraph("Listens on UDP 5353 for Multicast DNS broadcasts, discovering Apple (.local), Linux, Raspberry Pi, and printer names.", cell_text)],
        [Paragraph("<b>Tier 4: MAC OUI Normalization</b>", cell_bold), Paragraph("Translates IEEE hardware MAC addresses into clean consumer identities (e.g. <i>Apple Device, Samsung Device, TP-Link Device, Intel System</i>).", cell_text)]
    ]
    t_id = Table(id_steps, colWidths=[150, 350])
    t_id.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), c_light_bg),
        ('PADDING', (0,0), (-1,-1), 4.5),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_id)
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Multi-Signal OS Detection Pipeline:</b>", h2_style))
    story.append(Paragraph(
        "1. <b>Nmap OS Matches</b>: Uses active TCP/IP stack fingerprinting if confidence $\\ge 40\\%$.<br/>"
        "2. <b>Service Banner Intelligence</b>: Inspects SSH and HTTP headers for exact Linux distros (Ubuntu, Debian, CentOS, Raspberry Pi OS) or Microsoft IIS.<br/>"
        "3. <b>Packet TTL Correlation</b>: TTL $\\le 64$ (Linux/Unix/Apple/Android), TTL $\\le 128$ (Microsoft Windows), TTL $255$ (Network Routers/Cisco).<br/>"
        "4. <b>Port Signature Heuristics</b>: Ports 135/445/3389 (Windows), Port 22 (Linux/Unix), Port 53/80 on gateway IP (Router OS).",
        body_style
    ))
    story.append(Spacer(1, 8))

    # ==========================================
    # 6. SCORING & CVSS RISK FORMULA
    # ==========================================
    story.append(PageBreak())
    story.append(Paragraph("6. Vulnerability Assessment & Host Risk Scoring Formula", h1_style))
    story.append(Paragraph(
        "SecureScan Pro employs a 2-tier mathematical scoring system that maps individual vulnerability severities into a unified "
        "<b>Host Risk Score (0.0 to 10.0)</b>:",
        body_style
    ))

    # Vulnerability Table
    vuln_table = [
        [Paragraph("Severity Level", cell_header), Paragraph("Base CVSS Score", cell_header), Paragraph("Identified Protocol / Vulnerability Signatures", cell_header)],
        [Paragraph("<font color='#EF4444'><b>Critical</b></font>", cell_bold), Paragraph("<b>9.5 – 10.0</b>", cell_text), Paragraph("Cleartext Telnet (Port 23), End-of-Life OS (Windows 7 / XP / Server 2003).", cell_text)],
        [Paragraph("<font color='#F59E0B'><b>High</b></font>", cell_bold), Paragraph("<b>7.5 – 8.0</b>", cell_text), Paragraph("Cleartext FTP (21), Plain POP3 (110), SMB (445), MSSQL (1433), MySQL (3306), RDP (3389), Outdated Linux Kernel.", cell_text)],
        [Paragraph("<font color='#3B82F6'><b>Medium</b></font>", cell_bold), Paragraph("<b>5.5</b>", cell_text), Paragraph("SSH (22) default configs, MS-RPC (135), Proxy servers (8080), Deprecated software components.", cell_text)],
        [Paragraph("<font color='#10B981'><b>Low</b></font>", cell_bold), Paragraph("<b>2.5</b>", cell_text), Paragraph("Unencrypted HTTP (80) without HTTPS enforcement, SMTP (25), DNS (53).", cell_text)],
        [Paragraph("<font color='#9CA3AF'><b>Informational</b></font>", cell_bold), Paragraph("<b>0.0</b>", cell_text), Paragraph("Encrypted HTTPS (443), closed ports, standard banners.", cell_text)]
    ]
    t_v = Table(vuln_table, colWidths=[100, 90, 310])
    t_v.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_dark),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    for i in range(1, len(vuln_table)):
        t_v.setStyle(TableStyle([('BACKGROUND', (0, i), (-1, i), c_light_bg if i % 2 == 0 else colors.white)]))
    story.append(t_v)
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Host Risk Score Calculation Formula:</b>", h2_style))
    story.append(Paragraph(
        "The overall Host Risk Score uses a progressive tiered threshold model implemented in <font name='Courier'>calculate_risk_score()</font>:",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Critical Tier (if Critical Count &gt; 0)</b>: <font name='Courier'>Score = min(10.0, 8.5 + (Critical_Count × 0.3))</font><br/>"
        "• <b>High Tier (if High Count &gt; 0)</b>: <font name='Courier'>Score = min(10.0, 6.5 + (High_Count × 0.3))</font><br/>"
        "• <b>Medium Tier (if Medium Count &gt; 0)</b>: <font name='Courier'>Score = min(10.0, 4.0 + (Medium_Count × 0.3))</font><br/>"
        "• <b>Low Tier (if Low Count &gt; 0)</b>: <font name='Courier'>Score = min(10.0, 1.5 + (Low_Count × 0.2))</font><br/>"
        "• <b>Clean / Informational</b>: <font name='Courier'>Score = 0.5 (or 0.0 if clean)</font>",
        callout_style
    ))
    story.append(Spacer(1, 8))

    # ==========================================
    # 7. COMPARISON WITH NMAP & ZENMAP
    # ==========================================
    story.append(Paragraph("7. Comparison Matrix: SecureScan Pro vs Nmap vs Zenmap", h1_style))
    
    comp_data = [
        [Paragraph("Feature / Capability", cell_header), Paragraph("Raw Nmap CLI", cell_header), Paragraph("Zenmap (Legacy GUI)", cell_header), Paragraph("SecureScan Pro", cell_header)],
        [Paragraph("<b>User Interface</b>", cell_bold), Paragraph("Terminal / Console text", cell_text), Paragraph("Outdated GTK (Python 2)", cell_text), Paragraph("<b>Modern Glassmorphic Dark UI (PySide6)</b>", cell_text)],
        [Paragraph("<b>Vulnerability Scoring</b>", cell_bold), Paragraph("None", cell_text), Paragraph("None", cell_text), Paragraph("<b>Automated 0.0–10.0 Risk Scoring + CVSS</b>", cell_text)],
        [Paragraph("<b>Identity Resolution</b>", cell_bold), Paragraph("Reverse DNS only", cell_text), Paragraph("Reverse DNS only", cell_text), Paragraph("<b>4-Tier (DNS + NetBIOS + mDNS + MAC)</b>", cell_text)],
        [Paragraph("<b>Export Reports</b>", cell_bold), Paragraph("XML, Grepable text", cell_text), Paragraph("XML, TXT", cell_text), Paragraph("<b>PDF, Multi-Sheet Excel, Dark HTML</b>", cell_text)],
        [Paragraph("<b>Digital Signatures</b>", cell_bold), Paragraph("None", cell_text), Paragraph("None", cell_text), Paragraph("<b>SHA-256 Cryptographic Tamper-Proofing</b>", cell_text)],
        [Paragraph("<b>Database & History</b>", cell_bold), Paragraph("None (File only)", cell_text), Paragraph("None", cell_text), Paragraph("<b>Indexed SQLite (WAL) + Scope Manager</b>", cell_text)],
        [Paragraph("<b>Live Analytics</b>", cell_bold), Paragraph("None", cell_text), Paragraph("Basic topology graph", cell_text), Paragraph("<b>Interactive Real-Time PyQtGraph Charts</b>", cell_text)]
    ]
    t_comp = Table(comp_data, colWidths=[120, 105, 115, 160])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), c_dark),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('PADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, c_border),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    for i in range(1, len(comp_data)):
        t_comp.setStyle(TableStyle([('BACKGROUND', (0, i), (-1, i), c_light_bg if i % 2 == 0 else colors.white)]))
    story.append(t_comp)
    story.append(Spacer(1, 10))

    # ==========================================
    # 8. USE CASES & REAL-WORLD APPLICATIONS
    # ==========================================
    story.append(Paragraph("8. Real-World Applications & Use Cases", h1_style))
    story.append(Paragraph(
        "• <b>Enterprise Security Auditing</b>: IT security teams perform automated monthly subnet audits and generate signed executive PDF reports for management and compliance (ISO 27001, SOC2, PCI-DSS).<br/>"
        "• <b>Network Perimeter Hardening</b>: Identifies dangerous services exposed to internal or external perimeters (cleartext Telnet, unencrypted FTP, unauthenticated SMB).<br/>"
        "• <b>Rogue IoT & Asset Discovery</b>: Automatically classifies smart TVs, mobile phones, Raspberry Pis, and unauthorized wireless routers using MAC vendor identification.<br/>"
        "• <b>Academic Cybersecurity Labs</b>: Demonstrates network socket programming, multi-threaded GUI development, relational database modeling, and automated risk scoring algorithms.",
        body_style
    ))
    story.append(Spacer(1, 15))

    # Sign-off block
    story.append(Paragraph("<b>System Validation & Author Verification</b>", h2_style))
    story.append(Paragraph(
        "This project documentation accurately specifies the architecture, algorithmic formulas, and operational capabilities "
        "of the <b>SecureScan Pro Enterprise Vulnerability Assessment System</b>.",
        body_style
    ))

    # Build PDF
    doc.build(story, canvasmaker=NumberedCanvas)
    return output_path

if __name__ == "__main__":
    path = build_pdf()
    print(f"Comprehensive Documentation PDF successfully generated at: {path}")
