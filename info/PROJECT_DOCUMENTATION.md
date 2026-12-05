# SecureScan Pro — Master Project Documentation

> Document Path: `info/PROJECT_DOCUMENTATION.md`  
> Project Root: `D:\mca project\New folder\nikto + namp`  
> Last Updated: 2026-10-30  
> Status: Active / Under Audit & Enhancement  

---

## 1. Project Overview

### 1.1 Project Name & Description
SecureScan Pro is an enterprise-grade desktop Vulnerability Assessment and Network Security Auditing System developed in Python. Designed for an MCA (Master of Computer Applications) Final Year Project, it provides security engineers, system administrators, and compliance auditors with a single cohesive workspace for local and network-level vulnerability evaluation.

The system features an industrial dark glassmorphic graphical user interface (inspired by enterprise SIEM/EDR platforms such as Wazuh, CrowdStrike Falcon, and Elastic Security) combined with backend network probing using the Nmap scanning framework, an SQLite 3 relational database managed via SQLAlchemy ORM (configured with Write-Ahead Logging), real-time analytics powered by PyQtGraph, and a cryptographic multi-format reporting engine producing signed PDF, Excel, and HTML assessment reports.

### 1.2 Problem Statement & Motivation
Network administrators and security auditors often rely on command-line network tools (such as Nmap and Nikto) that produce raw, unstructured textual or XML outputs. These outputs are cumbersome to interpret, cannot be queried longitudinally across audit periods, lack automated risk contextualization, and do not offer non-repudiation proofs for regulatory compliance (e.g., ISO 27001, PCI-DSS).

SecureScan Pro addresses this gap by:
1. Wrapping low-level socket and scanning engines inside a non-blocking asynchronous desktop GUI.
2. Automating host identity resolution (NetBIOS, reverse DNS, and MAC OUI vendor matching) and heuristic OS stack fingerprinting.
3. Automatically evaluating detected open ports, banners, and services against risk rules to calculate a normalized Host Risk Score (0.0 to 10.0 scale).
4. Persisting historical scan metadata, host disclosures, and vulnerability logs in a relational schema.
5. Providing cryptographic proof of audit authenticity via SHA-256 digital signature hashes.

### 1.3 Intended Users
* Enterprise Security Engineers: Internal network auditing, perimeter assessments, and open-port identification.
* Network & Systems Administrators: Asset discovery, active IP tracking, hardware inventory, and OS lifecycle management.
* Compliance & IT Auditors: Non-repudiated assessment documentation with audit timestamps and cryptographic verification.
* Academic Evaluators & Researchers: MCA project examiners evaluating clean software architecture, multi-threading in Qt, network protocols, and relational data modeling.

### 1.4 Current Development Stage
* Stage: Core Features Implemented; Codebase Audited for Stability & Edge-Case Bugs.
* Current State: 
  - Complete PySide6 GUI with 10 functional modules and animated login authentication.
  - Relational SQLite database with 13 tables (48 recorded scans, 190 hosts cataloged).
  - Background scanning worker with real-time UI logging.
  - PDF, Excel, and HTML report compilers with SHA-256 digital signing.
  - Critical analyzer session bug and database backup/restore issues identified during audit and scheduled for resolution.

---

## 2. Requirements and Specifications

### 2.1 Functional Requirements

| Requirement ID | Requirement Description | Status |
| :--- | :--- | :--- |
| FR-001 | Secure user authentication gateway enforcing password salting and hashing. | Verified |
| FR-002 | Multi-target input validation supporting IPv4, IPv6, CIDR blocks (`/24`), IP ranges (`1-50`), hostnames, and URLs. | Verified |
| FR-003 | Asynchronous scan execution in a dedicated background thread preventing UI freezing. | Verified |
| FR-004 | Execution of multiple scan profiles (Quick, Full, Stealth, Version Detection, OS Detection, Aggressive, UDP, Custom). | Partially Implemented (Stealth/OS/UDP require Admin privileges) |
| FR-005 | Real-time scan telemetry emitting live progress percentage, standard output logs, and newly discovered hosts/ports. | Verified |
| FR-006 | Multi-tier host identity resolution (Nmap PTR $\rightarrow$ raw NetBIOS UDP 137 $\rightarrow$ socket DNS $\rightarrow$ MAC OUI normalizer). | Verified |
| FR-007 | Automated vulnerability evaluation mapping open ports and banners to severity signatures. | In Progress (Detached session crash identified during audit) |
| FR-008 | Dynamic composite Host Risk Score calculation on a 0.0 to 10.0 scale. | Verified |
| FR-009 | Relational persistence of scans, targets, hosts, ports, services, operating systems, and audit logs. | Verified |
| FR-010 | Searchable scan history archive with context menu options for deletion, re-running, and report generation. | Verified |
| FR-011 | Interactive visual analytics with PyQtGraph (severity distribution, 7-day timeline, top ports, OS footprints). | Partially Implemented (Key mismatch for "Informational" bar) |
| FR-012 | Cryptographic multi-format report compiler generating signed PDF, Excel, and HTML assessment files. | Verified |
| FR-013 | Database backup creation and restoration mechanism directly from the UI preferences panel. | In Progress (WAL mode transaction sync needs update) |
| FR-014 | Nikto web application vulnerability scanner integration (folder name `nikto + namp`). | Planned (Hooks in settings and UI tabs exist; engine worker pending) |

### 2.2 Non-Functional & Technical Requirements

* Performance: GUI event loop must remain completely responsive ($\ge 60$ FPS) during intensive port scanning.
* Reliability: Background scanning tasks must support graceful cancellation and terminate orphan child processes via PID tree inspection.
* Data Integrity: Database must enforce foreign key cascading deletes (`PRAGMA foreign_keys=ON`) and concurrent read/write access via SQLite WAL mode (`PRAGMA journal_mode=WAL`).
* Security: Operator passwords must never be stored in plaintext. Cryptographic hashes must be calculated over generated reports for non-repudiation.
* Maintainability: Adherence to Clean Architecture with strict separation of GUI presentation, business logic, scanning engine, and persistence layers.

---

## 3. Technology Stack and Environment

### 3.1 Verified Runtime Environment

| Component | Verified Specification |
| :--- | :--- |
| Operating System | Windows 11 / Windows 10 (AMD64 / x86_64) |
| Core Language | Python 3.14.6 (64-bit AMD64, MSC v.1944) |
| GUI Framework | PySide6 6.11.1 (Qt 6 bindings for Python) |
| Database & ORM | SQLite 3 with SQLAlchemy ORM 2.0.51 |
| Scientific Charting | PyQtGraph 0.14.0 |
| PDF Engine | ReportLab 5.0.0 |
| Spreadsheet Engine | openpyxl 3.1.5 |
| Template Engine | Jinja2 3.1.6 |
| Hardware & Process Metrics | psutil 7.2.2 |
| Data Analysis | pandas 3.0.5 |
| Network Scanner | Nmap CLI v7.99 (with Npcap 1.88, OpenSSL 3.0.16) + python-nmap |

### 3.2 Environment Configurations
* Nmap System Paths: Automatically checks `C:\Program Files (x86)\Nmap` and `C:\Program Files\Nmap` and appends to `os.environ["PATH"]` on bootstrap.
* Database Location: `database/securescan.db`
* Reports Export Location: `exports/`
* Database Backups Location: `backups/`
* System Logs: `logs/securescan.log` (Rotating handler: 10MB per file, 5 backup generations)
* Configuration File: `config/settings.json`

---

## 4. Architecture and Design

### 4.1 Tiered Layer Architecture

```mermaid
graph TD
    subgraph Presentation Layer
        A[app/main.py Bootstrap]
        B[ui/windows/login_window.py]
        C[ui/windows/main_window.py]
        D[ui/widgets Stacked Panels]
        E[ui/resources/styles.py QSS]
    end

    subgraph Service & Scanner Layer
        F[scanner/nmap_engine.py NmapScanWorker]
        G[scanner/analyzer.py VulnerabilityAnalyzer]
        H[reports/ pdf, excel, html Generators]
    end

    subgraph Core Utilities
        I[core/helpers.py Validation & Protocols]
        J[core/config.py JSON Settings]
        K[core/constants.py Signatures & Palettes]
        L[core/logger.py Rotating Log Handler]
    end

    subgraph Data Persistence Layer
        M[database/repository.py Repository Pattern]
        N[database/models.py SQLAlchemy Base Models]
        O[database/database.py SQLite WAL Engine]
        P[(securescan.db SQLite 3)]
    end

    A --> B
    B -->|Authenticated| C
    C --> D
    D --> F
    D --> H
    F --> G
    F --> M
    G --> M
    H --> M
    M --> N
    N --> O
    O --> P
    D --> I
    D --> J
    D --> L
```

### 4.2 Relational Database Schema (13 Entities)

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : "owns"
    PROJECTS ||--o{ TARGETS : "contains"
    PROJECTS ||--o{ SCANS : "organizes"
    TARGETS ||--o{ SCANS : "defines"
    SCANS ||--o{ HOSTS : "discovers"
    SCANS ||--o{ REPORTS : "generates"
    HOSTS ||--o{ PORTS : "listens"
    HOSTS ||--o{ OPERATING_SYSTEMS : "fingerprints"
    HOSTS ||--o{ VULNERABILITIES : "exposes"
    PORTS ||--|| SERVICES : "runs"

    USERS {
        int id PK
        string username UK
        string password_hash
        string role
        datetime created_at
    }
    PROJECTS {
        int id PK
        int user_id FK
        string name UK
        text description
        datetime created_at
    }
    TARGETS {
        int id PK
        int project_id FK
        string address
        string target_type
    }
    SCANS {
        int id PK
        int project_id FK
        int target_id FK
        string scan_type
        string status
        int progress
        int elapsed_time
        datetime start_time
        datetime end_time
    }
    HOSTS {
        int id PK
        int scan_id FK
        string ip_address
        string mac_address
        string vendor
        string hostname
        string status
        float latency
        float risk_score
    }
    PORTS {
        int id PK
        int host_id FK
        int port_number
        string protocol
        string state
        string reason
    }
    SERVICES {
        int id PK
        int port_id FK
        string name
        string product
        string version
        string extrainfo
        string cpe
    }
    OPERATING_SYSTEMS {
        int id PK
        int host_id FK
        string name
        int accuracy
        string vendor
        string os_family
        string os_gen
    }
    VULNERABILITIES {
        int id PK
        int host_id FK
        string title
        text description
        string severity
        float cvss_score
        text recommendation
        string source
        string cve_id
    }
    REPORTS {
        int id PK
        int scan_id FK
        string file_name
        string file_path
        string file_type
        string digital_signature
        datetime created_at
    }
    AUDIT_LOGS {
        int id PK
        string action
        string severity
        text message
        datetime timestamp
    }
    APP_SETTINGS {
        int id PK
        string key UK
        text value
    }
    DB_BACKUPS {
        int id PK
        string file_name
        string file_path
        int file_size
        string status
        datetime created_at
    }
```

---

## 5. Project Directory Structure

```
D:\mca project\New folder\nikto + namp\
├── app/
│   ├── main.py                     # Application entry point, crash handler, PySide6 loop
│   └── __init__.py
├── config/
│   └── settings.json               # Persistent application JSON preferences
├── core/
│   ├── config.py                   # Settings loader and auto-saver
│   ├── constants.py                # UI dark theme colors, scan arguments, CVE/port rules
│   ├── helpers.py                  # Regex validators, NetBIOS query, metrics, risk formula
│   ├── logger.py                   # Rotating file and console logger
│   └── __init__.py
├── database/
│   ├── database.py                 # SQLAlchemy engine, WAL pragma setup, scoped sessions
│   ├── models.py                   # Declarative Base relational ORM schemas (13 tables)
│   ├── repository.py               # Repository pattern data access layer
│   ├── securescan.db               # Active SQLite 3 database file
│   ├── securescan.db-wal           # SQLite Write-Ahead Log journal file
│   ├── securescan.db-shm           # SQLite shared-memory index file
│   └── __init__.py
├── exports/                        # Output folder for generated PDF, XLSX, and HTML reports
├── backups/                        # Output folder for database backup snapshots (.db)
├── logs/
│   └── securescan.log              # Rotating system and security audit log
├── info/                           # Dedicated project documentation folder
│   └── PROJECT_DOCUMENTATION.md    # Master documentation and historical record
├── ppt/
│   └── ppt.pdf                     # Academic presentation deck
├── project presentation/
│   └── 6 photo slide.pdf           # Project slides and architectural visuals
├── reports/
│   ├── pdf_report.py               # ReportLab PDF compiler with NumberedCanvas page numbering
│   ├── excel_report.py             # openpyxl multi-tab styled workbook generator
│   ├── html_report.py              # Jinja2 responsive dark-themed HTML report builder
│   └── __init__.py
├── scanner/
│   ├── analyzer.py                 # Port risk score calculator and CVE mapping rules
│   ├── nmap_engine.py              # QThread background worker executing python-nmap
│   └── __init__.py
├── ui/
│   ├── resources/
│   │   ├── styles.py               # Central dark glassmorphic QSS stylesheet
│   │   └── __init__.py
│   ├── windows/
│   │   ├── login_window.py         # Glassmorphic login dialog with shake animation
│   │   ├── main_window.py          # Application shell, navigation sidebar, top system bar
│   │   └── __init__.py
│   ├── widgets/
│   │   ├── about_page.py           # Academic metadata and software specifications
│   │   ├── analytics_page.py       # 2x2 grid of PyQtGraph distribution charts
│   │   ├── dashboard_page.py       # KPI cards, severity bar chart, and recent scan tables
│   │   ├── help_page.py            # User reference manual, CVSS guide, and scan types
│   │   ├── history_page.py         # Historical scan archive with context menu actions
│   │   ├── host_details_page.py    # Host disclosures: open ports, OS, and vulnerabilities
│   │   ├── logs_page.py            # Audit trail viewer with severity level filtering
│   │   ├── projects_page.py        # Project scope creator and inventory manager
│   │   ├── reports_page.py         # Exported documents viewer with SHA-256 verification
│   │   ├── scan_page.py            # Target input, scan profile selector, and live terminal
│   │   ├── settings_page.py        # Scanner executable paths and database backup/restore
│   │   └── __init__.py
│   └── __init__.py
├── generate_data_dict_excel.py     # Script compiling 13-entity Excel data dictionary
├── generate_project_pdf.py         # Script compiling comprehensive ReportLab documentation
├── details.pdf                     # Supporting academic project documentation
├── PROJECT_DOCUMENTATION.txt       # Technical packet-level reference manual
└── README.md                       # High-level project README with Mermaid diagrams
```

---

## 6. Installation and Setup Instructions

### 6.1 Prerequisites
1. Python 3.12+ (Verified on Python 3.14.6 AMD64).
2. Nmap CLI Utility (v7.90+):
   - Must be installed on the host operating system.
   - Default Windows path: `C:\Program Files\Nmap` or `C:\Program Files (x86)\Nmap`.
   - Windows installations require Npcap (installed with Nmap) for raw socket packet capturing.

### 6.2 Installation Steps
```bash
# 1. Clone or navigate to the project directory
cd "D:\mca project\New folder\nikto + namp"

# 2. Install required dependencies
pip install PySide6 pyqtgraph reportlab openpyxl jinja2 python-nmap psutil pandas sqlalchemy
```

### 6.3 Launching the Application
```bash
# Standard Launch
python app/main.py

# Recommended Launch on Windows (for Stealth SYN, OS Detection, and UDP scans)
# Open PowerShell or Command Prompt as Administrator, then:
python app/main.py
```

### 6.4 Default Authentication Credentials
* Username: `admin`
* Password: `admin01`
* Role: `admin`

---

## 7. Implementation Details

### 7.1 Multi-Tier Host Identity Resolution
Implemented in [`core/helpers.py:resolve_host_identity()`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/core/helpers.py#L326-L359):
1. Nmap Reverse DNS: Checks if Nmap resolved a valid hostname.
2. Raw NetBIOS Name Query (UDP port 137): Emits a raw Node Status Request datagram directly to target IP; parses name records at byte offset 57.
3. Windows `nbtstat` CLI fallback: Executes `nbtstat -A <ip>` to extract `<00>` UNIQUE name tokens.
4. Reverse DNS PTR: Calls standard socket `gethostbyaddr()`.
5. IEEE MAC Vendor Normalizer: Passes vendor string through [`clean_vendor_name()`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/core/helpers.py#L212-L263), matching 30+ manufacturers and stripping corporate suffixes.

### 7.2 Heuristic OS Stack Fingerprinting
Implemented in [`scanner/nmap_engine.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/scanner/nmap_engine.py#L189-L308):
When native Nmap OS fingerprinting (`-O`) fails or has accuracy $< 40\%$:
1. Banner Keywords: Scans service strings for `"Ubuntu"`, `"Debian"`, `"Microsoft-IIS"`, `"MikroTik"`.
2. TTL (Time to Live) Correlation:
   - $\text{TTL} \le 64$: Linux / Unix / macOS / Android.
   - $64 < \text{TTL} \le 128$: Microsoft Windows.
   - $\text{TTL} > 128$: Network Devices / Cisco / Routers.
3. Port Signatures: Ports 135, 139, 445 weight toward Windows; Port 22 weights toward Linux/Unix; Ports 80/443 on `.1` or `.254` gateways identify router firmware.

### 7.3 Progressive Tiered Risk Scoring Formula
Implemented in [`core/helpers.py:calculate_risk_score()`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/core/helpers.py#L147-L196):
$$\text{Score} = \begin{cases} 
\min(10.0, 8.5 + (\text{critical\_count} \times 0.3)) & \text{if critical} > 0 \\
\min(10.0, 6.5 + (\text{high\_count} \times 0.3)) & \text{if high} > 0 \\
\min(10.0, 4.0 + (\text{medium\_count} \times 0.3)) & \text{if medium} > 0 \\
\min(10.0, 1.5 + (\text{low\_count} \times 0.2)) & \text{if low} > 0 \\
0.5 & \text{if informational only} \\
0.0 & \text{if clean / no findings}
\end{cases}$$

### 7.4 Cryptographic Report Signing
Implemented across [`reports/pdf_report.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/reports/pdf_report.py), [`excel_report.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/reports/excel_report.py), and [`html_report.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/reports/html_report.py):
* Compiles report metadata or file byte stream into a canonical SHA-256 digest:
  $$\text{Digest} = \text{SHA256}(\text{Data Bytes})$$
* Persisted in `reports` database table and visually stamped in report footers.

---

## 8. Project Discussion and Decision History

### Discussion 1: Comprehensive Codebase Inspection & Verification
* Date: 2026-10-30
* Topic: Complete codebase inspection, technology stack verification, and deep logic analysis.
* Findings:
  - Codebase verified with 34 active Python modules compiling cleanly.
  - Relational schema populated with 48 scans and 190 hosts.
  - Multi-threaded scanning, report generation, and authentication models confirmed operational.
  - Deep audit requested by user targeting hidden bugs, unexpected results, and error logs.

### Discussion 2: Comprehensive Codebase Audit & Defect Discovery
* Date: 2026-10-30
* Topic: Deep inspection of error logs, database consistency, scanner failure modes, and UI rendering.
* Decisions Made:
  - Cataloged 6 concrete issues ranging from critical analyzer session detachment to database backup WAL desynchronization and chart key mismatch.
  - Established formal project tracking and documentation protocol under `info/PROJECT_DOCUMENTATION.md`.

---

## 9. Complete Error and Troubleshooting Log

### Issue ID: ISSUE-001
* Date: 2026-10-30 (Discovered during audit; present in logs since 2026-07-24)
* Title: `DetachedInstanceError` in Vulnerability Analyzer Causes Silent Abort on Scans
* Environment: Windows 11, Python 3.14.6, SQLAlchemy 2.0.51, SQLite 3 (WAL mode)
* Context: Background scan execution reaches completion; `NmapScanWorker` triggers `VulnerabilityAnalyzer.analyze_scan(scan_id)`.
* Exact Error Message:
  ```
  [ERROR] [Dummy-13] [analyzer.py:103] - Error analyzing vulnerabilities: Parent instance <Port at 0x222fa76ab70> is not bound to a Session; lazy load operation of attribute 'service' cannot proceed (Background on this error at: https://sqlalche.me/e/20/bhk3)
  ```
* Observed Behavior: Analyzer processes only the first matching vulnerable port, calls `add_vulnerability()`, then immediately throws `DetachedInstanceError` on the next port/host, catches the exception, and aborts. 95 hosts in the database with known open ports (22, 80, 135) have 0 vulnerabilities recorded.
* Expected Behavior: Analyzer must evaluate all discovered hosts, open ports, banners, and operating systems across the entire scan without detaching objects.
* Confirmed Root Cause: `SecureScanRepository.add_vulnerability()` calls `close_db_session()` in its `finally` block, executing `Session.remove()`. Because `Session` is a thread-local `scoped_session`, this closes and discards the active session being used by `analyze_scan()`. On the next iteration, any lazy-loaded relationship (`port.service`, `host.operating_systems`, `scan.hosts`) crashes with `DetachedInstanceError`.
* Proposed Solution: Either eager-load relationships using `selectinload`/`joinedload` before the loop, or pass the active session into `add_vulnerability(..., session=session)` so `Session.remove()` is not called inside the iteration.
* Status: In Progress (Root cause identified and verified; fix ready for implementation).
* Lessons Learned: When using SQLAlchemy `scoped_session`, helper repository methods must not invoke `Session.remove()` if they are called inside a higher-level transactional loop running on the same thread.

---

### Issue ID: ISSUE-002
* Date: 2026-10-30
* Title: Database Backup and Restore Disregards SQLite WAL Files
* Environment: Windows 11, SQLite 3 with `PRAGMA journal_mode=WAL`
* Context: Database backup creation and restoration via `Preferences` $\rightarrow$ `Database Management`.
* Observed Behavior: 
  1. `backup_database()` performs `shutil.copy2(db_path, backup_file)`. If recent transactions are uncheckpointed in `securescan.db-wal`, they are omitted from the backup.
  2. `restore_database()` overwrites `securescan.db` but leaves the existing `securescan.db-wal` and `securescan.db-shm` intact on disk.
* Expected Behavior: 
  1. Backup must contain 100% of committed transactions, including WAL journal frames.
  2. Restore must wipe stale `-wal` and `-shm` files to prevent database corruption.
* Possible Cause (Confirmed): SQLite WAL mode maintains changes in a secondary `-wal` file until a checkpoint occurs. Copying only the primary `.db` file bypasses the WAL journal. Restoring without clearing existing `-wal` causes SQLite to replay mismatched WAL logs onto the restored database, producing `database disk image is malformed`.
* Proposed Solution: 
  1. For backup: Use `sqlite3.Connection.backup()` API to automatically coordinate WAL checkpoints.
  2. For restore: Explicitly delete `securescan.db-wal` and `securescan.db-shm` if they exist.
* Status: Open.
* Lessons Learned: File-level copies (`shutil.copy2`) are unsafe for SQLite databases configured in WAL mode without prior truncation checkpoints.

---

### Issue ID: ISSUE-003
* Date: 2026-10-30
* Title: Informational Vulnerability Severity Count Always Displays 0 on Charts
* Environment: PySide6 6.11.1, PyQtGraph 0.14.0
* Context: Dashboard and Analytics pages render vulnerability distribution charts.
* Observed Behavior: The bar for "Info" severity in both the Dashboard chart and Analytics chart remains at 0, even when informational vulnerabilities exist in the database.
* Expected Behavior: Bar height must reflect the count of Informational vulnerabilities.
* Confirmed Root Cause: In [`database/repository.py:get_charts_data()`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/database/repository.py#L552-L558), the dictionary key is stored as `"Informational"`. Both [`dashboard_page.py:196`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/ui/widgets/dashboard_page.py#L196) and [`analytics_page.py:157`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/ui/widgets/analytics_page.py#L157) query `vulns.get("Info", 0)`. The key mismatch always defaults to 0.
* Proposed Solution: Standardize the category name to `"Informational"` or look up `vulns.get("Info") or vulns.get("Informational", 0)`.
* Status: Open.
* Lessons Learned: Dictionary key contracts between the data repository layer and UI charting components must be unified through shared constants.

---

### Issue ID: ISSUE-004
* Date: 2026-10-30
* Title: Unhandled Privilege Failures for Stealth (`-sS`), OS (`-O`), and UDP (`-sU`) Scans
* Environment: Windows 11, Nmap 7.99
* Context: User selects "Stealth Scan", "OS Detection", or "UDP Scan" and clicks "Start Scan" without Administrator rights.
* Exact Error Output:
  ```
  dnet: Failed to open device eth0 / You requested a scan type which requires root privileges.
  ```
* Observed Behavior: Worker crashes into generic `except Exception as e:`, marking the scan as "Failed" with a cryptic raw string.
* Expected Behavior: Application should detect permission restrictions and either alert the user to run as Administrator or provide automatic fallback to non-privileged TCP Connect scans (`-sT`).
* Confirmed Root Cause: Windows raw packet injection (SYN packets, UDP probes, OS fingerprint TCP sequences) via Npcap requires elevated UAC Administrator privileges.
* Proposed Solution: Catch raw-socket permission exceptions from Nmap and provide a user-friendly guidance dialog or auto-fallback to `-sT`.
* Status: Open.
* Lessons Learned: Raw socket operations on Windows must feature permission validation and graceful fallback.

---

### Issue ID: ISSUE-005
* Date: 2026-10-30
* Title: Vulnerability Description Popup Collapses Text Formatting into Single Blob
* Environment: PySide6 6.11.1
* Context: User double-clicks a vulnerability row in [`host_details_page.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/ui/widgets/host_details_page.py#L273-L287).
* Observed Behavior: Title, description, and remediation recommendations collapse into a single unformatted line of text without line breaks.
* Expected Behavior: Clear separation between Title, Description, and Remediation sections.
* Confirmed Root Cause: `QMessageBox.information` string begins with `<b>`, triggering Qt's rich text mode. HTML collapses plain `\n` newlines into single whitespace characters.
* Proposed Solution: Replace `\n\n` with `<br><br>` and `\n` with `<br>`.
* Status: Open.
* Lessons Learned: Qt message boxes treat strings with HTML tags as HTML documents, requiring `<br>` tags rather than newline escape sequences.

---

### Issue ID: ISSUE-006
* Date: 2026-10-30
* Title: Vulnerability Records Duplicate on Scan Re-Run
* Environment: SQLite 3, SQLAlchemy 2.0.51
* Context: User re-runs a scan on an existing target or triggers re-analysis.
* Observed Behavior: `add_vulnerability()` inserts new rows for identical vulnerability titles on the same host, artificially compounding the host's risk score.
* Expected Behavior: If a vulnerability with the same `(host_id, title)` already exists, it should update or skip rather than duplicate.
* Confirmed Root Cause: Missing uniqueness check in `SecureScanRepository.add_vulnerability()`.
* Proposed Solution: Query `Vulnerability` by `(host_id, title)` before creating a new record.
* Status: Open.
* Lessons Learned: Idempotent database insertion methods prevent state compounding during repeated evaluations.

---

## 10. Testing and Validation

| Test ID | Test Description | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| TEST-001 | Python 3.14 module syntax compilation across all 34 source files | All files compile with exit code 0 | All 34 files compiled successfully without syntax errors | Passed |
| TEST-002 | ReportLab PDF compilation and NumberedCanvas page numbering | PDF generated with valid headers, tables, and SHA-256 signature | Report written to `exports/` and registered in DB with exit code 0 | Passed |
| TEST-003 | openpyxl Excel spreadsheet compilation with multi-tab layout | Excel workbook generated with severity color fills | Workbook written to `exports/` with exit code 0 | Passed |
| TEST-004 | Jinja2 HTML5 report generation with embedded CSS styling | HTML document generated with computed SHA-256 digest | HTML file written to `exports/` with exit code 0 | Passed |
| TEST-005 | Global database search query across targets, projects, and hosts | Search returns matching scan records without query error | Returned 38 matching scan records with exit code 0 | Passed |
| TEST-006 | `VulnerabilityAnalyzer.analyze_scan()` execution on historical scan | Analyzer runs across all hosts without session crashes | Crashed with `DetachedInstanceError` on 2nd open port (Issue ISSUE-001 reproduced) | Failed |

---

## 11. Current Project Status

### 11.1 Working Functionality
* Authentication Gateway: Salted SHA-256 password hashing, animated login card, session callback.
* Desktop Shell & Navigation: 10 responsive pages, system CPU/RAM monitor, dark cybersecurity QSS theme.
* Database Persistence: SQLite WAL engine, 13 relational tables, 48 scans, 190 hosts cataloged.
* Report Generation: Multi-format PDF, Excel, and HTML document compilation with cryptographic signatures.
* Global Search & History: Real-time filtering, context menus, project scope organization.

### 11.2 Broken / Compromised Functionality
* Vulnerability Analysis: Silently crashes on multi-port hosts due to session detachment (ISSUE-001).
* Severity Charting: Informational findings display as 0 due to dictionary key mismatch (ISSUE-003).
* Database WAL Backup: Raw file copies miss uncheckpointed WAL frames (ISSUE-002).
* Vulnerability Popups: HTML newline rendering issue collapses text (ISSUE-005).

---

## 12. Pending Tasks and Development Roadmap

### High Priority (Critical & Reliability Fixes)
- [ ] TASK-001: Resolve `DetachedInstanceError` in [`scanner/analyzer.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/scanner/analyzer.py) by eager-loading scan relationships and preserving session integrity.
- [ ] TASK-002: Re-run vulnerability analysis across existing database hosts to backfill the 95 unanalyzed hosts.
- [ ] TASK-003: Implement `sqlite3.backup()` API in [`database/repository.py:backup_database()`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/database/repository.py#L628-L674) and clean WAL files during restore.
- [ ] TASK-004: Fix chart key mismatch for Informational severity in [`dashboard_page.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/ui/widgets/dashboard_page.py#L196) and [`analytics_page.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/ui/widgets/analytics_page.py#L157).
- [ ] TASK-005: Fix HTML newline `<br>` formatting in [`host_details_page.py`](file:///D:/mca%20project/New%20folder/nikto%20+%20namp/ui/widgets/host_details_page.py#L281).
- [ ] TASK-006: Add idempotency check to `add_vulnerability()` to prevent duplicates on scan re-runs.

### Medium Priority (Enhancements)
- [ ] TASK-007: Add Administrator privilege detection and auto-fallback from `-sS` to `-sT` for unprivileged scans.
- [ ] TASK-008: Implement Nikto web scanning worker thread (`scanner/nikto_engine.py`) and connect to Nikto UI tab.

---

## 13. Important Commands and Configuration Reference

### Diagnostic and Verification Commands
```bash
# Verify Python syntax across all modules
python -c "import py_compile, glob; [py_compile.compile(f, doraise=True) for f in glob.glob('/*.py', recursive=True)]; print('Compiled successfully!')"

# Query active SQLite table counts
python -c "import sqlite3; conn = sqlite3.connect('database/securescan.db'); cur = conn.cursor(); print('Scans:', cur.execute('SELECT count(*) FROM scans;').fetchone()[0]); print('Hosts:', cur.execute('SELECT count(*) FROM hosts;').fetchone()[0]); print('Vulns:', cur.execute('SELECT count(*) FROM vulnerabilities;').fetchone()[0])"

# Test PDF, Excel, and HTML report compilers
python -c "from reports.pdf_report import PDFReportGenerator; from reports.excel_report import ExcelReportGenerator; from reports.html_report import HTMLReportGenerator; print('PDF:', PDFReportGenerator.generate(48)); print('Excel:', ExcelReportGenerator.generate(48)); print('HTML:', HTMLReportGenerator.generate(48))"
```

---

## 14. Project Change Log

| Change ID | Date | Description | Files Affected | Verification |
| :--- | :--- | :--- | :--- | :--- |
| CHG-001 | 2026-10-30 | Initialized comprehensive master project documentation under dedicated `info/` folder following Master Prompt specification. | `info/PROJECT_DOCUMENTATION.md` | Verified on disk |
| CHG-002 | 2026-10-30 | Executed complete system audit; cataloged 6 distinct issues (ISSUE-001 through ISSUE-006) and 6 test cases (TEST-001 through TEST-006). | `info/PROJECT_DOCUMENTATION.md` | Verified in database & logs |

---

## 15. Next Steps

1. Implement Fix for ISSUE-001 (`DetachedInstanceError`): Refactor `scanner/analyzer.py` and `database/repository.py` to ensure transactional atomicity.
2. Execute Database Backfill: Run a safe remediation pass to populate missing vulnerabilities for the 95 unanalyzed hosts in `securescan.db`.
3. Patch UI Chart Key & Dialog Bugs: Update `dashboard_page.py`, `analytics_page.py`, and `host_details_page.py`.
4. Upgrade SQLite Backup/Restore: Replace file-level copy with `sqlite3.backup` API.
