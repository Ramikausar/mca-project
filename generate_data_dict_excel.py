import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def generate_data_dictionary_excel():
    wb = openpyxl.Workbook()
    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)

    # Styling Palette
    dark_header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    table_header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    section_fill = PatternFill(start_color="0284C7", end_color="0284C7", fill_type="solid")
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")

    font_title = Font(name="Segoe UI", size=16, bold=True, color="0284C7")
    font_subtitle = Font(name="Segoe UI", size=10, italic=True, color="64748B")
    font_section = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    font_th = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    font_bold = Font(name="Segoe UI", size=9.5, bold=True, color="0F172A")
    font_regular = Font(name="Segoe UI", size=9.5, color="334155")
    font_pk = Font(name="Segoe UI", size=9.5, bold=True, color="991B1B")
    font_fk = Font(name="Segoe UI", size=9.5, bold=True, color="1E40AF")

    thin_border_side = Side(border_style="thin", color="CBD5E1")
    border_cell = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)

    # 13 Tables Data
    tables_data = [
        ("1. users", "Stores operator and administrator credentials and permissions.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique User ID"),
            ("username", "VARCHAR", "50", "UNIQUE, NOT NULL, INDEX — User login name"),
            ("password_hash", "VARCHAR", "255", "NOT NULL — Secure hashed password string"),
            ("role", "VARCHAR", "20", "DEFAULT 'operator' — Access role (admin, operator)"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — User creation timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last profile update timestamp"),
        ]),
        ("2. projects", "Organizes scans and targets into scopes.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Project ID"),
            ("user_id", "INTEGER", "4 Bytes", "FOREIGN KEY (users.id), Nullable — Owner user"),
            ("name", "VARCHAR", "100", "UNIQUE, NOT NULL, INDEX — Project scope name"),
            ("description", "TEXT", "Variable", "Nullable — Scope description and notes"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Project creation timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last project update timestamp"),
        ]),
        ("3. targets", "Stores scan targets (IP, CIDR, Range, Hostname, URL).", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Target ID"),
            ("project_id", "INTEGER", "4 Bytes", "FOREIGN KEY (projects.id), NOT NULL — Parent project"),
            ("address", "VARCHAR", "255", "NOT NULL — IP, CIDR (/24), Range, Hostname, or URL"),
            ("target_type", "VARCHAR", "20", "Nullable — Target format (IP, CIDR, RANGE, HOSTNAME)"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Creation timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("4. scans", "Tracks execution details, profiles, duration, and status.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Scan ID"),
            ("project_id", "INTEGER", "4 Bytes", "FOREIGN KEY (projects.id), NOT NULL — Associated project"),
            ("target_id", "INTEGER", "4 Bytes", "FOREIGN KEY (targets.id), NOT NULL — Target scanned"),
            ("scan_type", "VARCHAR", "50", "NOT NULL — Scan profile (Quick Scan, Full Scan, etc.)"),
            ("custom_arguments", "VARCHAR", "255", "Nullable — Custom Nmap CLI arguments"),
            ("status", "VARCHAR", "20", "DEFAULT 'Pending' — (Scanning, Completed, Failed, Cancelled)"),
            ("progress", "INTEGER", "4 Bytes", "DEFAULT 0 — Progress percentage (0–100%)"),
            ("start_time", "DATETIME", "8 Bytes", "Nullable — Scan start timestamp"),
            ("end_time", "DATETIME", "8 Bytes", "Nullable — Scan completion timestamp"),
            ("elapsed_time", "INTEGER", "4 Bytes", "DEFAULT 0 — Execution duration in seconds"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Record creation timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Record update timestamp"),
        ]),
        ("5. hosts", "Discovered network nodes, hardware MAC, and computed risk score.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Host ID"),
            ("scan_id", "INTEGER", "4 Bytes", "FOREIGN KEY (scans.id), NOT NULL — Parent scan"),
            ("ip_address", "VARCHAR", "50", "NOT NULL, INDEX — Host IPv4 / IPv6 address"),
            ("mac_address", "VARCHAR", "50", "Nullable — Hardware MAC address"),
            ("vendor", "VARCHAR", "100", "Nullable — Manufacturer (e.g. Apple, Samsung, Intel)"),
            ("hostname", "VARCHAR", "255", "Nullable — Resolved hostname via DNS / NetBIOS / mDNS"),
            ("status", "VARCHAR", "20", "DEFAULT 'up' — Host state (up, down)"),
            ("latency", "FLOAT", "8 Bytes", "DEFAULT 0.0 — Response latency in seconds"),
            ("risk_score", "FLOAT", "8 Bytes", "DEFAULT 0.0 — Host danger score on 0.0 to 10.0 scale"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Discovery timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("6. ports", "Discovered port numbers, protocol, and states.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Port Record ID"),
            ("host_id", "INTEGER", "4 Bytes", "FOREIGN KEY (hosts.id), NOT NULL — Parent host"),
            ("port_number", "INTEGER", "4 Bytes", "NOT NULL, INDEX — Port number (1–65535)"),
            ("protocol", "VARCHAR", "10", "NOT NULL — Transport protocol (tcp, udp)"),
            ("state", "VARCHAR", "20", "Nullable — Port state (open, closed, filtered)"),
            ("reason", "VARCHAR", "100", "Nullable — Nmap response reason (syn-ack, conn-refused)"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Discovery timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("7. services", "Detected software services, version numbers, and CPEs.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Service ID"),
            ("port_id", "INTEGER", "4 Bytes", "FOREIGN KEY (ports.id), UNIQUE, NOT NULL — Port mapping"),
            ("name", "VARCHAR", "50", "Nullable — Service protocol name (http, ssh, dns)"),
            ("product", "VARCHAR", "100", "Nullable — Software product name (Apache, OpenSSH)"),
            ("version", "VARCHAR", "50", "Nullable — Exact software version (2.4.41, 8.2p1)"),
            ("extrainfo", "VARCHAR", "255", "Nullable — Additional banner disclosures"),
            ("cpe", "VARCHAR", "255", "Nullable — Common Platform Enumeration identifier"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Detection timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("8. operating_systems", "OS fingerprints, family, and detection confidence.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique OS ID"),
            ("host_id", "INTEGER", "4 Bytes", "FOREIGN KEY (hosts.id), NOT NULL — Parent host"),
            ("name", "VARCHAR", "150", "NOT NULL — OS Title (Microsoft Windows 10, Linux Ubuntu)"),
            ("accuracy", "INTEGER", "4 Bytes", "DEFAULT 100 — Detection confidence (0–100%)"),
            ("vendor", "VARCHAR", "100", "Nullable — OS Vendor (Microsoft, Canonical, Apple)"),
            ("os_family", "VARCHAR", "50", "Nullable — Family (Windows, Linux, Darwin, Network)"),
            ("os_gen", "VARCHAR", "50", "Nullable — OS Generation (10, 5.X, Estimated)"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Detection timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("9. vulnerabilities", "Identified vulnerabilities, CVSS scores, and remediation.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Vulnerability ID"),
            ("host_id", "INTEGER", "4 Bytes", "FOREIGN KEY (hosts.id), NOT NULL — Affected host"),
            ("title", "VARCHAR", "150", "NOT NULL — Vulnerability finding title"),
            ("description", "TEXT", "Variable", "Nullable — Technical breakdown of the security issue"),
            ("severity", "VARCHAR", "20", "DEFAULT 'Informational' — (Critical, High, Medium, Low, Info)"),
            ("cvss_score", "FLOAT", "8 Bytes", "DEFAULT 0.0 — Standardized CVSS base score (0.0–10.0)"),
            ("recommendation", "TEXT", "Variable", "Nullable — Remediation and patch instructions"),
            ("source", "VARCHAR", "50", "DEFAULT 'Analyzer' — Detection engine / analyzer module"),
            ("cve_id", "VARCHAR", "50", "Nullable — Associated CVE identifier"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Logging timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("10. reports", "Generated report archives (PDF, XLSX, HTML) & SHA-256 signatures.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Report ID"),
            ("scan_id", "INTEGER", "4 Bytes", "FOREIGN KEY (scans.id), NOT NULL — Associated scan"),
            ("file_name", "VARCHAR", "150", "NOT NULL — Exported report file name"),
            ("file_path", "VARCHAR", "255", "NOT NULL — Full filesystem storage path"),
            ("file_type", "VARCHAR", "10", "NOT NULL — Export format (PDF, XLSX, HTML)"),
            ("digital_signature", "VARCHAR", "64", "Nullable — SHA-256 cryptographic integrity hash"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Generation timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last update timestamp"),
        ]),
        ("11. audit_logs", "Security audit trail recording system events and scan logs.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Audit Log ID"),
            ("action", "VARCHAR", "100", "NOT NULL — Event action (Scan Started, Report Generated)"),
            ("severity", "VARCHAR", "20", "DEFAULT 'INFO' — Event level (INFO, WARNING, ERROR, CRITICAL)"),
            ("message", "TEXT", "Variable", "NOT NULL — Detailed audit message"),
            ("timestamp", "DATETIME", "8 Bytes", "DEFAULT utcnow — Event timestamp"),
        ]),
        ("12. app_settings", "Persistent application preferences and paths.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Setting ID"),
            ("key", "VARCHAR", "100", "UNIQUE, NOT NULL, INDEX — Configuration key name"),
            ("value", "TEXT", "Variable", "Nullable — Configuration JSON/string value"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Creation timestamp"),
            ("updated_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Last modification timestamp"),
        ]),
        ("13. db_backups", "Database backup archive history and file sizes.", [
            ("id", "INTEGER", "4 Bytes", "PRIMARY KEY, Auto Increment — Unique Backup ID"),
            ("file_name", "VARCHAR", "150", "NOT NULL — Backup snapshot file name"),
            ("file_path", "VARCHAR", "255", "NOT NULL — Storage file path of the database backup"),
            ("file_size", "INTEGER", "4 Bytes", "NOT NULL — Backup archive size in bytes"),
            ("status", "VARCHAR", "20", "DEFAULT 'Success' — Status (Success, Failed)"),
            ("created_at", "DATETIME", "8 Bytes", "DEFAULT utcnow — Backup creation timestamp"),
        ]),
    ]

    # ==========================================
    # SHEET 1: Master Data Dictionary (All Tables)
    # ==========================================
    ws_all = wb.create_sheet(title="All Tables Dictionary")
    ws_all.views.sheetView[0].showGridLines = True

    # Title
    ws_all.cell(row=2, column=2, value="SECURESCAN PRO — COMPLETE DATA DICTIONARY").font = font_title
    ws_all.cell(row=3, column=2, value="Relational Database Schema (SQLite / SQLAlchemy ORM — 13 Relational Tables)").font = font_subtitle

    curr_row = 5
    for tbl_name, tbl_desc, rows in tables_data:
        # Table Section Header
        ws_all.merge_cells(start_row=curr_row, start_column=2, end_row=curr_row, end_column=6)
        sec_cell = ws_all.cell(row=curr_row, column=2, value=f"TABLE: {tbl_name.upper()}  —  {tbl_desc}")
        sec_cell.font = font_section
        sec_cell.fill = section_fill
        sec_cell.alignment = Alignment(vertical="center", indent=1)
        ws_all.row_dimensions[curr_row].height = 24
        curr_row += 1

        # Table Column Headers
        headers = ["Field Name", "Data Type", "Size", "Constraint / Short Description"]
        for col_idx, h in enumerate(headers, 2):
            c = ws_all.cell(row=curr_row, column=col_idx, value=h)
            c.font = font_th
            c.fill = table_header_fill
            c.alignment = Alignment(horizontal="center" if col_idx in [3, 4] else "left", vertical="center")
            c.border = border_cell
        ws_all.row_dimensions[curr_row].height = 20
        curr_row += 1

        # Data Rows
        for r_idx, (fn, dt, sz, desc) in enumerate(rows):
            fill = zebra_fill if r_idx % 2 == 0 else white_fill
            c_fn = ws_all.cell(row=curr_row, column=2, value=fn)
            c_dt = ws_all.cell(row=curr_row, column=3, value=dt)
            c_sz = ws_all.cell(row=curr_row, column=4, value=sz)
            c_desc = ws_all.cell(row=curr_row, column=5, value=desc)

            c_fn.font = font_pk if "PRIMARY KEY" in desc else (font_fk if "FOREIGN KEY" in desc else font_bold)
            c_dt.font = font_regular
            c_sz.font = font_regular
            c_desc.font = font_regular

            c_fn.fill = fill
            c_dt.fill = fill
            c_sz.fill = fill
            c_desc.fill = fill

            c_fn.border = border_cell
            c_dt.border = border_cell
            c_sz.border = border_cell
            c_desc.border = border_cell

            c_dt.alignment = Alignment(horizontal="center", vertical="center")
            c_sz.alignment = Alignment(horizontal="center", vertical="center")
            c_fn.alignment = Alignment(vertical="center")
            c_desc.alignment = Alignment(vertical="center")

            ws_all.row_dimensions[curr_row].height = 19
            curr_row += 1

        curr_row += 1 # Space between tables

    # Column dimensions for Master Sheet
    ws_all.column_dimensions['A'].width = 3
    ws_all.column_dimensions['B'].width = 25
    ws_all.column_dimensions['C'].width = 16
    ws_all.column_dimensions['D'].width = 14
    ws_all.column_dimensions['E'].width = 65

    # ==========================================
    # SHEET 2..N: Individual Sheets per Table
    # ==========================================
    for tbl_name, tbl_desc, rows in tables_data:
        sheet_title = tbl_name.split(". ")[1][:31] # Excel max 31 chars
        ws = wb.create_sheet(title=sheet_title)
        ws.views.sheetView[0].showGridLines = True

        ws.cell(row=2, column=2, value=f"TABLE: {tbl_name.upper()}").font = font_title
        ws.cell(row=3, column=2, value=tbl_desc).font = font_subtitle

        headers = ["Field Name", "Data Type", "Size", "Constraint / Short Description"]
        for col_idx, h in enumerate(headers, 2):
            c = ws.cell(row=5, column=col_idx, value=h)
            c.font = font_th
            c.fill = table_header_fill
            c.alignment = Alignment(horizontal="center" if col_idx in [3, 4] else "left", vertical="center")
            c.border = border_cell
        ws.row_dimensions[5].height = 22

        r_num = 6
        for r_idx, (fn, dt, sz, desc) in enumerate(rows):
            fill = zebra_fill if r_idx % 2 == 0 else white_fill
            c_fn = ws.cell(row=r_num, column=2, value=fn)
            c_dt = ws.cell(row=r_num, column=3, value=dt)
            c_sz = ws.cell(row=r_num, column=4, value=sz)
            c_desc = ws.cell(row=r_num, column=5, value=desc)

            c_fn.font = font_pk if "PRIMARY KEY" in desc else (font_fk if "FOREIGN KEY" in desc else font_bold)
            c_dt.font = font_regular
            c_sz.font = font_regular
            c_desc.font = font_regular

            c_fn.fill = fill
            c_dt.fill = fill
            c_sz.fill = fill
            c_desc.fill = fill

            c_fn.border = border_cell
            c_dt.border = border_cell
            c_sz.border = border_cell
            c_desc.border = border_cell

            c_dt.alignment = Alignment(horizontal="center", vertical="center")
            c_sz.alignment = Alignment(horizontal="center", vertical="center")
            c_fn.alignment = Alignment(vertical="center")
            c_desc.alignment = Alignment(vertical="center")

            ws.row_dimensions[r_num].height = 20
            r_num += 1

        ws.column_dimensions['A'].width = 3
        ws.column_dimensions['B'].width = 25
        ws.column_dimensions['C'].width = 16
        ws.column_dimensions['D'].width = 14
        ws.column_dimensions['E'].width = 65

    # Save to Root and Exports
    out_root = r"D:\mca project\New folder\nikto + namp\SecureScan_Pro_Data_Dictionary.xlsx"
    out_exp = r"D:\mca project\New folder\nikto + namp\exports\SecureScan_Pro_Data_Dictionary.xlsx"

    wb.save(out_root)
    wb.save(out_exp)
    print(f"Data Dictionary Excel files generated:\n1. {out_root}\n2. {out_exp}")

if __name__ == "__main__":
    generate_data_dictionary_excel()
