import os
import re
import socket
import subprocess
import shutil
import hashlib
import psutil
from datetime import datetime
from urllib.parse import urlparse
from core.logger import logger
from core.config import config

def is_valid_ip(ip_str):
    """Validates IPv4 or IPv6 format."""
    try:
        socket.inet_pton(socket.AF_INET, ip_str)
        return True
    except socket.error:
        try:
            socket.inet_pton(socket.AF_INET6, ip_str)
            return True
        except socket.error:
            return False

def is_valid_cidr(cidr_str):
    """Validates CIDR block representation (e.g. 192.168.1.0/24)."""
    parts = cidr_str.split('/')
    if len(parts) != 2:
        return False
    ip, mask = parts
    if not is_valid_ip(ip):
        return False
    try:
        m = int(mask)
        return 0 <= m <= 32
    except ValueError:
        return False

def is_valid_ip_range(range_str):
    """Validates IP range format (e.g. 192.168.1.1-192.168.1.50 or 192.168.1.1-50)."""
    # Pattern 1: 192.168.1.1-192.168.1.50
    pattern1 = r"^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})-(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})$"
    # Pattern 2: 192.168.1.1-50
    pattern2 = r"^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})-(\d{1,3})$"
    
    match1 = re.match(pattern1, range_str)
    if match1:
        ip1, ip2 = match1.groups()
        return is_valid_ip(ip1) and is_valid_ip(ip2)
        
    match2 = re.match(pattern2, range_str)
    if match2:
        ip1, offset = match2.groups()
        if not is_valid_ip(ip1):
            return False
        try:
            val = int(offset)
            return 1 <= val <= 255
        except ValueError:
            return False
            
    return False

def is_valid_hostname(hostname):
    """Validates a hostname (RFC 1123)."""
    if len(hostname) > 255:
        return False
    if hostname[-1] == ".":
        hostname = hostname[:-1] # strip exactly one dot from the right end of a fully qualified domain name
    allowed = re.compile(r"(?!-)[A-Z\d-]{1,63}(?<!-)$", re.IGNORECASE)
    return all(allowed.match(x) for x in hostname.split("."))

def is_valid_url(url_str):
    """Validates URL format."""
    try:
        result = urlparse(url_str)
        return all([result.scheme, result.netloc])
    except ValueError:
        return False

def validate_target(target):
    """
    Validates if the target input is a valid IP, CIDR, Range, Hostname or URL.
    Returns: (type, cleaned_value) or (None, None)
    """
    target = target.strip()
    if not target:
        return None, None
        
    if is_valid_ip(target):
        return "IP", target
    elif is_valid_cidr(target):
        return "CIDR", target
    elif is_valid_ip_range(target):
        return "RANGE", target
    elif is_valid_url(target):
        return "URL", target
    elif is_valid_hostname(target):
        return "HOSTNAME", target
        
    return None, None

def get_system_metrics():
    """Returns system usage (CPU, RAM, Disk)."""
    try:
        cpu = psutil.cpu_percent(interval=None)
        memory = psutil.virtual_memory().percent
        disk = psutil.disk_usage('/').percent
        return {
            "cpu": cpu,
            "memory": memory,
            "disk": disk
        }
    except Exception as e:
        logger.error(f"Error fetching system metrics: {e}")
        return {"cpu": 0, "memory": 0, "disk": 0}

def check_command_installed(command_name):
    """Checks if a command is available in system PATH or default Windows installation folders."""
    if shutil.which(command_name) is not None:
        return True
    common_paths = [
        r"C:\Program Files (x86)\Nmap\nmap.exe",
        r"C:\Program Files\Nmap\nmap.exe"
    ]
    for p in common_paths:
        if os.path.exists(p) and command_name.lower() in p.lower():
            return True
    return False


def get_tool_version(command_name, version_arg="--version"):
    """Gets version of a CLI command if installed."""
    if not check_command_installed(command_name):
        return "Not Installed"
    try:
        result = subprocess.run([command_name, version_arg], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=5)
        # Capture first line
        out = result.stdout.strip() or result.stderr.strip()
        if out:
            return out.split('\n')[0]
        return "Installed (Version Unknown)"
    except Exception as e:
        logger.error(f"Error checking version of {command_name}: {e}")
        return "Error checking version"

def calculate_risk_score(vulnerabilities):
    """
    Calculates a host risk score between 0.0 and 10.0 based on severity profile.
    Formula: Risk score increases with severe findings, capped at 10.0.
    """
    if not vulnerabilities:
        return 0.0
        
    weight = {
        "Critical": 10.0,
        "High": 8.0,
        "Medium": 5.0,
        "Low": 2.0,
        "Informational": 0.5
    }
    
    score = 0.0
    critical_count = 0
    high_count = 0
    medium_count = 0
    low_count = 0
    
    for v in vulnerabilities:
        if isinstance(v, dict):
            sev = v.get("severity", "Informational")
        else:
            sev = getattr(v, "severity", "Informational")
            
        if sev == "Critical":
            critical_count += 1
        elif sev == "High":
            high_count += 1
        elif sev == "Medium":
            medium_count += 1
        elif sev == "Low":
            low_count += 1
            
    # Base calculation
    if critical_count > 0:
        score = 8.5 + (critical_count * 0.3)
    elif high_count > 0:
        score = 6.5 + (high_count * 0.3)
    elif medium_count > 0:
        score = 4.0 + (medium_count * 0.3)
    elif low_count > 0:
        score = 1.5 + (low_count * 0.2)
    else:
        score = 0.5
        
    return min(10.0, round(score, 1))

def generate_digital_signature(data_bytes):
    """Generates a SHA-256 digital signature hash for security reports."""
    sha = hashlib.sha256()
    sha.update(data_bytes)
    return sha.hexdigest()

def format_datetime(dt):
    """Formats a datetime object to a standardized string format."""
    if not dt:
        return ""
    if isinstance(dt, str):
        return dt
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def clean_vendor_name(vendor_str):
    """Cleans raw IEEE MAC vendor strings into concise, readable device labels."""
    if not vendor_str or vendor_str.strip().lower() in ["unknown", "n/a", "none", ""]:
        return None
        
    v = vendor_str.strip()
    
    # Common manufacturer normalizations
    mappings = [
        ("Apple", "Apple Device"),
        ("Samsung", "Samsung Device"),
        ("Xiaomi", "Xiaomi Device"),
        ("OnePlus", "OnePlus Device"),
        ("Google", "Google Device"),
        ("Huawei", "Huawei Device"),
        ("Oppo", "Oppo Device"),
        ("Vivo", "Vivo Device"),
        ("Realme", "Realme Device"),
        ("Intel", "Intel System"),
        ("Dell", "Dell Computer"),
        ("HP", "HP Device"),
        ("Hewlett-Packard", "HP Device"),
        ("Lenovo", "Lenovo Computer"),
        ("ASUSTek", "ASUS Device"),
        ("Asus", "ASUS Device"),
        ("Acer", "Acer Computer"),
        ("Microsoft", "Microsoft Device"),
        ("Raspberry Pi", "Raspberry Pi"),
        ("TP-Link", "TP-Link Device"),
        ("Netgear", "Netgear Device"),
        ("D-Link", "D-Link Device"),
        ("Cisco", "Cisco Network Device"),
        ("Ubiquiti", "Ubiquiti UniFi Device"),
        ("MikroTik", "MikroTik Router"),
        ("Espressif", "IoT / ESP Device"),
        ("Amazon", "Amazon Device (Echo/Fire)"),
        ("Roku", "Roku Device"),
        ("Sony", "Sony Device"),
        ("LG", "LG Electronics Device"),
        ("Philips", "Philips Smart Device"),
    ]
    
    for key, label in mappings:
        if key.lower() in v.lower():
            return label
            
    # Clean up corporate suffixes
    clean = re.sub(r",?\s*(Inc\.?|Corp\.?|Corporation|Co\.,?\s*Ltd\.?|LLC|Technologies|Electronics|Communication|Technology)\b.*$", "", v, flags=re.IGNORECASE).strip()
    if clean:
        return f"{clean} Device"
    return v

def query_netbios_name(ip_address, timeout=0.6):
    """
    Attempts to retrieve NetBIOS computer name using pure UDP NBNS query (port 137).
    Works across Windows and Samba/Linux systems without requiring external binaries.
    """
    try:
        # NetBIOS Name Query packet: Node Status Request (*)
        # Transaction ID (0x8000), Flags (0x0000), Questions (1), Answer RRs (0), Authority RRs (0), Additional RRs (0)
        # Encoded name '*' (CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA)
        nbns_query = (
            b"\x80\x00\x00\x00\x00\x01\x00\x00\x00\x00\x00\x00"
            b"\x20CKAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\x00"
            b"\x00\x21\x00\x01"
        )
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(timeout)
        sock.sendto(nbns_query, (ip_address, 137))
        
        data, _ = sock.recvfrom(1024)
        sock.close()
        
        # Parse NetBIOS response
        # Header is 12 bytes, followed by question/answer structures
        if len(data) > 56:
            num_names = data[56]
            offset = 57
            for _ in range(num_names):
                if offset + 18 <= len(data):
                    raw_name = data[offset:offset+15].decode('ascii', errors='ignore').strip()
                    name_type = data[offset+15]
                    # Type 0x00 is Workstation / Computer name
                    # Type 0x20 is Server Service
                    if raw_name and raw_name != "*" and not raw_name.startswith("__MSBROWSE__"):
                        # If standard computer name (Type 0x00 or 0x20)
                        if name_type in (0x00, 0x20):
                            return raw_name
                    offset += 18
    except Exception:
        pass
        
    # Windows native nbtstat fallback
    if os.name == 'nt':
        try:
            res = subprocess.run(
                ["nbtstat", "-A", ip_address],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=1.0,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            for line in res.stdout.splitlines():
                if "<00>" in line and ("UNIQUE" in line or "Registered" in line):
                    parts = line.split()
                    if parts and parts[0] != "WORKGROUP":
                        return parts[0].strip()
        except Exception:
            pass

    return None

def resolve_host_identity(ip, mac=None, vendor=None, nmap_hostname=None):
    """
    Robust multi-tier hostname and device identity resolver:
    1. Check Nmap-provided hostname
    2. Query reverse DNS (PTR record) via socket
    3. Query Windows/Samba NetBIOS computer name
    4. Smart MAC Vendor device identification
    5. Clean fallback label (Never returns empty or raw 'N/A')
    """
    # 1. Check if Nmap found a valid hostname
    if nmap_hostname and nmap_hostname.strip() and nmap_hostname.strip().lower() not in ["n/a", "unknown", "none"]:
        return nmap_hostname.strip()
        
    # 2. Query NetBIOS name (High precision for Windows & LAN devices)
    nb_name = query_netbios_name(ip)
    if nb_name:
        return nb_name
        
    # 3. Query Reverse DNS via standard socket
    try:
        rdns_name, _, _ = socket.gethostbyaddr(ip)
        if rdns_name and rdns_name != ip and not rdns_name.endswith(".in-addr.arpa") and not rdns_name.startswith("ip-"):
            return rdns_name
    except Exception:
        pass
        
    # 4. Fallback to Clean MAC Vendor device identity
    clean_v = clean_vendor_name(vendor)
    if clean_v:
        return clean_v
        
    # 5. Fallback representation with IP
    return f"Device ({ip})"

def create_card_title(text, parent=None):
    """Helper to create a styled card title label for PySide6."""
    from PySide6.QtWidgets import QLabel
    lbl = QLabel(text, parent)
    lbl.setObjectName("CardTitle")
    lbl.setProperty("class", "CardTitle")
    return lbl

def hash_password(password: str) -> str:
    """Hashes a password with SHA-256 and salt for secure user authentication."""
    salt = "securescan_pro_v1_salt_"
    return hashlib.sha256((salt + password).encode('utf-8')).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Verifies a plain password against the stored SHA-256 hash."""
    if not password or not hashed:
        return False
    return hash_password(password) == hashed

