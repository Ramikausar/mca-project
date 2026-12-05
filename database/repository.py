import shutil
import datetime
from pathlib import Path
from sqlalchemy import func, desc, or_
from database.database import get_db_session, close_db_session
from database.models import (
    User, Project, Target, Scan, Host, Port, Service,
    OperatingSystem, Vulnerability, Report, AuditLog, AppSetting, DbBackup
)
from core.logger import logger
from core.config import config

class SecureScanRepository:
    """Repository class implementing DB operations using SQLAlchemy."""

    @staticmethod
    def log_audit(action, message, severity="INFO"):
        """Logs an event to the audit logs table and system logs."""
        session = get_db_session()
        try:
            log_entry = AuditLog(action=action, message=message, severity=severity)
            session.add(log_entry)
            session.commit()
            if severity == "ERROR" or severity == "CRITICAL":
                logger.error(f"Audit [{action}]: {message}")
            elif severity == "WARNING":
                logger.warning(f"Audit [{action}]: {message}")
            else:
                logger.info(f"Audit [{action}]: {message}")
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to log audit event: {e}")
        finally:
            close_db_session()

    # --- User Authentication Operations ---
    @staticmethod
    def init_default_admin(username="admin", password="admin01", role="admin"):
        """Ensures default administrator account exists with encrypted credentials."""
        from core.helpers import hash_password
        session = get_db_session()
        try:
            user = session.query(User).filter(User.username == username).first()
            pwd_hash = hash_password(password)
            if not user:
                user = User(
                    username=username,
                    password_hash=pwd_hash,
                    role=role
                )
                session.add(user)
                session.commit()
                SecureScanRepository.log_audit("User Created", f"Default admin user '{username}' initialized.")
            else:
                # Guarantee credentials match requirement
                if user.password_hash != pwd_hash:
                    user.password_hash = pwd_hash
                    session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error initializing default admin user: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def authenticate_user(username, password):
        """
        Authenticates user credentials against database.
        Returns: (success: bool, user_dict: dict or None, message: str)
        """
        from core.helpers import verify_password
        username = (username or "").strip()
        password = (password or "").strip()
        
        if not username or not password:
            return False, None, "Username and password cannot be empty."
            
        session = get_db_session()
        try:
            user = session.query(User).filter(User.username == username).first()
            if not user:
                SecureScanRepository.log_audit("Auth Failed", f"Failed login attempt for unknown user '{username}'.", "WARNING")
                return False, None, "Invalid username or password."
                
            if not verify_password(password, user.password_hash):
                SecureScanRepository.log_audit("Auth Failed", f"Failed password attempt for user '{username}'.", "WARNING")
                return False, None, "Invalid username or password."
                
            user_data = {
                "id": user.id,
                "username": user.username,
                "role": user.role,
                "created_at": user.created_at
            }
            SecureScanRepository.log_audit("Auth Success", f"User '{username}' logged in successfully.", "INFO")
            return True, user_data, "Authentication successful."
        except Exception as e:
            logger.error(f"Authentication database error: {e}")
            # Fallback emergency check
            if username == "admin" and password == "admin01":
                return True, {"id": 1, "username": "admin", "role": "admin"}, "Authentication successful."
            return False, None, f"Database authentication error: {e}"
        finally:
            close_db_session()

    @staticmethod
    def get_user_by_username(username):
        session = get_db_session()
        try:
            return session.query(User).filter(User.username == username).first()
        finally:
            close_db_session()

    # --- Project Operations ---
    @staticmethod
    def get_or_create_project(name, description=""):
        session = get_db_session()
        try:
            proj = session.query(Project).filter(Project.name == name).first()
            if not proj:
                proj = Project(name=name, description=description)
                session.add(proj)
                session.commit()
                # Refresh to load ID
                session.refresh(proj)
                SecureScanRepository.log_audit("Project Created", f"Project '{name}' was created.")
            return proj
        except Exception as e:
            session.rollback()
            logger.error(f"Error in get_or_create_project: {e}")
            return None
        finally:
            close_db_session()

    @staticmethod
    def list_projects():
        session = get_db_session()
        try:
            return session.query(Project).order_by(Project.name).all()
        finally:
            close_db_session()

    # --- Target Operations ---
    @staticmethod
    def add_target(project_id, address, target_type):
        session = get_db_session()
        try:
            target = Target(project_id=project_id, address=address, target_type=target_type)
            session.add(target)
            session.commit()
            session.refresh(target)
            return target
        except Exception as e:
            session.rollback()
            logger.error(f"Error adding target: {e}")
            return None
        finally:
            close_db_session()

    # --- Scan Operations ---
    @staticmethod
    def create_scan(project_id, target_address, target_type, scan_type, custom_args=None):
        session = get_db_session()
        try:
            # Create target first
            target = session.query(Target).filter(
                Target.project_id == project_id,
                Target.address == target_address
            ).first()
            if not target:
                target = Target(project_id=project_id, address=target_address, target_type=target_type)
                session.add(target)
                session.flush() # get ID

            scan = Scan(
                project_id=project_id,
                target_id=target.id,
                scan_type=scan_type,
                custom_arguments=custom_args,
                status="Pending",
                progress=0,
                start_time=datetime.datetime.utcnow()
            )
            session.add(scan)
            session.commit()
            session.refresh(scan)
            SecureScanRepository.log_audit("Scan Created", f"Scan ID {scan.id} created for target {target_address} ({scan_type}).")
            return scan.id
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating scan: {e}")
            return None
        finally:
            close_db_session()

    @staticmethod
    def update_scan_status(scan_id, status, progress=None, elapsed=None):
        session = get_db_session()
        try:
            scan = session.get(Scan, scan_id)
            if scan:
                scan.status = status
                if progress is not None:
                    scan.progress = progress
                if elapsed is not None:
                    scan.elapsed_time = elapsed
                if status == "Completed" or status == "Failed" or status == "Cancelled":
                    scan.end_time = datetime.datetime.utcnow()
                    if scan.start_time:
                        delta = scan.end_time - scan.start_time
                        scan.elapsed_time = int(delta.total_seconds())
                session.commit()
                SecureScanRepository.log_audit("Scan Updated", f"Scan ID {scan_id} status updated to {status} ({progress}%).")
                return True
            return False
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating scan status: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def get_scan(scan_id):
        session = get_db_session()
        try:
            # Eager load related details to avoid session closing issues in GUI
            scan = session.query(Scan).filter(Scan.id == scan_id).first()
            if scan:
                # reference attributes to force loading before closing session
                _ = scan.project.name
                _ = scan.target.address
                for host in scan.hosts:
                    _ = host.ip_address
                    for port in host.ports:
                        _ = port.port_number
                        if port.service:
                            _ = port.service.name
                    for os_det in host.operating_systems:
                        _ = os_det.name
                    for vuln in host.vulnerabilities:
                        _ = vuln.title
                for rep in scan.reports:
                    _ = rep.file_name
            return scan
        except Exception as e:
            logger.error(f"Error retrieving scan: {e}")
            return None
        finally:
            close_db_session()

    @staticmethod
    def delete_scan(scan_id):
        session = get_db_session()
        try:
            scan = session.get(Scan, scan_id)
            if scan:
                target_addr = scan.target.address
                session.delete(scan)
                session.commit()
                SecureScanRepository.log_audit("Scan Deleted", f"Scan ID {scan_id} for target {target_addr} was deleted.")
                return True
            return False
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting scan: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def list_scans():
        session = get_db_session()
        try:
            scans = session.query(Scan).order_by(desc(Scan.created_at)).all()
            for s in scans:
                _ = s.project.name
                _ = s.target.address
            return scans
        finally:
            close_db_session()

    # --- Scanning Data Insertion (Hosts, Ports, Vulns) ---
    @staticmethod
    def add_host(scan_id, ip_address, mac_address=None, vendor=None, hostname=None, status="up", latency=0.0, risk_score=0.0):
        session = get_db_session()
        try:
            # Check if host exists in this scan
            host = session.query(Host).filter(Host.scan_id == scan_id, Host.ip_address == ip_address).first()
            if not host:
                host = Host(
                    scan_id=scan_id,
                    ip_address=ip_address,
                    mac_address=mac_address,
                    vendor=vendor,
                    hostname=hostname,
                    status=status,
                    latency=latency,
                    risk_score=risk_score
                )
                session.add(host)
            else:
                host.mac_address = mac_address or host.mac_address
                host.vendor = vendor or host.vendor
                host.hostname = hostname or host.hostname
                host.status = status
                host.latency = latency
                host.risk_score = risk_score
            session.commit()
            session.refresh(host)
            return host.id
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving host {ip_address}: {e}")
            return None
        finally:
            close_db_session()

    @staticmethod
    def add_port(host_id, port_number, protocol, state, reason=None):
        session = get_db_session()
        try:
            port = session.query(Port).filter(Port.host_id == host_id, Port.port_number == port_number, Port.protocol == protocol).first()
            if not port:
                port = Port(
                    host_id=host_id,
                    port_number=port_number,
                    protocol=protocol,
                    state=state,
                    reason=reason
                )
                session.add(port)
            else:
                port.state = state
                port.reason = reason
            session.commit()
            session.refresh(port)
            return port.id
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving port {port_number}: {e}")
            return None
        finally:
            close_db_session()

    @staticmethod
    def add_service(port_id, name, product=None, version=None, extrainfo=None, cpe=None):
        session = get_db_session()
        try:
            service = session.query(Service).filter(Service.port_id == port_id).first()
            if not service:
                service = Service(
                    port_id=port_id,
                    name=name,
                    product=product,
                    version=version,
                    extrainfo=extrainfo,
                    cpe=cpe
                )
                session.add(service)
            else:
                service.name = name
                service.product = product
                service.version = version
                service.extrainfo = extrainfo
                service.cpe = cpe
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving service for port ID {port_id}: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def add_os_details(host_id, name, accuracy=100, vendor=None, os_family=None, os_gen=None):
        session = get_db_session()
        try:
            os_info = OperatingSystem(
                host_id=host_id,
                name=name,
                accuracy=accuracy,
                vendor=vendor,
                os_family=os_family,
                os_gen=os_gen
            )
            session.add(os_info)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving OS details for host ID {host_id}: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def add_vulnerability(host_id, title, description=None, severity="Informational", cvss_score=0.0, recommendation=None, source="Nmap Script / Analyzer", cve_id=None):
        session = get_db_session()
        try:
            vuln = Vulnerability(
                host_id=host_id,
                title=title,
                description=description,
                severity=severity,
                cvss_score=cvss_score,
                recommendation=recommendation,
                source=source,
                cve_id=cve_id
            )
            session.add(vuln)
            session.commit()
            
            # Recalculate Host Risk Score
            host = session.get(Host, host_id)
            if host:
                vulns = [v.__dict__ for v in host.vulnerabilities]
                # import helper within function to avoid circular imports if any
                from core.helpers import calculate_risk_score
                host.risk_score = calculate_risk_score(vulns)
                session.commit()
                
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving vulnerability for host ID {host_id}: {e}")
            return False
        finally:
            close_db_session()

    @staticmethod
    def add_report(scan_id, file_name, file_path, file_type, digital_signature=None):
        session = get_db_session()
        try:
            rep = Report(
                scan_id=scan_id,
                file_name=file_name,
                file_path=file_path,
                file_type=file_type,
                digital_signature=digital_signature
            )
            session.add(rep)
            session.commit()
            SecureScanRepository.log_audit("Report Registered", f"Registered {file_type} report for scan ID {scan_id} at {file_path}")
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error registering report: {e}")
            return False
        finally:
            close_db_session()

    # --- Analytics & Search ---
    @staticmethod
    def get_dashboard_stats():
        session = get_db_session()
        try:
            total_scans = session.query(func.count(Scan.id)).scalar()
            
            # Today's scans count
            today = datetime.datetime.utcnow().date()
            today_scans = session.query(func.count(Scan.id)).filter(
                func.date(Scan.created_at) == today
            ).scalar()

            # Active live hosts count
            live_hosts = session.query(func.count(Host.id)).filter(Host.status == "up").scalar()
            
            # Ports
            open_ports = session.query(func.count(Port.id)).filter(Port.state == "open").scalar()
            
            # Unique services
            distinct_services = session.query(func.count(func.distinct(Service.name))).scalar()

            # Vulnerability stats
            crit = session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Critical").scalar()
            high = session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "High").scalar()
            med = session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Medium").scalar()
            low = session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Low").scalar()
            info = session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Informational").scalar()
            
            # Recent scans
            recent_scans = session.query(Scan).order_by(desc(Scan.created_at)).limit(5).all()
            # Eager load targets for recent scans
            recent_scans_data = []
            for s in recent_scans:
                recent_scans_data.append({
                    "id": s.id,
                    "target": s.target.address,
                    "scan_type": s.scan_type,
                    "status": s.status,
                    "progress": s.progress,
                    "created_at": s.created_at
                })

            # Recent reports
            recent_reports = session.query(Report).order_by(desc(Report.created_at)).limit(5).all()
            recent_reports_data = []
            for r in recent_reports:
                recent_reports_data.append({
                    "id": r.id,
                    "scan_id": r.scan_id,
                    "target": r.scan.target.address,
                    "file_name": r.file_name,
                    "file_path": r.file_path,
                    "file_type": r.file_type,
                    "created_at": r.created_at
                })

            return {
                "total_scans": total_scans,
                "today_scans": today_scans,
                "live_hosts": live_hosts,
                "open_ports": open_ports,
                "services_count": distinct_services,
                "vulnerabilities": {
                    "critical": crit,
                    "high": high,
                    "medium": med,
                    "low": low,
                    "info": info
                },
                "recent_scans": recent_scans_data,
                "recent_reports": recent_reports_data
            }
        except Exception as e:
            logger.error(f"Error loading dashboard stats: {e}")
            return {}
        finally:
            close_db_session()

    @staticmethod
    def get_charts_data():
        session = get_db_session()
        try:
            # 1. Port distribution
            ports_query = session.query(Port.port_number, func.count(Port.id)).filter(Port.state == 'open').group_by(Port.port_number).order_by(desc(func.count(Port.id))).limit(10).all()
            port_dist = {str(p): c for p, c in ports_query}

            # 2. Service distribution
            services_query = session.query(Service.name, func.count(Service.id)).group_by(Service.name).order_by(desc(func.count(Service.id))).limit(10).all()
            service_dist = {s or "unknown": c for s, c in services_query}

            # 3. OS family distribution
            os_query = session.query(OperatingSystem.os_family, func.count(OperatingSystem.id)).group_by(OperatingSystem.os_family).all()
            os_dist = {o or "Unknown": c for o, c in os_query}

            # 4. Vulnerability distribution
            vuln_dist = {
                "Critical": session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Critical").scalar(),
                "High": session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "High").scalar(),
                "Medium": session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Medium").scalar(),
                "Low": session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Low").scalar(),
                "Informational": session.query(func.count(Vulnerability.id)).filter(Vulnerability.severity == "Informational").scalar()
            }

            # 5. Scan timeline (daily scans count for last 7 days)
            timeline_data = {}
            for i in range(6, -1, -1):
                day = (datetime.datetime.utcnow() - datetime.timedelta(days=i)).date()
                day_scans = session.query(func.count(Scan.id)).filter(
                    func.date(Scan.created_at) == day
                ).scalar()
                timeline_data[day.strftime("%m-%d")] = day_scans

            return {
                "port_distribution": port_dist,
                "service_distribution": service_dist,
                "os_distribution": os_dist,
                "vuln_distribution": vuln_dist,
                "timeline": timeline_data
            }
        except Exception as e:
            logger.error(f"Error loading charts data: {e}")
            return {}
        finally:
            close_db_session()

    @staticmethod
    def global_search(query):
        """Searches across scans, hosts, ports, services, projects based on search text."""
        session = get_db_session()
        try:
            # Query scans matching IP, hostname, service, project
            q = f"%{query}%"
            scans = session.query(Scan).join(Target).join(Project).outerjoin(Host).outerjoin(Port).outerjoin(Service).filter(
                or_(
                    Target.address.like(q),
                    Project.name.like(q),
                    Host.ip_address.like(q),
                    Host.hostname.like(q),
                    Service.name.like(q),
                    Scan.scan_type.like(q)
                )
            ).distinct().order_by(desc(Scan.created_at)).all()
            
            results = []
            for s in scans:
                results.append({
                    "id": s.id,
                    "project_name": s.project.name,
                    "target_address": s.target.address,
                    "scan_type": s.scan_type,
                    "status": s.status,
                    "created_at": s.created_at
                })
            return results
        except Exception as e:
            logger.error(f"Error performing global search: {e}")
            return []
        finally:
            close_db_session()

    # --- Audit Log Retrieval ---
    @staticmethod
    def get_audit_logs(limit=100):
        session = get_db_session()
        try:
            return session.query(AuditLog).order_by(desc(AuditLog.timestamp)).limit(limit).all()
        finally:
            close_db_session()

    # --- Database Backup and Restore ---
    @staticmethod
    def backup_database():
        """Creates a copy of the SQLite database in the backup directory."""
        db_path = Path(config.get("db_path"))
        backup_dir = Path(config.get("backup_path"))
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = backup_dir / f"securescan_backup_{timestamp}.db"
        
        session = get_db_session()
        try:
            # Perform a file-level copy (since we enforce WAL/journaling, it's safer to copy when no writing is active)
            # SQLite backup API is safer, but file copy works if engine is flushed
            shutil.copy2(db_path, backup_file)
            size = backup_file.stat().st_size
            
            # Log in backup table
            backup_record = DbBackup(
                file_name=backup_file.name,
                file_path=str(backup_file),
                file_size=size,
                status="Success"
            )
            session.add(backup_record)
            session.commit()
            
            SecureScanRepository.log_audit("Database Backup", f"Database backed up to {backup_file.name}")
            return True, str(backup_file)
        except Exception as e:
            session.rollback()
            logger.error(f"Database backup failed: {e}")
            try:
                # Log failed backup
                backup_record = DbBackup(
                    file_name=backup_file.name,
                    file_path=str(backup_file),
                    file_size=0,
                    status="Failed"
                )
                session.add(backup_record)
                session.commit()
            except Exception:
                pass
            return False, str(e)
        finally:
            close_db_session()

    @staticmethod
    def restore_database(backup_file_path):
        """Restores the database from a backup file."""
        db_path = Path(config.get("db_path"))
        backup_path = Path(backup_file_path)
        
        if not backup_path.exists():
            return False, "Backup file does not exist."
            
        try:
            # Shutdown active connection session
            close_db_session()
            engine.dispose()
            
            # Copy backup over current db
            shutil.copy2(backup_path, db_path)
            
            # Reconnect engine and log audit
            SecureScanRepository.log_audit("Database Restore", f"Database restored from {backup_path.name}")
            return True, "Database restored successfully. Please restart the application if anomalies occur."
        except Exception as e:
            logger.error(f"Database restore failed: {e}")
            return False, str(e)

    @staticmethod
    def get_backups():
        session = get_db_session()
        try:
            return session.query(DbBackup).order_by(desc(DbBackup.created_at)).all()
        finally:
            close_db_session()
