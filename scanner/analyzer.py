import re
from core.logger import logger
from core.constants import DEFAULT_VULN_SIGNATURES, SEVERITY_CRITICAL, SEVERITY_HIGH, SEVERITY_MEDIUM, SEVERITY_LOW, SEVERITY_INFO
from database.repository import SecureScanRepository
from database.database import get_db_session, close_db_session
from database.models import Scan, Host, Port, Service

class VulnerabilityAnalyzer:
    """Analyzes scan findings and automatically populates vulnerabilities in DB."""

    @staticmethod
    def analyze_scan(scan_id):
        """
        Runs vulnerability rules against hosts and ports discovered in a scan.
        """
        logger.info(f"Analyzing vulnerabilities for Scan ID: {scan_id}")
        session = get_db_session()
        try:
            scan = session.query(Scan).get(scan_id)
            if not scan:
                logger.error(f"Scan ID {scan_id} not found for analysis.")
                return False

            for host in scan.hosts:
                logger.debug(f"Analyzing host: {host.ip_address}")
                # 1. Analyze by Open Ports
                for port in host.ports:
                    if port.state != "open":
                        continue
                        
                    port_num = port.port_number
                    protocol = port.protocol
                    service_name = port.service.name if port.service else "unknown"
                    
                    # Rule-based lookup from constants.py
                    if port_num in DEFAULT_VULN_SIGNATURES:
                        sig = DEFAULT_VULN_SIGNATURES[port_num]
                        
                        # Add vulnerability
                        SecureScanRepository.add_vulnerability(
                            host_id=host.id,
                            title=f"Insecure Protocol Port Open: {sig['name']} (Port {port_num}/{protocol})",
                            description=sig["description"],
                            severity=sig["severity"],
                            cvss_score=VulnerabilityAnalyzer._get_cvss_for_severity(sig["severity"]),
                            recommendation=sig["recommendation"],
                            source="Port Analyzer"
                        )
                        
                    # 2. Analyze Service Versions
                    if port.service:
                        srv = port.service
                        product = srv.product or ""
                        version = srv.version or ""
                        
                        # Keyword searches in service name/product for general vulnerability categorization
                        full_service_text = f"{service_name} {product} {version}".lower()
                        
                        # Check for outdated / vulnerable components
                        if any(k in full_service_text for k in ["outdated", "deprecated", "vulnerable", "old"]):
                            SecureScanRepository.add_vulnerability(
                                host_id=host.id,
                                title=f"Outdated Service Running: {srv.name}",
                                description=f"The service '{srv.name}' running '{srv.product} {srv.version}' appears to be outdated.",
                                severity=SEVERITY_MEDIUM,
                                cvss_score=5.5,
                                recommendation=f"Upgrade {srv.product} to the latest secure stable version.",
                                source="Version Analyzer"
                            )
                            
                        # Check for weak crypto (SSL/TLS issues)
                        if "ssl" in full_service_text or "tls" in full_service_text:
                            # If SSH or web server TLS 1.0, etc.
                            pass

                # 3. Analyze OS Details
                for os_info in host.operating_systems:
                    os_name = os_info.name.lower()
                    if any(x in os_name for x in ["windows 7", "windows xp", "windows server 2008", "windows server 2003"]):
                        SecureScanRepository.add_vulnerability(
                            host_id=host.id,
                            title="End-of-Life (EOL) Operating System Detected",
                            description=f"Host is running {os_info.name}, which has reached End-of-Life (EOL) and receives no security updates.",
                            severity=SEVERITY_CRITICAL,
                            cvss_score=10.0,
                            recommendation="Upgrade the host to a supported operating system (e.g. Windows 10/11 or Windows Server 2022).",
                            source="OS Analyzer"
                        )
                    elif "linux" in os_name and any(x in os_name for x in ["kernel 2.6", "kernel 3."]):
                        SecureScanRepository.add_vulnerability(
                            host_id=host.id,
                            title="Outdated Linux Kernel Detected",
                            description=f"Host is running an old Linux kernel: {os_info.name}",
                            severity=SEVERITY_HIGH,
                            cvss_score=7.5,
                            recommendation="Update the Linux kernel and apply system security patches.",
                            source="OS Analyzer"
                        )

            logger.info(f"Vulnerability analysis completed for Scan ID: {scan_id}")
            return True
        except Exception as e:
            logger.error(f"Error analyzing vulnerabilities: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def _get_cvss_for_severity(severity):
        """Map severity labels to approximate base CVSS scores."""
        mapping = {
            SEVERITY_CRITICAL: 9.5,
            SEVERITY_HIGH: 8.0,
            SEVERITY_MEDIUM: 5.5,
            SEVERITY_LOW: 2.5,
            SEVERITY_INFO: 0.0
        }
        return mapping.get(severity, 0.0)
