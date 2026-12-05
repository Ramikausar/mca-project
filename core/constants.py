# Application Constants

APP_NAME = "SecureScan Pro"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Enterprise Desktop Vulnerability Assessment System"
DEVELOPER = "MCA Final Year Project"

# Styles & Themes (Dark Theme Specs)
THEME_DARK = {
    "primary": "#0B1120",      # Deep dark blue/gray background
    "secondary": "#111827",    # Dark slate card/sidebar background
    "accent": "#00E5FF",       # Neon cyan for primary actions/highlights
    "accent_hover": "#00B2CC", # Darker neon cyan for hover states
    "danger": "#EF4444",       # Red for critical findings
    "warning": "#F59E0B",      # Orange for warning/medium findings
    "info": "#3B82F6",         # Blue for informational findings
    "success": "#10B981",      # Green for clean/safe findings
    "text_primary": "#F9FAFB",  # Near white text
    "text_secondary": "#9CA3AF",# Light gray text
    "border": "#1F2937",       # Slate border color
    "card_bg": "rgba(17, 24, 39, 0.7)", # Semi-transparent card bg for glassmorphic effect
    "card_radius": "18px"
}

# Scan Configurations
SCAN_TYPES = {
    "Quick Scan": "-T4 -F -sV --version-light",
    "Full Scan": "-T4 -p- -sV",
    "Stealth Scan": "-T4 -sS -Pn",
    "Version Detection": "-T4 -sV --version-intensity 5",
    "OS Detection": "-T4 -O --osscan-guess -sV --version-light",
    "Aggressive Scan": "-T4 -A",
    "UDP Scan": "-T4 -sU -sV --version-light -F",
    "Custom Scan": ""
}

# Vulnerability Severity Levels
SEVERITY_CRITICAL = "Critical"
SEVERITY_HIGH = "High"
SEVERITY_MEDIUM = "Medium"
SEVERITY_LOW = "Low"
SEVERITY_INFO = "Informational"

# Default Ports & Services Signatures for vulnerability analyzer
DEFAULT_VULN_SIGNATURES = {
    21: {
        "name": "FTP",
        "severity": SEVERITY_HIGH,
        "description": "File Transfer Protocol is inherently insecure. Port 21 is open.",
        "recommendation": "Disable FTP if not required. If necessary, replace it with SFTP (SSH File Transfer Protocol) or FTPS (FTP over SSL/TLS) to encrypt control and data channels."
    },
    22: {
        "name": "SSH",
        "severity": SEVERITY_MEDIUM,
        "description": "SSH service is accessible from the network.",
        "recommendation": "Restrict access to trusted IP addresses using firewall rules. Disable root login in sshd_config and enforce public key authentication instead of password logins."
    },
    23: {
        "name": "Telnet",
        "severity": SEVERITY_CRITICAL,
        "description": "Telnet is unencrypted and transmits credentials in cleartext.",
        "recommendation": "Immediately disable and uninstall the Telnet service. Replace with SSH for secure, encrypted remote command-line access."
    },
    25: {
        "name": "SMTP",
        "severity": SEVERITY_LOW,
        "description": "Mail transfer service detected.",
        "recommendation": "Ensure the SMTP server is configured to block open relays. Enforce TLS/SSL for server-to-server and client-to-server communication."
    },
    53: {
        "name": "DNS",
        "severity": SEVERITY_LOW,
        "description": "DNS Server is running on port 53.",
        "recommendation": "Disable DNS zone transfers (AXFR) to external clients to prevent network mapping. Keep DNS software updated to patch vulnerabilities like cache poisoning."
    },
    80: {
        "name": "HTTP",
        "severity": SEVERITY_LOW,
        "description": "Unencrypted web server detected on port 80.",
        "recommendation": "Enforce HTTPS (port 443) using SSL/TLS certificates. Configure HSTS (HTTP Strict Transport Security) to force browsers to connect securely."
    },
    110: {
        "name": "POP3",
        "severity": SEVERITY_HIGH,
        "description": "POP3 protocol transmits passwords in cleartext.",
        "recommendation": "Disable plain POP3 on port 110. Enforce POP3S (POP3 over SSL/TLS) on port 995."
    },
    135: {
        "name": "MS RPC",
        "severity": SEVERITY_MEDIUM,
        "description": "Microsoft RPC endpoint mapper is open.",
        "recommendation": "Block port 135 at the perimeter firewall. Limit MS-RPC access to trusted internal hosts for management purposes only."
    },
    139: {
        "name": "NetBIOS",
        "severity": SEVERITY_HIGH,
        "description": "NetBIOS session service is accessible.",
        "recommendation": "Block ports 137, 138, and 139 at the network perimeter. Disable NetBIOS over TCP/IP if SMB is the preferred file sharing method."
    },
    443: {
        "name": "HTTPS",
        "severity": SEVERITY_INFO,
        "description": "Secure web server detected on port 443.",
        "recommendation": "Ensure SSL/TLS configuration disables weak protocols (SSLv3, TLS 1.0, TLS 1.1) and enforces modern, secure ciphers (TLS 1.2 or TLS 1.3)."
    },
    445: {
        "name": "SMB",
        "severity": SEVERITY_HIGH,
        "description": "Microsoft SMB (Server Message Block) directory service is active.",
        "recommendation": "Enforce SMB signing and SMBv3 encryption. Block port 445 at the network boundary to prevent remote exploitation (e.g., WannaCry, EternalBlue)."
    },
    1433: {
        "name": "MSSQL",
        "severity": SEVERITY_HIGH,
        "description": "Microsoft SQL Server is listening on port 1433.",
        "recommendation": "Do not expose SQL Server to the internet. Bind to local interface, change default port, and enforce strong password policies."
    },
    3306: {
        "name": "MySQL",
        "severity": SEVERITY_HIGH,
        "description": "MySQL database server port is accessible.",
        "recommendation": "Restrict MySQL access to local loopback (127.0.0.1) or allow only authorized application server IPs. Enforce encrypted connections."
    },
    3389: {
        "name": "RDP",
        "severity": SEVERITY_HIGH,
        "description": "Remote Desktop Protocol (RDP) service is running.",
        "recommendation": "Restrict access to trusted IPs, change the default port, enforce multi-factor authentication (MFA), and configure Network Level Authentication (NLA)."
    },
    8080: {
        "name": "HTTP-Proxy / Alt-HTTP",
        "severity": SEVERITY_MEDIUM,
        "description": "Alternative HTTP/Proxy server running on port 8080.",
        "recommendation": "Review default configurations and administrator consoles. Ensure password protection is active for administrative panels (e.g., Tomcat manager)."
    }
}
