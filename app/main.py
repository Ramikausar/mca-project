import sys
import os
from pathlib import Path
import traceback

# Add project root directory to python path for modular imports
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

# Add common Nmap installation paths on Windows to PATH
nmap_paths = [r"C:\Program Files (x86)\Nmap", r"C:\Program Files\Nmap"]
for np in nmap_paths:
    if os.path.exists(np) and np not in os.environ.get("PATH", ""):
        os.environ["PATH"] += os.pathsep + np


from PySide6.QtWidgets import QApplication, QMessageBox
from database.database import init_db
from database.repository import SecureScanRepository
from ui.windows.main_window import MainWindow
from ui.windows.login_window import LoginWindow
from core.logger import logger
from core.config import config

def handle_exception(exc_type, exc_value, exc_traceback):
    """Global error handler for catching uncaught Qt exceptions and logging them."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    tb_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    logger.critical(f"Unhandled Exception Encountered:\n{tb_msg}")
    
    # Write audit log
    try:
        SecureScanRepository.log_audit("Application Crash", f"Fatal exception: {str(exc_value)}", "CRITICAL")
    except Exception:
        pass

    # Show message dialog
    try:
        error_dialog = QMessageBox()
        error_dialog.setIcon(QMessageBox.Critical)
        error_dialog.setWindowTitle("SecureScan Pro - Critical System Error")
        error_dialog.setText("A critical unhandled error has occurred in the application layer.")
        error_dialog.setInformativeText(f"Error Details: {exc_value}\n\nThe system has logged the traceback details. Click OK to shutdown safely.")
        error_dialog.setDetailedText(tb_msg)
        error_dialog.exec()
    except Exception:
        pass

    sys.exit(1)

def main():
    logger.info("Initializing SecureScan Pro Application Layer...")
    
    # Install global exception handler hooks
    sys.excepthook = handle_exception

    # 1. Initialize SQLite Database Tables
    db_success = init_db()
    if not db_success:
        logger.critical("Database initialization failed. Aborting application launch.")
        sys.exit(1)

    # 2. Check and ensure default project exists in repository
    SecureScanRepository.get_or_create_project(
        name="Default Project",
        description="Auto-generated scope for mapping default scans."
    )

    # 3. Ensure Default Admin User Credentials (admin / admin01)
    SecureScanRepository.init_default_admin(
        username="admin",
        password="admin01",
        role="admin"
    )

    # Log application start audit
    SecureScanRepository.log_audit("Application Start", "SecureScan Pro security system started successfully.")

    # 4. Launch PySide6 GUI Event Loop
    app = QApplication(sys.argv)
    
    # Ensure exports and backup directories exist
    export_path = Path(config.get("export_path"))
    export_path.mkdir(parents=True, exist_ok=True)
    backup_path = Path(config.get("backup_path"))
    backup_path.mkdir(parents=True, exist_ok=True)

    # 5. Authenticate Operator First (Enforce Login Screen)
    main_window_holder = {}

    def on_authenticated(user_data):
        main_win = MainWindow(current_user=user_data)
        main_window_holder["window"] = main_win
        main_win.show()

    login_window = LoginWindow(on_success_callback=on_authenticated)
    login_window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()

