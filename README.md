# SecureScan Pro
### Enterprise Desktop Vulnerability Assessment System (MCA Final Year Project)

---

## 🛡️ Project Overview

**SecureScan Pro** is a professional desktop-based Vulnerability Assessment System developed in Python. The system leverages the advanced network scanning capabilities of **Nmap** to provide a cohesive, modern cybersecurity auditing application.

It is designed with a modern dark theme inspired by industrial tools like Wazuh, Elastic Security, and CrowdStrike Falcon. Rather than functioning as a simple terminal wrapper, SecureScan Pro implements a robust SQLite relational database managed via SQLAlchemy ORM, a visual analytics dashboard using PyQtGraph, an automated vulnerability risk scorer, system audit logs, configurations backup and restore functions, and a cryptographic reporting engine producing HTML, Excel, and signed PDF documents.

---

## 🛠️ Technology Stack

- **Core Language:** Python 3.12+
- **GUI Engine:** PySide6 (Qt for Python)
- **Database Engine & ORM:** SQLite 3, SQLAlchemy ORM
- **Scanning Frameworks:** python-nmap
- **Charting & Plotting:** PyQtGraph
- **Reporting Engine:** ReportLab, Jinja2, OpenPyXL
- **Utilities:** psutil, pandas, threading, logging, hashlib

---

## 🏗️ Clean Architecture

SecureScan Pro follows Clean Architecture standards to enforce strict separation of concerns:

```
SecureScan-Pro/
├── app/
│   └── main.py              # Main Application bootstrap and global crash recovery handler
├── core/
│   ├── config.py            # JSON settings manager (settings.json)
│   ├── constants.py         # Styling specifications, scan commands, and port signatures
│   ├── helpers.py           # Target validation regex, system metrics tracker, hash checkers
│   └── logger.py            # Rotating logging handler (logs/securescan.log)
├── database/
│   ├── database.py          # SQLite engine connections and WAL pragma configurations
│   ├── models.py            # Relational database models (SQLAlchemy Base declaration)
│   └── repository.py        # Database operations manager (Repository Design Pattern)
├── scanner/
│   ├── analyzer.py          # Port risk score calculator and CVE mapping rules
│   └── nmap_engine.py       # Background worker thread executing python-nmap engine
├── ui/
│   ├── resources/
│   │   └── styles.py        # Central dark theme QSS stylesheet specs
│   ├── windows/
│   │   └── main_window.py   # Shell layout, navigation bar, top system performance status
│   └── widgets/
│       ├── about_page.py    # Tech stack specifications and academic metadata
│       ├── analytics_page.py# 2x2 grids of PyQtGraph distribution charts
│       ├── dashboard_page.py# Metric summary cards and timeline graphs
│       ├── help_page.py     # Reference manual detailing scan types and CVE tables
│       ├── history_page.py  # Scan archive with context menus, duplication, and search bars
│       ├── host_details.py  # Tabbed open ports, vulnerabilities lists, and risk levels
│       ├── logs_page.py     # System audit trail logs filter
│       ├── projects_page.py # Project scopes inventory creator
│       └── settings_page.py # Tools paths configurations, backups and restore utilities
├── reports/
│   ├── excel_report.py      # Multi-sheet spreadsheet compiler (openpyxl)
│   ├── html_report.py       # Rendered HTML5 report template (Jinja2)
│   └── pdf_report.py        # Cryptographically signed letter reports (ReportLab)
├── logs/                    # Folder containing rotating securescan.log
├── exports/                 # Output directory for exported reports (PDF, HTML, Excel)
└── backups/                 # Output directory for database backups (.db)
```

---

## 📊 System Diagrams

### 1. Architecture Flow Diagram
The multi-tier structure of the application isolates UI interactions, scanner operations, database persistence, and document compiling:

```mermaid
graph TD
    A[app/main.py Launcher] --> B[ui/windows/main_window.py Shell]
    B --> C[ui/widgets Pages]
    C --> D[scanner/nmap_engine.py]
    C --> E[reports/pdf_report.py, html_report.py, excel_report.py]
    D --> F[database/repository.py]
    E --> F
    F --> G[SQLAlchemy ORM Layer]
    G --> H[(SQLite Database securescan.db)]
    C --> I[core/ helpers, config, constants, logger]
```

### 2. Entity-Relationship (ER) Diagram
This database schema implements relationships, cascade deletes, and constraints to ensure data integrity:

```mermaid
erDiagram
    PROJECTS ||--o{ TARGETS : "monitors"
    PROJECTS ||--o{ SCANS : "groups"
    TARGETS ||--o{ SCANS : "defines"
    SCANS ||--o{ HOSTS : "contains"
    SCANS ||--o{ REPORTS : "generates"
    HOSTS ||--o{ PORTS : "listens"
    HOSTS ||--o{ OPERATING_SYSTEMS : "identifies"
    HOSTS ||--o{ VULNERABILITIES : "exposes"
    PORTS ||--|| SERVICES : "maps"

    PROJECTS {
        int id PK
        string name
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
        datetime created_at
    }
    HOSTS {
        int id PK
        int scan_id FK
        string ip_address
        string hostname
        string status
        float risk_score
        float latency
    }
    PORTS {
        int id PK
        int host_id FK
        int port_number
        string protocol
        string state
    }
    SERVICES {
        int id PK
        int port_id FK
        string name
        string product
        string version
    }
    VULNERABILITIES {
        int id PK
        int host_id FK
        string title
        string severity
        float cvss_score
        text recommendation
        string source
    }
    REPORTS {
        int id PK
        int scan_id FK
        string file_name
        string file_path
        string file_type
        string digital_signature
    }
```

### 3. Class Diagram
The core controller classes coordinate scanning workflows, database mappings, and user interface panels:

```mermaid
classDiagram
    class MainWindow {
        +QStackedWidget stacked_pages
        +QTimer metrics_timer
        +switch_page(page_id)
        +show_host_details_page(scan_id)
        +refresh_data()
    }
    class NmapScanWorker {
        +int scan_id
        +string target
        +string scan_type
        +Signal progress_updated
        +Signal log_message
        +Signal host_found
        +Signal port_found
        +run()
        +cancel()
    }
    class SecureScanRepository {
        +log_audit(action, message, severity)
        +get_or_create_project(name, description)
        +create_scan(project_id, target, target_type, scan_type)
        +add_host(scan_id, ip, mac, vendor, hostname, status)
        +add_vulnerability(host_id, title, description, severity, cvss_score)
        +backup_database()
        +restore_database(file_path)
    }
    class PDFReportGenerator {
        +generate(scan_id, filename)
    }

    MainWindow *-- NmapScanWorker : triggers
    NmapScanWorker ..> SecureScanRepository : updates database
    MainWindow ..> PDFReportGenerator : invokes
```

### 4. Sequence Diagram (Port Scan Flow)
The sequence of operations illustrates the asynchronous, non-blocking execution flow of a network scan task:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as ScanPage Panel
    participant W as NmapScanWorker Thread
    participant N as Nmap Binary
    participant DB as SQLite DB
    participant A as VulnerabilityAnalyzer
 
    User->>UI: Enter Target IP & Click 'Start Scan'
    UI->>DB: create_scan(project_id, target, ...)
    DB-->>UI: Return scan_id
    UI->>W: start() Thread
    W->>UI: Emit 'Scanning' status signal
    W->>N: Execute subprocess / python-nmap
    loop Scan Execution
        N-->>W: Discovered hosts & ports stream
        W->>UI: Emit host_found / port_found signals
        W->>DB: add_host(), add_port(), add_service()
        UI->>User: Display live log text & progress increment
    end
    N-->>W: Scan Completed
    W->>A: analyze_scan(scan_id)
    A->>DB: Match rules & add_vulnerability()
    A-->>W: Analysis Finished
    W->>DB: update_scan_status(scan_id, 'Completed')
    W->>UI: Emit scan_finished signal
    UI->>User: Display 'Scan Completed' alert dialog
```

### 5. Use Case Diagram
Describes user interactions with SecureScan Pro modules:

```mermaid
left arrow direction
rect Security Engineer
  usecase UC1 as "Manage Scan Projects"
  usecase UC2 as "Validate Target Formats"
  usecase UC3 as "Execute Nmap Network Scan"
  usecase UC4 as "Review Analytical Distribution Charts"
  usecase UC5 as "Review Scan History"
  usecase UC6 as "Compile signed PDF/Excel Reports"
  usecase UC7 as "Backup & Restore Database"
end

User --> UC1
User --> UC2
User --> UC3
User --> UC4
User --> UC5
User --> UC6
User --> UC7
```

---

## 🚀 Installation & Configuration

### Prerequisites
1. **Python 3.12+**
2. **Nmap CLI utility** (Nmap must be installed on your operating system and added to your system environment variable `PATH`. Alternatively, configure its absolute path in the application Settings).
   - [Download Nmap for Windows](https://nmap.org/download.html)

### Installation Steps
1. Clone or copy the project files to a directory on your machine.
2. Open a command terminal in the project root directory.
3. Install required Python packages using pip:
   ```bash
   pip install PySide6 pyqtgraph reportlab openpyxl jinja2 python-nmap psutil pandas
   ```
4. Launch the application:
   ```bash
   python app/main.py
   ```

---

## 📖 User Manual & Operational Flow

1. **Dashboard Overview:** Upon startup, you will see the system performance stats (CPU and RAM usage) loading in the top right. The main view displays metric count boxes (Total Scans, Live Hosts, Open Ports, Critical Risks) and interactive distribution graphs.
2. **Projects Setup:** Navigate to `Projects Manager`. Enter a unique name and optional description to configure your workspace scope, then click `Create Project Entity`.
3. **Running an Nmap Scan:**
   - Go to `Nmap Port Scan`.
   - Select your target project scope.
   - Enter your target IP or domain in the target field (e.g. `scanme.nmap.org`). The input will validate automatically.
   - Select a scan type (e.g., `Quick Scan` or `OS Detection`).
   - Click `Start Scan`. The terminal panel on the right will output standard diagnostic messages, and discovered hosts/ports will list in real-time.
4. **Reviewing Results & Risk Scores:**
   - Go to `Scan History`. Here you can search target names or project descriptions.
   - Double-click a row to open the `Host Assessment Disclosures` detail panel.
   - Review computed host risk scores (0.0 to 10.0) and inspect ports, service versions, and identified vulnerabilities alongside actionable recommendations.
5. **Compiling Reports:**
   - Select a row in the history table.
   - Click `Generate Report`.
   - Choose your format (PDF, Excel, HTML).
   - Documents are signed with a digital SHA-256 hash verifying integrity. You can inspect or open these files from the `Report Archive` page.
6. **Backups and Maintenance:**
   - Go to `Preferences`.
   - Under `Database Management`, click `Create Database Backup` to back up current files.
   - To restore, select a previous file in the table and click `Restore Selected Backup`.

---

## 💻 Developer Manual & Extension Guides

### Adding New Scan Engines (e.g., OWASP ZAP or Masscan)
To add a new scanning engine without modifying core pages logic:
1. **Extend Database Models (`database/models.py`):**
   Add a specific results table if required, linking it to the `Scan` table using a Foreign Key:
   ```python
   class ZapResult(Base):
       __tablename__ = 'zap_results'
       id = Column(Integer, primary_key=True)
       scan_id = Column(Integer, ForeignKey('scans.id', ondelete='CASCADE'), nullable=False)
       alert = Column(String(255))
       risk = Column(String(20))
       recommendation = Column(Text)
       scan = relationship("Scan", back_populates="zap_results")
   ```
2. **Implement Worker Thread (`scanner/zap_engine.py`):**
   Create a new subclass of `QThread` mimicking `NmapScanWorker`, capturing outputs and saving them to the database repository.
3. **Register Scan Type in Constants (`core/constants.py`):**
   Add the new scan type identifier under default scan configs.
4. **Add UI Configuration Panel:**
   Create a widget inside `ui/widgets/` for configurations and add it to `stacked_pages` in `main_window.py`.
