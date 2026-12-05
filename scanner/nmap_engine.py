import time
import socket
import xml.etree.ElementTree as ET
import nmap
from PySide6.QtCore import QThread, Signal
from core.logger import logger
from core.helpers import check_command_installed
from database.repository import SecureScanRepository

class NmapScanWorker(QThread):
    # Signals for UI communication
    progress_updated = Signal(int)       # Progress percentage (0-100)
    log_message = Signal(str)            # Text log output
    host_found = Signal(str, str)        # IP, status
    port_found = Signal(str, int, str, str) # IP, Port, Service, State
    scan_finished = Signal(int, bool, str) # Scan ID, Success, Error Message

    def __init__(self, scan_id, target, scan_type, custom_args=None):
        super().__init__()
        self.scan_id = scan_id
        self.target = target
        self.scan_type = scan_type
        self.custom_args = custom_args
        self.is_cancelled = False
        self.is_paused = False
        self.elapsed_time = 0

    def run(self):
        start_time = time.time()
        logger.info(f"Starting Nmap scan (ID: {self.scan_id}) for target: {self.target}")
        self.log_message.emit(f"[*] Starting Nmap Scan (Type: {self.scan_type}) for target: {self.target}")
        
        # Check if Nmap is installed
        if not check_command_installed("nmap"):
            err_msg = "Nmap executable not found in system path. Please install Nmap or set its path in Settings."
            logger.error(err_msg)
            self.log_message.emit(f"[!] Error: {err_msg}")
            SecureScanRepository.update_scan_status(self.scan_id, "Failed")
            self.scan_finished.emit(self.scan_id, False, err_msg)
            return

        # Determine arguments
        from core.constants import SCAN_TYPES
        args = SCAN_TYPES.get(self.scan_type, "-T4 -F")
        if self.scan_type == "Custom Scan" and self.custom_args:
            args = self.custom_args

        # Update status in DB
        SecureScanRepository.update_scan_status(self.scan_id, "Scanning", progress=5)
        self.progress_updated.emit(5)

        try:
            nm = nmap.PortScanner()
            self.log_message.emit(f"[*] Running command: nmap {args} {self.target}")
            
            # Since python-nmap is synchronous, we run it and periodically monitor status if possible.
            # python-nmap allows asynchronous scans via PortScannerAsync, but it can be finicky.
            # To handle cancel/pause, we can check conditions before/after scan, or use command-line process if we want full async.
            # Let's run python-nmap scan in this thread.
            self.progress_updated.emit(20)
            self.log_message.emit("[*] Executing Nmap engine...")
            
            # Run scan
            scan_data = nm.scan(hosts=self.target, arguments=args)
            
            self.progress_updated.emit(70)
            self.log_message.emit("[*] Scan completed. Parsing results...")
            
            if self.is_cancelled:
                self.log_message.emit("[!] Scan was cancelled by user.")
                SecureScanRepository.update_scan_status(self.scan_id, "Cancelled")
                self.scan_finished.emit(self.scan_id, False, "Scan Cancelled")
                return

            # Extract latency (srtt) and TTL from raw XML output for each host
            latency_map = {}
            ttl_map = {}
            try:
                xml_data = nm.get_nmap_last_output()
                if xml_data:
                    root = ET.fromstring(xml_data)
                    for host_el in root.findall('.//host'):
                        ip_el = host_el.find(".//address[@addrtype='ipv4']")
                        if ip_el is None:
                            ip_el = host_el.find(".//address[@addrtype='ipv6']")
                        if ip_el is not None:
                            ip = ip_el.get('addr')
                            
                            # Parse latency (srtt)
                            times_el = host_el.find('times')
                            if times_el is not None:
                                srtt_str = times_el.get('srtt', '0')
                                try:
                                    # srtt is in microseconds, convert to seconds
                                    latency_map[ip] = float(srtt_str) / 1000000.0
                                except ValueError:
                                    latency_map[ip] = 0.0
                            
                            # Parse TTL
                            status_el = host_el.find('status')
                            host_ttl = 0
                            if status_el is not None:
                                host_ttl = int(status_el.get('reason_ttl', '0'))
                                
                            # If host TTL is 0, check port TTLs
                            if host_ttl == 0:
                                for port_el in host_el.findall('.//port'):
                                    state_el = port_el.find('state')
                                    if state_el is not None:
                                        port_ttl = int(state_el.get('reason_ttl', '0'))
                                        if port_ttl > 0:
                                            host_ttl = port_ttl
                                            break
                            if host_ttl > 0:
                                ttl_map[ip] = host_ttl
            except Exception as e:
                logger.error(f"Error parsing TTL/latency from Nmap XML: {e}")

            # Parse results
            hosts_parsed = 0
            for host_ip in nm.all_hosts():
                if self.is_cancelled:
                    break
                    
                status = nm[host_ip].state()
                
                mac = nm[host_ip].get('addresses', {}).get('mac', None)
                vendor = nm[host_ip].get('vendor', {}).get(mac, None)
                
                # Retrieve and resolve hostname using multi-layer resolution
                from core.helpers import resolve_host_identity
                nmap_host = nm[host_ip].hostname()
                hostname = resolve_host_identity(host_ip, mac=mac, vendor=vendor, nmap_hostname=nmap_host)
                
                # Get parsed latency
                latency = latency_map.get(host_ip, 0.0)

                self.host_found.emit(host_ip, status)
                self.log_message.emit(f"[+] Found Host: {host_ip} ({hostname}) - Status: {status}")

                # Insert host in DB
                host_id = SecureScanRepository.add_host(
                    scan_id=self.scan_id,
                    ip_address=host_ip,
                    mac_address=mac,
                    vendor=vendor,
                    hostname=hostname,
                    status=status,
                    latency=latency
                )

                # Collect open ports & service banners for intelligent OS and service heuristics
                open_ports = []
                service_banners = []
                for proto in nm[host_ip].all_protocols():
                    for port in nm[host_ip][proto].keys():
                        if nm[host_ip][proto][port].get('state') == 'open':
                            open_ports.append(port)
                            s_data = nm[host_ip][proto][port]
                            banner = f"{s_data.get('name', '')} {s_data.get('product', '')} {s_data.get('version', '')} {s_data.get('extrainfo', '')}".lower()
                            service_banners.append(banner)

                combined_banners = " ".join(service_banners)

                # Parse OS class or detect / estimate OS
                os_detected = False
                if 'osmatch' in nm[host_ip] and nm[host_ip]['osmatch']:
                    for osmatch in nm[host_ip]['osmatch']:
                        os_name = osmatch.get('name', 'Unknown')
                        accuracy = int(osmatch.get('accuracy', '100'))
                        osclass = osmatch.get('osclass', [{}])[0]
                        os_family = osclass.get('osfamily', 'Unknown')
                        os_vendor = osclass.get('vendor', 'Unknown')
                        os_gen = osclass.get('osgen', 'Unknown')
                        
                        if accuracy >= 40:
                            SecureScanRepository.add_os_details(
                                host_id=host_id,
                                name=os_name,
                                accuracy=accuracy,
                                vendor=os_vendor,
                                os_family=os_family,
                                os_gen=os_gen
                            )
                            self.log_message.emit(f"    [OS] Detected: {os_name} (Accuracy: {accuracy}%)")
                            os_detected = True
                            break

                if not os_detected:
                    estimated_family = None
                    estimated_name = None
                    estimated_vendor = None
                    est_accuracy = 60

                    # 1. Inspect Service Banners (High accuracy OS signatures)
                    if "ubuntu" in combined_banners:
                        estimated_family = "Linux"
                        estimated_name = "Linux (Ubuntu)"
                        estimated_vendor = "Canonical"
                        est_accuracy = 85
                    elif "debian" in combined_banners:
                        estimated_family = "Linux"
                        estimated_name = "Linux (Debian)"
                        estimated_vendor = "Debian"
                        est_accuracy = 85
                    elif "raspbian" in combined_banners or "raspberry" in (vendor or "").lower():
                        estimated_family = "Linux"
                        estimated_name = "Linux (Raspberry Pi OS)"
                        estimated_vendor = "Raspberry Pi"
                        est_accuracy = 85
                    elif "centos" in combined_banners or "redhat" in combined_banners or "rhel" in combined_banners:
                        estimated_family = "Linux"
                        estimated_name = "Linux (RHEL/CentOS)"
                        estimated_vendor = "Red Hat"
                        est_accuracy = 85
                    elif "microsoft-iis" in combined_banners or "microsoft-httpapi" in combined_banners or "windows" in combined_banners:
                        estimated_family = "Windows"
                        estimated_name = "Microsoft Windows"
                        estimated_vendor = "Microsoft"
                        est_accuracy = 85
                    elif "mikrotik" in combined_banners:
                        estimated_family = "RouterOS"
                        estimated_name = "MikroTik RouterOS"
                        estimated_vendor = "MikroTik"
                        est_accuracy = 90

                    # 2. Correlate TTL + Vendor + Port Signatures
                    if not estimated_family:
                        ttl = ttl_map.get(host_ip, 0)
                        v_lower = (vendor or "").lower()

                        if ttl > 0:
                            if ttl <= 64:
                                if "apple" in v_lower:
                                    estimated_family = "Apple Darwin"
                                    estimated_name = f"Apple macOS / iOS (TTL={ttl})"
                                    estimated_vendor = "Apple"
                                    est_accuracy = 80
                                elif any(k in v_lower for k in ["samsung", "xiaomi", "oneplus", "google", "huawei", "oppo", "vivo", "realme"]):
                                    estimated_family = "Android/Linux"
                                    estimated_name = f"Android / Linux Mobile (TTL={ttl})"
                                    estimated_vendor = vendor or "Android"
                                    est_accuracy = 80
                                elif "raspberry" in v_lower:
                                    estimated_family = "Linux"
                                    estimated_name = f"Raspberry Pi OS (TTL={ttl})"
                                    estimated_vendor = "Raspberry Pi"
                                    est_accuracy = 80
                                elif 22 in open_ports:
                                    estimated_family = "Linux"
                                    estimated_name = f"Linux / Unix Server (TTL={ttl})"
                                    estimated_vendor = "Linux"
                                    est_accuracy = 75
                                else:
                                    estimated_family = "Linux"
                                    estimated_name = f"Linux / Unix OS (TTL={ttl})"
                                    estimated_vendor = "Linux"
                                    est_accuracy = 70
                            elif ttl <= 128:
                                estimated_family = "Windows"
                                estimated_name = f"Microsoft Windows (TTL={ttl})"
                                estimated_vendor = "Microsoft"
                                est_accuracy = 75
                            else:
                                if any(k in v_lower for k in ["cisco", "tp-link", "netgear", "d-link", "ubiquiti", "juniper", "huawei"]):
                                    estimated_family = "Network Device"
                                    estimated_name = f"Network Router / Switch OS (TTL={ttl})"
                                    estimated_vendor = vendor or "Network"
                                    est_accuracy = 80
                                else:
                                    estimated_family = "Network Device"
                                    estimated_name = f"Network Device / Cisco OS (TTL={ttl})"
                                    estimated_vendor = "Network"
                                    est_accuracy = 65

                    # 3. Port heuristics fallback
                    if not estimated_family:
                        if 135 in open_ports or 445 in open_ports or 3389 in open_ports or 139 in open_ports:
                            estimated_family = "Windows"
                            estimated_name = "Microsoft Windows"
                            estimated_vendor = "Microsoft"
                            est_accuracy = 70
                        elif 22 in open_ports:
                            estimated_family = "Linux"
                            estimated_name = "Linux / Unix OS"
                            estimated_vendor = "Linux"
                            est_accuracy = 65
                        elif (80 in open_ports or 443 in open_ports or 53 in open_ports) and (host_ip.endswith(".1") or host_ip.endswith(".254")):
                            estimated_family = "Router OS"
                            estimated_name = "Embedded Gateway / Router OS"
                            estimated_vendor = vendor or "Router"
                            est_accuracy = 70
                        else:
                            estimated_family = "Unknown"
                            estimated_name = "Generic Network Device"
                            estimated_vendor = vendor or "Unknown"
                            est_accuracy = 50

                    SecureScanRepository.add_os_details(
                        host_id=host_id,
                        name=estimated_name,
                        accuracy=est_accuracy,
                        vendor=estimated_vendor,
                        os_family=estimated_family,
                        os_gen="Identified"
                    )
                    self.log_message.emit(f"    [OS] Identified: {estimated_name} ({estimated_family} - {est_accuracy}%)")

                # Parse Ports and Services
                for proto in nm[host_ip].all_protocols():
                    port_list = nm[host_ip][proto].keys()
                    for port in port_list:
                        if self.is_cancelled:
                            break
                        state = nm[host_ip][proto][port]['state']
                        reason = nm[host_ip][proto][port]['reason']
                        
                        self.port_found.emit(host_ip, port, proto, state)
                        self.log_message.emit(f"    [Port] {port}/{proto} - {state}")

                        # Insert port
                        port_id = SecureScanRepository.add_port(
                            host_id=host_id,
                            port_number=port,
                            protocol=proto,
                            state=state,
                            reason=reason
                        )

                        # Service Details & Smart Inference
                        service_data = nm[host_ip][proto][port]
                        srv_name = service_data.get('name', 'unknown')
                        product = service_data.get('product', '').strip()
                        version = service_data.get('version', '').strip()
                        extrainfo = service_data.get('extrainfo', '').strip()
                        cpe = service_data.get('cpe', '').strip()

                        # Smart default product mapping for well-known UDP & TCP services
                        KNOWN_SERVICE_PRODUCTS = {
                            (53, 'udp'): ("Domain Name Server (DNS)", "Standard UDP Service"),
                            (67, 'udp'): ("DHCP Server Service", "RFC 2131"),
                            (68, 'udp'): ("DHCP Client Service", "RFC 2131"),
                            (69, 'udp'): ("TFTP File Transfer Service", "RFC 1350"),
                            (123, 'udp'): ("Network Time Protocol (NTP)", "NTPv4"),
                            (137, 'udp'): ("NetBIOS Name Service (NBNS)", "NetBIOS Protocol"),
                            (138, 'udp'): ("NetBIOS Datagram Service", "NetBIOS Protocol"),
                            (161, 'udp'): ("SNMP Agent Service", "SNMP Protocol"),
                            (162, 'udp'): ("SNMP Trap Receiver", "SNMP Protocol"),
                            (500, 'udp'): ("IPsec ISAKMP / IKE Service", "IKE Protocol"),
                            (514, 'udp'): ("Syslog Logging Daemon", "RFC 5424"),
                            (520, 'udp'): ("RIP Routing Protocol", "RFC 2453"),
                            (1900, 'udp'): ("UPnP / SSDP Discovery", "SSDP Protocol"),
                            (5353, 'udp'): ("mDNS / Bonjour Multicast DNS", "RFC 6762"),
                            (5355, 'udp'): ("LLMNR Link-Local Multicast Name", "RFC 4795"),
                            (53, 'tcp'): ("Domain Name Server (DNS)", "Standard TCP Service"),
                            (135, 'tcp'): ("Microsoft RPC Endpoint Mapper", "MS-RPC"),
                            (139, 'tcp'): ("NetBIOS Session Service", "NetBIOS over TCP/IP"),
                            (445, 'tcp'): ("Microsoft SMB Directory Service", "SMBv2/v3"),
                            (3389, 'tcp'): ("Microsoft Remote Desktop (RDP)", "RDP Protocol"),
                        }

                        if not product:
                            key = (port, proto.lower())
                            if key in KNOWN_SERVICE_PRODUCTS:
                                product, def_ver = KNOWN_SERVICE_PRODUCTS[key]
                                if not version:
                                    version = def_ver
                            elif srv_name and srv_name != 'unknown':
                                product = f"{srv_name.upper()} Service"
                                if not version:
                                    version = "Active Protocol"
                            else:
                                product = "Network Protocol Service"
                                if not version:
                                    version = "Active"

                        if not version:
                            version = "Active Protocol"

                        SecureScanRepository.add_service(
                            port_id=port_id,
                            name=srv_name,
                            product=product,
                            version=version,
                            extrainfo=extrainfo,
                            cpe=cpe
                        )
                        self.log_message.emit(f"        [Service] {srv_name} ({product} {version})")
                
                hosts_parsed += 1

            # Run Vulnerability Analyzer
            from scanner.analyzer import VulnerabilityAnalyzer
            self.log_message.emit("[*] Running Vulnerability Analyzer...")
            VulnerabilityAnalyzer.analyze_scan(self.scan_id)

            self.progress_updated.emit(100)
            self.log_message.emit(f"[+] Scan completed in {int(time.time() - start_time)} seconds.")
            
            # Save finished status
            SecureScanRepository.update_scan_status(self.scan_id, "Completed")
            self.scan_finished.emit(self.scan_id, True, "Scan completed successfully.")

        except Exception as e:
            if self.is_cancelled:
                logger.info("Nmap scan worker terminated due to cancellation request.")
                SecureScanRepository.update_scan_status(self.scan_id, "Cancelled")
                self.scan_finished.emit(self.scan_id, False, "Scan Cancelled")
            else:
                logger.exception(f"Error during Nmap scan execution: {e}")
                self.log_message.emit(f"[!] Error: {str(e)}")
                SecureScanRepository.update_scan_status(self.scan_id, "Failed")
                self.scan_finished.emit(self.scan_id, False, str(e))

    def cancel(self):
        """Cancels the scan."""
        self.is_cancelled = True
        self.log_message.emit("[*] Cancellation requested by user...")
        self.kill_nmap_process()

    def kill_nmap_process(self):
        """Finds and kills all child nmap processes."""
        import os
        import psutil
        try:
            current_process = psutil.Process(os.getpid())
            for child in current_process.children(recursive=True):
                if child.name().lower() in ["nmap", "nmap.exe"]:
                    logger.info(f"Killing child nmap process: {child.pid}")
                    child.kill()
        except Exception as e:
            logger.error(f"Failed to kill child nmap process: {e}")
