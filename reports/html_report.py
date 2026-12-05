import os
from datetime import datetime
from pathlib import Path
from jinja2 import Template
from core.config import config
from core.helpers import generate_digital_signature
from database.repository import SecureScanRepository
from core.logger import logger

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>SecureScan Pro - Vulnerability Assessment Report</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #0B1120;
            color: #F9FAFB;
            margin: 0;
            padding: 0;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 40px 20px;
        }
        header {
            border-bottom: 2px solid #00E5FF;
            padding-bottom: 20px;
            margin-bottom: 40px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .logo-area h1 {
            color: #00E5FF;
            margin: 0;
            font-size: 28px;
            letter-spacing: 1px;
        }
        .logo-area span {
            color: #9CA3AF;
            font-size: 14px;
        }
        .meta-area {
            text-align: right;
            color: #9CA3AF;
            font-size: 14px;
        }
        .card {
            background-color: #111827;
            border: 1px solid #1F2937;
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 30px;
        }
        .card-title {
            color: #00E5FF;
            font-size: 18px;
            margin-top: 0;
            margin-bottom: 20px;
            border-left: 4px solid #00E5FF;
            padding-left: 10px;
        }
        .grid-3 {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
        }
        .metric-card {
            background: linear-gradient(135deg, #111827 0%, #1F2937 100%);
            border: 1px solid #374151;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
        }
        .metric-value {
            font-size: 36px;
            font-weight: bold;
            color: #F9FAFB;
            margin: 10px 0;
        }
        .metric-value.critical { color: #EF4444; }
        .metric-value.high { color: #F59E0B; }
        .metric-value.medium { color: #3B82F6; }
        .metric-value.low { color: #10B981; }
        
        .metric-label {
            color: #9CA3AF;
            font-size: 14px;
            text-transform: uppercase;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }
        th, td {
            padding: 12px 15px;
            text-align: left;
            border-bottom: 1px solid #1F2937;
        }
        th {
            background-color: #1F2937;
            color: #00E5FF;
            font-weight: 600;
        }
        tr:hover {
            background-color: rgba(255, 255, 255, 0.02);
        }
        .badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
            display: inline-block;
        }
        .badge.critical { background-color: rgba(239, 68, 68, 0.2); color: #EF4444; border: 1px solid #EF4444; }
        .badge.high { background-color: rgba(245, 158, 11, 0.2); color: #F59E0B; border: 1px solid #F59E0B; }
        .badge.medium { background-color: rgba(59, 130, 246, 0.2); color: #3B82F6; border: 1px solid #3B82F6; }
        .badge.low { background-color: rgba(16, 185, 129, 0.2); color: #10B981; border: 1px solid #10B981; }
        .badge.info { background-color: rgba(156, 163, 175, 0.2); color: #9CA3AF; border: 1px solid #9CA3AF; }

        .badge.up { background-color: rgba(16, 185, 129, 0.2); color: #10B981; }
        .badge.down { background-color: rgba(239, 68, 68, 0.2); color: #EF4444; }

        .vuln-item {
            border-bottom: 1px solid #1F2937;
            padding: 15px 0;
        }
        .vuln-item:last-child {
            border-bottom: none;
        }
        .vuln-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        .vuln-title {
            font-size: 16px;
            font-weight: bold;
            color: #F9FAFB;
        }
        .vuln-desc {
            color: #9CA3AF;
            font-size: 14px;
            margin-bottom: 10px;
        }
        .vuln-recom {
            background-color: rgba(0, 229, 255, 0.05);
            border-left: 3px solid #00E5FF;
            padding: 10px 15px;
            font-size: 14px;
            color: #E5E7EB;
        }
        .signature {
            border-top: 1px solid #1F2937;
            margin-top: 50px;
            padding-top: 20px;
            font-size: 12px;
            color: #6B7280;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo-area">
                <h1>SECURESCAN PRO</h1>
                <span>Enterprise Vulnerability Assessment System</span>
            </div>
            <div class="meta-area">
                <div>Project: {{ project_name }}</div>
                <div>Generated: {{ generated_at }}</div>
                <div>Format: HTML Report</div>
            </div>
        </header>

        <!-- Executive Summary -->
        <div class="card">
            <div class="card-title">Executive Summary</div>
            <div class="grid-3">
                <div class="metric-card">
                    <div class="metric-label">Vulnerabilities Detected</div>
                    <div class="metric-value {% if vuln_counts.critical > 0 %}critical{% elif vuln_counts.high > 0 %}high{% else %}low{% endif %}">
                        {{ vuln_counts.total }}
                    </div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Scan Type</div>
                    <div class="metric-value" style="font-size: 20px; padding: 12px 0;">{{ scan_type }}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Hosts Active</div>
                    <div class="metric-value">{{ active_hosts }}</div>
                </div>
            </div>
            
            <h4 style="color: #00E5FF; margin-top: 30px; margin-bottom: 10px;">Severity Profile</h4>
            <div style="display: flex; gap: 10px;">
                <span class="badge critical">Critical: {{ vuln_counts.critical }}</span>
                <span class="badge high">High: {{ vuln_counts.high }}</span>
                <span class="badge medium">Medium: {{ vuln_counts.medium }}</span>
                <span class="badge low">Low: {{ vuln_counts.low }}</span>
                <span class="badge info">Info: {{ vuln_counts.info }}</span>
            </div>
        </div>

        <!-- Scan Details -->
        <div class="card">
            <div class="card-title">Scan Configurations</div>
            <table style="width: 50%;">
                <tr>
                    <td style="color:#9CA3AF; width: 40%;">Target Address</td>
                    <td>{{ target_address }}</td>
                </tr>
                <tr>
                    <td style="color:#9CA3AF;">Start Time</td>
                    <td>{{ start_time }}</td>
                </tr>
                <tr>
                    <td style="color:#9CA3AF;">End Time</td>
                    <td>{{ end_time }}</td>
                </tr>
                <tr>
                    <td style="color:#9CA3AF;">Duration</td>
                    <td>{{ elapsed }} seconds</td>
                </tr>
            </table>
        </div>

        <!-- Hosts and Ports -->
        <div class="card">
            <div class="card-title">Discovered Hosts and Ports</div>
            {% if hosts %}
                {% for host in hosts %}
                    <div style="margin-bottom: 30px; border-bottom: 1px solid #1F2937; padding-bottom: 20px;">
                        <h3 style="color:#F9FAFB; margin-bottom: 5px;">{{ host.ip }} ({% if host.hostname %}{{ host.hostname }}{% else %}{{ host.ip }}{% endif %})</h3>
                        <p style="color:#9CA3AF; font-size:14px; margin: 0 0 15px 0;">
                            OS: <strong style="color:#00E5FF;">{{ host.os }}</strong> | MAC: {{ host.mac or "N/A" }} | Vendor: {{ host.vendor or "N/A" }} | Latency: {{ host.latency }}s | Status: <span class="badge up">{{ host.status }}</span>
                        </p>
                        
                        <h5 style="color:#00E5FF; margin: 10px 0;">Open Ports & Services</h5>
                        {% if host.ports %}
                            <table>
                                <thead>
                                    <tr>
                                        <th>Port</th>
                                        <th>Protocol</th>
                                        <th>State</th>
                                        <th>Service</th>
                                        <th>Product</th>
                                        <th>Version</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for port in host.ports %}
                                        <tr>
                                            <td>{{ port.port }}</td>
                                            <td>{{ port.protocol }}</td>
                                            <td><span class="badge up">{{ port.state }}</span></td>
                                            <td>{{ port.service }}</td>
                                            <td>{{ port.product or "N/A" }}</td>
                                            <td>{{ port.version or "N/A" }}</td>
                                        </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        {% else %}
                            <p style="color:#9CA3AF; font-size:14px;">No open ports discovered on this host.</p>
                        {% endif %}
                    </div>
                {% endfor %}
            {% else %}
                <p style="color:#9CA3AF;">No host information available.</p>
            {% endif %}
        </div>

        <!-- Vulnerability Disclosures -->
        <div class="card">
            <div class="card-title">Vulnerability Disclosures</div>
            {% if vulnerabilities %}
                {% for vuln in vulnerabilities %}
                    <div class="vuln-item">
                        <div class="vuln-header">
                            <span class="vuln-title">{{ vuln.title }}</span>
                            <div>
                                <span class="badge {{ vuln.severity.lower() }}">{{ vuln.severity }}</span>
                                <span class="badge medium">CVSS: {{ vuln.cvss }}</span>
                            </div>
                        </div>
                        <div style="font-size:12px; color:#9CA3AF; margin-bottom:10px;">Host: {{ vuln.host_ip }} | Source: {{ vuln.source }}</div>
                        <div class="vuln-desc">{{ vuln.description }}</div>
                        <div class="vuln-recom">
                            <strong>Remediation:</strong> {{ vuln.recommendation }}
                        </div>
                    </div>
                {% endfor %}
            {% else %}
                <p style="color:#9CA3AF;">No vulnerabilities detected.</p>
            {% endif %}
        </div>


        <!-- Report Integrity Signature -->
        <div class="signature">
            Digital Signature: {{ digital_signature }}
            <br>
            SecureScan Pro Report Engine. Compiled and Signed using SHA-256. Confidential.
        </div>
    </div>
</body>
</html>
"""

class HTMLReportGenerator:
    """Generates clean, professional-looking HTML vulnerability reports."""

    @staticmethod
    def generate(scan_id, output_filename=None):
        logger.info(f"Generating HTML report for Scan ID: {scan_id}")
        scan = SecureScanRepository.get_scan(scan_id)
        if not scan:
            logger.error(f"Scan ID {scan_id} not found in DB.")
            return None, "Scan details not found in database."

        # Compute vulnerability counts
        v_crit = v_high = v_med = v_low = v_info = 0
        v_list = []
        hosts_list = []

        for host in scan.hosts:
            host_ports = []
            for port in host.ports:
                srv = port.service
                host_ports.append({
                    "port": port.port_number,
                    "protocol": port.protocol,
                    "state": port.state,
                    "service": srv.name if srv else "unknown",
                    "product": srv.product if srv else "",
                    "version": srv.version if srv else ""
                })
            
            os_name = host.operating_systems[0].name if host.operating_systems else "Generic Device"
            hosts_list.append({
                "ip": host.ip_address,
                "hostname": host.hostname,
                "os": os_name,
                "mac": host.mac_address,
                "vendor": host.vendor,
                "latency": host.latency,
                "status": host.status,
                "ports": host_ports
            })

            for v in host.vulnerabilities:
                sev = v.severity
                if sev == "Critical": v_crit += 1
                elif sev == "High": v_high += 1
                elif sev == "Medium": v_med += 1
                elif sev == "Low": v_low += 1
                else: v_info += 1

                v_list.append({
                    "host_ip": host.ip_address,
                    "title": v.title,
                    "description": v.description,
                    "severity": v.severity,
                    "cvss": v.cvss_score,
                    "recommendation": v.recommendation,
                    "source": v.source
                })


        vuln_counts = {
            "critical": v_crit,
            "high": v_high,
            "medium": v_med,
            "low": v_low,
            "info": v_info,
            "total": v_crit + v_high + v_med + v_low + v_info
        }

        # Setup paths
        export_dir = Path(config.get("export_path"))
        export_dir.mkdir(parents=True, exist_ok=True)
        
        if not output_filename:
            target_clean = scan.target.address.replace(".", "_").replace("/", "_").replace(":", "_")
            output_filename = f"securescan_report_{target_clean}_{scan_id}.html"
            
        output_filepath = export_dir / output_filename

        # Render context
        context = {
            "project_name": scan.project.name,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC"),
            "scan_type": scan.scan_type,
            "target_address": scan.target.address,
            "start_time": scan.start_time.strftime("%Y-%m-%d %H:%M:%S") if scan.start_time else "N/A",
            "end_time": scan.end_time.strftime("%Y-%m-%d %H:%M:%S") if scan.end_time else "N/A",
            "elapsed": scan.elapsed_time,
            "active_hosts": len(scan.hosts),
            "vuln_counts": vuln_counts,
            "hosts": hosts_list,
            "vulnerabilities": v_list,
            "digital_signature": ""
        }

        # Pre-render signature computation
        t = Template(HTML_TEMPLATE)
        rendered_without_sig = t.render(context)
        
        # Calculate digital signature of the pre-rendered document
        signature = generate_digital_signature(rendered_without_sig.encode('utf-8'))
        context["digital_signature"] = signature

        # Final render with signature
        final_html = t.render(context)

        try:
            with open(output_filepath, "w", encoding="utf-8") as f:
                f.write(final_html)
            
            # Save report to DB
            SecureScanRepository.add_report(
                scan_id=scan_id,
                file_name=output_filename,
                file_path=str(output_filepath),
                file_type="HTML",
                digital_signature=signature
            )
            
            logger.info(f"HTML report successfully written to {output_filepath}")
            return str(output_filepath), None
        except Exception as e:
            logger.error(f"Failed to write HTML report file: {e}")
            return None, str(e)
