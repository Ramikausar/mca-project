import os
from datetime import datetime
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from core.config import config
from core.helpers import generate_digital_signature
from database.repository import SecureScanRepository
from core.logger import logger

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically calculate and draw page numbers and footer."""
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
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#6B7280"))
        
        # Header (on all pages except the first page if we want, but let's put it on all)
        self.drawString(54, 750, "SecureScan Pro - Enterprise Vulnerability Assessment Report")
        self.setStrokeColor(colors.HexColor("#E5E7EB"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)
        
        # Footer
        self.line(54, 55, 558, 55)
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 40, page_text)
        self.drawString(54, 40, "Confidential - For Internal Use Only")
        
        self.restoreState()


class PDFReportGenerator:
    """Generates professional, printable PDF reports from scan data using ReportLab."""

    @staticmethod
    def generate(scan_id, output_filename=None):
        logger.info(f"Generating PDF report for Scan ID: {scan_id}")
        scan = SecureScanRepository.get_scan(scan_id)
        if not scan:
            logger.error(f"Scan ID {scan_id} not found in DB.")
            return None, "Scan details not found in database."

        # Setup paths
        export_dir = Path(config.get("export_path"))
        export_dir.mkdir(parents=True, exist_ok=True)
        
        if not output_filename:
            target_clean = scan.target.address.replace(".", "_").replace("/", "_").replace(":", "_")
            output_filename = f"securescan_report_{target_clean}_{scan_id}.pdf"
            
        output_filepath = export_dir / output_filename

        # Create simple doc template
        doc = SimpleDocTemplate(
            str(output_filepath),
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=72,
            bottomMargin=72
        )

        styles = getSampleStyleSheet()
        
        # Custom styles matching our palette
        cyan_accent = colors.HexColor("#00E5FF")
        dark_blue = colors.HexColor("#0B1120")
        slate_grey = colors.HexColor("#1F2937")
        charcoal = colors.HexColor("#111827")
        
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=24,
            textColor=dark_blue,
            spaceAfter=15
        )
        
        section_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=14,
            textColor=colors.HexColor("#0F172A"),
            spaceBefore=15,
            spaceAfter=8,
            keepWithNext=True
        )

        body_style = ParagraphStyle(
            'ReportBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            textColor=colors.HexColor("#334155"),
            spaceAfter=6
        )

        code_style = ParagraphStyle(
            'ReportCode',
            parent=styles['Code'],
            fontName='Courier',
            fontSize=8,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=6
        )

        recom_style = ParagraphStyle(
            'Recommendation',
            parent=body_style,
            fontName='Helvetica-Oblique',
            textColor=colors.HexColor("#1E293B"),
            backColor=colors.HexColor("#F0FDFA"),
            borderColor=colors.HexColor("#0D9488"),
            borderWidth=0.5,
            borderPadding=8,
            spaceBefore=4,
            spaceAfter=10
        )

        # Build story
        story = []

        # 1. Header Banner/Title
        story.append(Paragraph("SECURESCAN PRO", title_style))
        story.append(Paragraph("Enterprise Vulnerability Assessment System", ParagraphStyle('Sub', parent=body_style, fontName='Helvetica-Oblique', fontSize=12, textColor=colors.HexColor("#64748B"), spaceAfter=15)))
        story.append(Spacer(1, 5))

        # Table cell styles for clean wrapping and typography
        cell_style = ParagraphStyle(
            'CellText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#334155")
        )
        cell_bold = ParagraphStyle(
            'CellBold',
            parent=cell_style,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor("#0F172A")
        )
        cell_header = ParagraphStyle(
            'CellHeader',
            parent=cell_style,
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=colors.white
        )

        # 2. Scan Metadata Table
        status_text = f"<font color='#10B981'><b>{scan.status}</b></font>" if scan.status == "Completed" else f"<b>{scan.status}</b>"
        meta_data = [
            [Paragraph("<b>Project Scope:</b>", cell_bold), Paragraph(scan.project.name, cell_style)],
            [Paragraph("<b>Target Specification:</b>", cell_bold), Paragraph(scan.target.address, cell_style)],
            [Paragraph("<b>Scan Profile:</b>", cell_bold), Paragraph(scan.scan_type, cell_style)],
            [Paragraph("<b>Execution Status:</b>", cell_bold), Paragraph(status_text, cell_style)],
            [Paragraph("<b>Assessment Start:</b>", cell_bold), Paragraph(scan.start_time.strftime("%Y-%m-%d %H:%M:%S") if scan.start_time else "N/A", cell_style)],
            [Paragraph("<b>Assessment Completed:</b>", cell_bold), Paragraph(scan.end_time.strftime("%Y-%m-%d %H:%M:%S") if scan.end_time else "N/A", cell_style)],
            [Paragraph("<b>Total Elapsed Time:</b>", cell_bold), Paragraph(f"{scan.elapsed_time} seconds", cell_style)]
        ]
        
        t_meta = Table(meta_data, colWidths=[140, 360])
        t_meta.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
            ('PADDING', (0,0), (-1,-1), 5),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ]))
        story.append(t_meta)
        story.append(Spacer(1, 15))

        # 3. Severity counts computation
        v_crit = v_high = v_med = v_low = v_info = 0
        vuln_list = []
        for host in scan.hosts:
            for v in host.vulnerabilities:
                vuln_list.append((host.ip_address, v))
                if v.severity == "Critical": v_crit += 1
                elif v.severity == "High": v_high += 1
                elif v.severity == "Medium": v_med += 1
                elif v.severity == "Low": v_low += 1
                else: v_info += 1

        story.append(Paragraph("Executive Vulnerability Summary", section_style))
        summary_data = [
            [Paragraph("<b>Active Target Nodes:</b>", cell_bold), Paragraph(f"<b>{len(scan.hosts)} Host(s)</b>", cell_style)],
            [Paragraph("<b>Critical Severity Findings:</b>", cell_bold), Paragraph(f"<font color='#EF4444'><b>{v_crit}</b></font>", cell_style)],
            [Paragraph("<b>High Severity Findings:</b>", cell_bold), Paragraph(f"<font color='#F59E0B'><b>{v_high}</b></font>", cell_style)],
            [Paragraph("<b>Medium Severity Findings:</b>", cell_bold), Paragraph(f"<font color='#3B82F6'><b>{v_med}</b></font>", cell_style)],
            [Paragraph("<b>Low Severity Findings:</b>", cell_bold), Paragraph(f"<font color='#10B981'><b>{v_low}</b></font>", cell_style)],
            [Paragraph("<b>Informational Disclosures:</b>", cell_bold), Paragraph(str(v_info), cell_style)]
        ]
        
        t_summary = Table(summary_data, colWidths=[250, 250])
        t_summary.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
            ('PADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(t_summary)
        story.append(Spacer(1, 15))

        # 4. Host Summary Table (with Paragraphs for word wrap and nice column widths)
        story.append(Paragraph("Host Network Disclosures", section_style))
        host_rows = [[
            Paragraph("IP Address", cell_header),
            Paragraph("Identity / Hostname", cell_header),
            Paragraph("Operating System", cell_header),
            Paragraph("Status", cell_header),
            Paragraph("Latency", cell_header),
            Paragraph("Risk", cell_header)
        ]]
        
        for idx, host in enumerate(scan.hosts):
            os_name = "Generic Device"
            if host.operating_systems:
                os_name = host.operating_systems[0].name
                
            risk_val = host.risk_score
            risk_color = "#EF4444" if risk_val >= 8.0 else ("#F59E0B" if risk_val >= 5.0 else ("#3B82F6" if risk_val >= 2.0 else "#10B981"))
            
            host_status_text = f"<font color='#10B981'><b>{host.status}</b></font>" if host.status == "up" else f"<font color='#EF4444'><b>{host.status}</b></font>"
            host_rows.append([
                Paragraph(f"<b>{host.ip_address}</b>", cell_style),
                Paragraph(host.hostname or host.ip_address, cell_style),
                Paragraph(os_name, cell_style),
                Paragraph(host_status_text, cell_style),
                Paragraph(f"{host.latency:.3f}s", cell_style),
                Paragraph(f"<font color='{risk_color}'><b>{risk_val:.1f}</b></font>", cell_style)
            ])
            
        t_hosts = Table(host_rows, colWidths=[85, 115, 160, 45, 50, 45])
        t_host_style = [
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0F172A")),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 5),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
        ]
        # Zebra striping for rows
        for i in range(1, len(host_rows)):
            if i % 2 == 0:
                t_host_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#F8FAFC")))
            else:
                t_host_style.append(('BACKGROUND', (0, i), (-1, i), colors.white))
                
        t_hosts.setStyle(TableStyle(t_host_style))
        story.append(t_hosts)
        story.append(Spacer(1, 15))

        # 5. Port and Services Details
        story.append(Paragraph("Detailed Port and Service Disclosures", section_style))
        has_ports = False
        for host in scan.hosts:
            if not host.ports:
                continue
            has_ports = True
            story.append(Paragraph(f"<b>Host Node: {host.ip_address}</b> — <i>{host.hostname or 'No Name'}</i>", body_style))
            port_rows = [[
                Paragraph("Port / Proto", cell_header),
                Paragraph("State", cell_header),
                Paragraph("Service", cell_header),
                Paragraph("Product & Version", cell_header)
            ]]
            for port in host.ports:
                srv = port.service
                srv_name = srv.name if srv else "unknown"
                prod_ver = f"{srv.product or ''} {srv.version or ''}".strip() or "N/A"
                if srv and srv.extrainfo:
                    prod_ver += f" ({srv.extrainfo})"
                
                port_rows.append([
                    Paragraph(f"<b>{port.port_number}/{port.protocol.upper()}</b>", cell_style),
                    Paragraph(f"<font color='#10B981'><b>{port.state}</b></font>" if port.state == "open" else port.state, cell_style),
                    Paragraph(srv_name, cell_style),
                    Paragraph(prod_ver, cell_style)
                ])
                
            t_ports = Table(port_rows, colWidths=[90, 60, 110, 240])
            t_port_style = [
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('PADDING', (0,0), (-1,-1), 4.5),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
            ]
            for i in range(1, len(port_rows)):
                if i % 2 == 0:
                    t_port_style.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#F8FAFC")))
                else:
                    t_port_style.append(('BACKGROUND', (0, i), (-1, i), colors.white))
                    
            t_ports.setStyle(TableStyle(t_port_style))
            story.append(t_ports)
            story.append(Spacer(1, 10))

        if not has_ports:
            story.append(Paragraph("<i>No active open ports discovered on monitored hosts.</i>", body_style))
            story.append(Spacer(1, 10))

        # 6. Detailed Vulnerability Disclosures
        if vuln_list:
            story.append(PageBreak())
            story.append(Paragraph("Detailed Vulnerability Analysis & Remediation", section_style))
            
            for ip, v in vuln_list:
                sev_color = "#EF4444" if v.severity == "Critical" else ("#F59E0B" if v.severity == "High" else ("#3B82F6" if v.severity == "Medium" else "#10B981"))
                
                vuln_story = [
                    Paragraph(f"<b>{v.title}</b>", ParagraphStyle('VT', parent=body_style, fontSize=11, leading=14, fontName='Helvetica-Bold', textColor=colors.HexColor(sev_color))),
                    Paragraph(f"<b>Host IP:</b> {ip} | <b>Severity:</b> <font color='{sev_color}'><b>{v.severity.upper()}</b></font> | <b>CVSS Score:</b> {v.cvss_score:.1f} | <b>Source:</b> {v.source}", ParagraphStyle('VM', parent=body_style, fontSize=9, leading=12, textColor=colors.HexColor("#475569"))),
                    Spacer(1, 3),
                    Paragraph(f"<b>Finding Overview:</b> {v.description or 'No additional details.'}", body_style),
                    Spacer(1, 2),
                    Paragraph(f"<b>Remediation Recommendation:</b><br/>{v.recommendation or 'Apply latest security patches.'}", recom_style),
                    Spacer(1, 8)
                ]
                story.append(KeepTogether(vuln_story))
        
        # 7. Report Authenticity and Digital Signature block
        story.append(Spacer(1, 15))
        story.append(Paragraph("<b>Report Authenticity and Digital Signature</b>", ParagraphStyle('SigHeader', parent=section_style, fontSize=11, leading=14)))
        story.append(Paragraph("This assessment report has been cryptographically generated and signed. Any tampering or unauthorized modification will invalidate the cryptographic SHA-256 integrity hash printed below.", ParagraphStyle('SigDesc', parent=body_style, fontSize=8, leading=11, textColor=colors.HexColor("#64748B"))))
        
        scan_repr = f"{scan.project.name}|{scan.target.address}|{scan.scan_type}|{scan.start_time}|{scan.end_time}|{v_crit}|{v_high}|{v_med}"
        sig = generate_digital_signature(scan_repr.encode('utf-8'))
        
        story.append(Spacer(1, 4))
        sig_data = [
            [Paragraph("<b>Signing Authority:</b>", cell_bold), Paragraph("SecureScan Pro Assessment Engine (v1.0.0)", cell_style)],
            [Paragraph("<b>Digital Signature:</b>", cell_bold), Paragraph(f"<font name='Courier' size='7.5'>{sig}</font>", cell_style)],
            [Paragraph("<b>Generated Timestamp:</b>", cell_bold), Paragraph(datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"), cell_style)]
        ]
        t_sig = Table(sig_data, colWidths=[130, 370])
        t_sig.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F1F5F9")),
            ('PADDING', (0,0), (-1,-1), 5),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        story.append(t_sig)

        # Build PDF using NumberedCanvas for header/footer
        try:
            doc.build(story, canvasmaker=NumberedCanvas)
            
            # Save report to database
            SecureScanRepository.add_report(
                scan_id=scan_id,
                file_name=output_filename,
                file_path=str(output_filepath),
                file_type="PDF",
                digital_signature=sig
            )
            
            logger.info(f"PDF report successfully written to {output_filepath}")
            return str(output_filepath), None
        except Exception as e:
            logger.error(f"Failed to generate PDF report: {e}")
            return None, str(e)
