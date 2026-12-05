import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Table, Index
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# Many-to-many relationship helper if needed (e.g. Scans to Targets, though we do direct relations)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="operator") # admin, operator
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    projects = relationship("Project", back_populates="user", cascade="all, delete-orphan")


class Project(Base):
    __tablename__ = 'projects'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="projects")
    targets = relationship("Target", back_populates="project", cascade="all, delete-orphan")
    scans = relationship("Scan", back_populates="project", cascade="all, delete-orphan")


class Target(Base):
    __tablename__ = 'targets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    address = Column(String(255), nullable=False) # IP, Domain, Range
    target_type = Column(String(20)) # IP, CIDR, RANGE, URL, HOSTNAME
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="targets")
    scans = relationship("Scan", back_populates="target", cascade="all, delete-orphan")


class Scan(Base):
    __tablename__ = 'scans'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)
    target_id = Column(Integer, ForeignKey('targets.id', ondelete='CASCADE'), nullable=False)
    scan_type = Column(String(50), nullable=False) # Quick, Full, Stealth, etc.
    custom_arguments = Column(String(255), nullable=True)
    status = Column(String(20), default="Pending") # Pending, Scanning, Paused, Completed, Cancelled, Failed
    progress = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    elapsed_time = Column(Integer, default=0) # in seconds
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    project = relationship("Project", back_populates="scans")
    target = relationship("Target", back_populates="scans")
    hosts = relationship("Host", back_populates="scan", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="scan", cascade="all, delete-orphan")


class Host(Base):
    __tablename__ = 'hosts'

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(Integer, ForeignKey('scans.id', ondelete='CASCADE'), nullable=False)
    ip_address = Column(String(50), nullable=False, index=True)
    mac_address = Column(String(50), nullable=True)
    vendor = Column(String(100), nullable=True)
    hostname = Column(String(255), nullable=True)
    status = Column(String(20), default="up") # up, down, unknown
    latency = Column(Float, default=0.0)
    risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    scan = relationship("Scan", back_populates="hosts")
    ports = relationship("Port", back_populates="host", cascade="all, delete-orphan")
    operating_systems = relationship("OperatingSystem", back_populates="host", cascade="all, delete-orphan")
    vulnerabilities = relationship("Vulnerability", back_populates="host", cascade="all, delete-orphan")


class Port(Base):
    __tablename__ = 'ports'

    id = Column(Integer, primary_key=True, autoincrement=True)
    host_id = Column(Integer, ForeignKey('hosts.id', ondelete='CASCADE'), nullable=False)
    port_number = Column(Integer, nullable=False, index=True)
    protocol = Column(String(10), nullable=False) # tcp, udp
    state = Column(String(20)) # open, closed, filtered
    reason = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    host = relationship("Host", back_populates="ports")
    service = relationship("Service", back_populates="port", uselist=False, cascade="all, delete-orphan")


class Service(Base):
    __tablename__ = 'services'

    id = Column(Integer, primary_key=True, autoincrement=True)
    port_id = Column(Integer, ForeignKey('ports.id', ondelete='CASCADE'), nullable=False, unique=True)
    name = Column(String(50)) # http, ssh, ftp
    product = Column(String(100)) # Apache, OpenSSH
    version = Column(String(50)) # 2.4.41, 8.0p1
    extrainfo = Column(String(255))
    cpe = Column(String(255))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    port = relationship("Port", back_populates="service")


class OperatingSystem(Base):
    __tablename__ = 'operating_systems'

    id = Column(Integer, primary_key=True, autoincrement=True)
    host_id = Column(Integer, ForeignKey('hosts.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(150), nullable=False) # Windows 10, Ubuntu Linux
    accuracy = Column(Integer, default=100) # 0-100 percentage
    vendor = Column(String(100))
    os_family = Column(String(50)) # Windows, Linux, Embedded
    os_gen = Column(String(50))
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    host = relationship("Host", back_populates="operating_systems")


class Vulnerability(Base):
    __tablename__ = 'vulnerabilities'

    id = Column(Integer, primary_key=True, autoincrement=True)
    host_id = Column(Integer, ForeignKey('hosts.id', ondelete='CASCADE'), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    severity = Column(String(20), default="Informational") # Critical, High, Medium, Low, Informational
    cvss_score = Column(Float, default=0.0)
    recommendation = Column(Text, nullable=True)
    source = Column(String(50), default="Nmap Script / Analyzer") # source of vuln info
    cve_id = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    host = relationship("Host", back_populates="vulnerabilities")


class Report(Base):
    __tablename__ = 'reports'

    id = Column(Integer, primary_key=True, autoincrement=True)
    scan_id = Column(Integer, ForeignKey('scans.id', ondelete='CASCADE'), nullable=False)
    file_name = Column(String(150), nullable=False)
    file_path = Column(String(255), nullable=False)
    file_type = Column(String(10), nullable=False) # PDF, HTML, XLSX
    digital_signature = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    scan = relationship("Scan", back_populates="reports")


class AuditLog(Base):
    __tablename__ = 'audit_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    action = Column(String(100), nullable=False) # e.g. "Scan Started", "Report Generated"
    severity = Column(String(20), default="INFO") # INFO, WARNING, ERROR, CRITICAL
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)


class AppSetting(Base):
    __tablename__ = 'app_settings'

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)


class DbBackup(Base):
    __tablename__ = 'db_backups'

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_name = Column(String(150), nullable=False)
    file_path = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False) # in bytes
    status = Column(String(20), default="Success") # Success, Failed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
