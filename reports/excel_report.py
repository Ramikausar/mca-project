import os
from datetime import datetime
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from core.config import config
from core.helpers import generate_digital_signature
from database.repository import SecureScanRepository
from core.logger import logger

class ExcelReportGenerator:
    """Generates professional Excel spreadsheets for scan reports using openpyxl."""

    @staticmethod
    def generate(scan_id, output_filename=None):
        logger.info(f"Generating Excel report for Scan ID: {scan_id}")
        scan = SecureScanRepository.get_scan(scan_id)
        if not scan:
            logger.error(f"Scan ID {scan_id} not found in DB.")
            return None, "Scan details not found in database."

        # Setup workbook
        wb = openpyxl.Workbook()
        # Remove default sheet
        default_sheet = wb.active
        wb.remove(default_sheet)

        # Theme Colors (Cyan Accent theme)
        accent_color = "00E5FF"
        dark_bg = "0B1120"
        header_fill = PatternFill(start_color="111827", end_color="111827", fill_type="solid")
        title_font = Font(name="Segoe UI", size=16, bold=True, color="00E5FF")
        header_font = Font(name="Segoe UI", size=11, bold=True, color="00E5FF")
        normal_font = Font(name="Segoe UI", size=10, color="000000")
        bold_font = Font(name="Segoe UI", size=10, bold=True)
        
        # Severity fills
        fill_crit = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid") # soft red
        font_crit = Font(name="Segoe UI", size=10, color="991B1B", bold=True)
        
        fill_high = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid") # soft orange
        font_high = Font(name="Segoe UI", size=10, color="92400E", bold=True)
        
        fill_med = PatternFill(start_color="DBEAFE", end_color="DBEAFE", fill_type="solid") # soft blue
        font_med = Font(name="Segoe UI", size=10, color="1E40AF", bold=True)
        
        fill_low = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid") # soft green
        font_low = Font(name="Segoe UI", size=10, color="065F46", bold=True)

        thin_side = Side(border_style="thin", color="D1D5DB")
        border_all = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

        # ---------------------------------------------
        # SHEET 1: Executive Summary
        # ---------------------------------------------
        ws_sum = wb.create_sheet(title="Executive Summary")
        ws_sum.views.sheetView[0].showGridLines = True

        ws_sum.cell(row=2, column=2, value="SECURESCAN PRO").font = Font(name="Segoe UI", size=18, bold=True, color="111827")
        ws_sum.cell(row=3, column=2, value="Enterprise Vulnerability Assessment System").font = Font(name="Segoe UI", size=11, italic=True, color="4B5563")

        # Scan parameters
        ws_sum.cell(row=5, column=2, value="Scan Parameters").font = Font(name="Segoe UI", size=12, bold=True, color="111827")
        params = [
            ("Project Name", scan.project.name),
            ("Target Address", scan.target.address),
            ("Scan Type", scan.scan_type),
            ("Status", scan.status),
            ("Start Time", scan.start_time.strftime("%Y-%m-%d %H:%M:%S") if scan.start_time else "N/A"),
            ("End Time", scan.end_time.strftime("%Y-%m-%d %H:%M:%S") if scan.end_time else "N/A"),
            ("Duration (seconds)", scan.elapsed_time),
        ]
        
        row_idx = 6
        for name, val in params:
            ws_sum.cell(row=row_idx, column=2, value=name).font = bold_font
            ws_sum.cell(row=row_idx, column=2).border = border_all
            ws_sum.cell(row=row_idx, column=3, value=val).font = normal_font
            ws_sum.cell(row=row_idx, column=3).border = border_all
            row_idx += 1

        # Summary Metrics
        v_crit = v_high = v_med = v_low = v_info = 0
        total_ports = 0
        
        for host in scan.hosts:
            total_ports += len(host.ports)
            for v in host.vulnerabilities:
                if v.severity == "Critical": v_crit += 1
                elif v.severity == "High": v_high += 1
                elif v.severity == "Medium": v_med += 1
                elif v.severity == "Low": v_low += 1
                else: v_info += 1
                

        total_vulns = v_crit + v_high + v_med + v_low + v_info

        ws_sum.cell(row=15, column=2, value="Severity Summary").font = Font(name="Segoe UI", size=12, bold=True, color="111827")
        metrics = [
            ("Active Hosts", len(scan.hosts)),
            ("Total Open Ports", total_ports),
            ("Total Findings", total_vulns),
            ("Critical Severity", v_crit),
            ("High Severity", v_high),
            ("Medium Severity", v_med),
            ("Low Severity", v_low),
            ("Informational", v_info)
        ]

        row_idx = 16
        for name, val in metrics:
            cell_name = ws_sum.cell(row=row_idx, column=2, value=name)
            cell_name.font = bold_font
            cell_name.border = border_all
            
            cell_val = ws_sum.cell(row=row_idx, column=3, value=val)
            cell_val.font = normal_font
            cell_val.border = border_all
            
            # Apply highlighting for severities
            if "Critical" in name and val > 0:
                cell_val.fill = fill_crit
                cell_val.font = font_crit
            elif "High" in name and val > 0:
                cell_val.fill = fill_high
                cell_val.font = font_high
            elif "Medium" in name and val > 0:
                cell_val.fill = fill_med
                cell_val.font = font_med
            elif "Low" in name and val > 0:
                cell_val.fill = fill_low
                cell_val.font = font_low
                
            row_idx += 1

        # ---------------------------------------------
        # SHEET 2: Hosts & Services
        # ---------------------------------------------
        ws_hosts = wb.create_sheet(title="Hosts & Services")
        ws_hosts.views.sheetView[0].showGridLines = True

        headers = ["Host IP", "Hostname", "Operating System", "MAC Address", "Vendor", "Status", "Latency (s)", "Port", "Protocol", "State", "Service Name", "Product", "Version"]
        for col_num, header in enumerate(headers, 1):
            cell = ws_hosts.cell(row=1, column=col_num, value=header)
            cell.font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="111827", end_color="111827", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
            cell.border = border_all

        row_idx = 2
        for host in scan.hosts:
            os_name = host.operating_systems[0].name if host.operating_systems else "Generic Device"
            # If host has ports, list each port
            if host.ports:
                for port in host.ports:
                    srv = port.service
                    srv_name = srv.name if srv else "unknown"
                    srv_prod = srv.product if srv else ""
                    srv_ver = srv.version if srv else ""
                    
                    data = [
                        host.ip_address,
                        host.hostname or host.ip_address,
                        os_name,
                        host.mac_address or "N/A",
                        host.vendor or "N/A",
                        host.status,
                        host.latency,
                        port.port_number,
                        port.protocol,
                        port.state,
                        srv_name,
                        srv_prod,
                        srv_ver
                    ]
                    for col_num, val in enumerate(data, 1):
                        cell = ws_hosts.cell(row=row_idx, column=col_num, value=val)
                        cell.font = normal_font
                        cell.border = border_all
                    row_idx += 1
            else:
                # Just list host with no port info
                data = [host.ip_address, host.hostname or host.ip_address, os_name, host.mac_address or "N/A", host.vendor or "N/A", host.status, host.latency, "N/A", "N/A", "N/A", "N/A", "N/A", "N/A"]
                for col_num, val in enumerate(data, 1):
                    cell = ws_hosts.cell(row=row_idx, column=col_num, value=val)
                    cell.font = normal_font
                    cell.border = border_all
                row_idx += 1

        # ---------------------------------------------
        # SHEET 3: Vulnerabilities
        # ---------------------------------------------
        ws_vulns = wb.create_sheet(title="Vulnerabilities")
        ws_vulns.views.sheetView[0].showGridLines = True

        v_headers = ["Host IP", "Severity", "CVSS Score", "Vulnerability Title", "Description", "Remediation Recommendation", "Source Detection Engine"]
        for col_num, header in enumerate(v_headers, 1):
            cell = ws_vulns.cell(row=1, column=col_num, value=header)
            cell.font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="111827", end_color="111827", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
            cell.border = border_all

        v_row_idx = 2
        for host in scan.hosts:
            for v in host.vulnerabilities:
                data = [
                    host.ip_address,
                    v.severity,
                    v.cvss_score,
                    v.title,
                    v.description or "No description",
                    v.recommendation or "No recommendation",
                    v.source
                ]
                for col_num, val in enumerate(data, 1):
                    cell = ws_vulns.cell(row=v_row_idx, column=col_num, value=val)
                    cell.font = normal_font
                    cell.border = border_all
                    
                    if col_num == 2: # Severity Highlight
                        sev = str(val)
                        if sev == "Critical":
                            cell.fill = fill_crit
                            cell.font = font_crit
                        elif sev == "High":
                            cell.fill = fill_high
                            cell.font = font_high
                        elif sev == "Medium":
                            cell.fill = fill_med
                            cell.font = font_med
                        elif sev == "Low":
                            cell.fill = fill_low
                            cell.font = font_low

                v_row_idx += 1


        # Auto-adjust column widths across all sheets
        for sheet in wb.worksheets:
            for col in sheet.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                
                for cell in col:
                    # Ignore title rows or long text columns from auto-sizing too wide
                    if cell.row in [2, 3] and sheet.title == "Executive Summary":
                        continue
                    # Cap column width at 40 to avoid overly wide cells for long description columns
                    if cell.value:
                        val_str = str(cell.value)
                        if len(val_str) > max_len:
                            max_len = len(val_str)
                sheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 45)

        # Save workbook to file
        export_dir = Path(config.get("export_path"))
        export_dir.mkdir(parents=True, exist_ok=True)
        
        if not output_filename:
            target_clean = scan.target.address.replace(".", "_").replace("/", "_").replace(":", "_")
            output_filename = f"securescan_report_{target_clean}_{scan_id}.xlsx"
            
        output_filepath = export_dir / output_filename

        try:
            wb.save(output_filepath)
            
            # Read bytes to compute digital signature
            with open(output_filepath, "rb") as f:
                sig = generate_digital_signature(f.read())
            
            # Update report in DB
            SecureScanRepository.add_report(
                scan_id=scan_id,
                file_name=output_filename,
                file_path=str(output_filepath),
                file_type="XLSX",
                digital_signature=sig
            )
            
            logger.info(f"Excel report successfully written to {output_filepath}")
            return str(output_filepath), None
        except Exception as e:
            logger.error(f"Failed to write Excel report file: {e}")
            return None, str(e)
