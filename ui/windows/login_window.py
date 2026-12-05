import sys
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QLineEdit, QPushButton, QGraphicsDropShadowEffect,
    QApplication
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, Signal
from PySide6.QtGui import QColor, QAction

from core.constants import APP_NAME
from database.repository import SecureScanRepository
from ui.resources.styles import GLOBAL_STYLE


class LoginWindow(QMainWindow):
    """
    Modern Glassmorphic Dark Authentication Window for SecureScan Pro.
    Features:
    - Live entrance fade-in animation
    - Live shake animation on invalid credentials
    - Eye toggle button to show / hide password
    - Visual status badges and keyboard accelerators (Enter key)
    - Session tracking and callback hooks
    """

    login_successful = Signal(dict) # Emits authenticated user dictionary

    def __init__(self, on_success_callback=None):
        super().__init__()
        self.on_success_callback = on_success_callback
        self.authenticated_user = None

        self.setWindowTitle(f"{APP_NAME} - Enterprise Authentication")
        self.setFixedSize(480, 600)
        self.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)

        # Center on screen
        self.center_on_screen()

        # Build UI
        self.init_ui()

        # Play entrance animation
        self.play_fade_in()

    def center_on_screen(self):
        """Centers the login window on the primary screen."""
        screen = QApplication.primaryScreen()
        if screen:
            screen_geom = screen.availableGeometry()
            x = (screen_geom.width() - self.width()) // 2
            y = (screen_geom.height() - self.height()) // 2
            self.move(x, y)

    def init_ui(self):
        # Apply base styles
        self.setStyleSheet(GLOBAL_STYLE + """
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                            stop:0 #0B1120, stop:0.5 #0F172A, stop:1 #0B1120);
            }
            #LoginContainer {
                background: transparent;
            }
            #LoginCard {
                background-color: rgba(17, 24, 39, 0.88);
                border: 1px solid #1F2937;
                border-radius: 20px;
            }
            #LoginCard.ErrorState {
                border: 1.5px solid #EF4444;
            }
            #LoginCard.SuccessState {
                border: 1.5px solid #10B981;
            }
            #BrandShield {
                font-size: 42px;
            }
            #BrandTitle {
                color: #00E5FF;
                font-size: 22px;
                font-weight: 800;
                letter-spacing: 2px;
            }
            #BrandSubtitle {
                color: #9CA3AF;
                font-size: 11px;
                font-weight: 500;
                letter-spacing: 0.5px;
            }
            #SectionHeading {
                color: #F9FAFB;
                font-size: 15px;
                font-weight: 600;
                margin-top: 5px;
            }
            #InputLabel {
                color: #D1D5DB;
                font-size: 12px;
                font-weight: 600;
                margin-bottom: 2px;
            }
            QLineEdit.AuthInput {
                background-color: #1F2937;
                border: 1.5px solid #374151;
                border-radius: 10px;
                padding: 10px 14px;
                color: #FFFFFF;
                font-size: 13px;
                selection-background-color: #00E5FF;
                selection-color: #0B1120;
            }
            QLineEdit.AuthInput:focus {
                border: 1.5px solid #00E5FF;
                background-color: #192231;
            }
            QLineEdit.AuthInput.InputError {
                border: 1.5px solid #EF4444;
                background-color: rgba(239, 68, 68, 0.08);
            }
            #EyeButton {
                background: transparent;
                border: none;
                padding: 4px;
                font-size: 16px;
                color: #9CA3AF;
                cursor: pointer;
            }
            #EyeButton:hover {
                color: #00E5FF;
            }
            #LoginButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #00E5FF, stop:1 #00B2CC);
                color: #0B1120;
                font-size: 14px;
                font-weight: 800;
                letter-spacing: 1px;
                border: none;
                border-radius: 10px;
                padding: 12px;
            }
            #LoginButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #26ECFF, stop:1 #00C8E5);
            }
            #LoginButton:pressed {
                background-color: #008A9E;
            }
            #StatusMessage {
                font-size: 12px;
                font-weight: 600;
                min-height: 20px;
            }
            #FooterText {
                color: #6B7280;
                font-size: 10.5px;
            }
        """)

        # Main Central Container
        container = QWidget(self)
        container.setObjectName("LoginContainer")
        self.setCentralWidget(container)

        root_layout = QVBoxLayout(container)
        root_layout.setContentsMargins(28, 28, 28, 28)
        root_layout.setAlignment(Qt.AlignCenter)

        # ----------------- Glassmorphic Card Frame -----------------
        self.card_frame = QFrame(container)
        self.card_frame.setObjectName("LoginCard")
        self.card_frame.setFixedWidth(420)

        # Drop shadow effect for glowing modern depth
        shadow = QGraphicsDropShadowEffect(self.card_frame)
        shadow.setBlurRadius(35)
        shadow.setColor(QColor(0, 229, 255, 45))
        shadow.setOffset(0, 8)
        self.card_frame.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(self.card_frame)
        card_layout.setContentsMargins(28, 28, 28, 24)
        card_layout.setSpacing(14)

        # Top Shield / Cyber Logo
        shield_lbl = QLabel("🛡️", self.card_frame)
        shield_lbl.setObjectName("BrandShield")
        shield_lbl.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(shield_lbl)

        # Brand Title
        title_lbl = QLabel("SECURESCAN PRO", self.card_frame)
        title_lbl.setObjectName("BrandTitle")
        title_lbl.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(title_lbl)

        # Brand Subtitle
        sub_lbl = QLabel("Enterprise Vulnerability Assessment Gateway", self.card_frame)
        sub_lbl.setObjectName("BrandSubtitle")
        sub_lbl.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(sub_lbl)

        # Separator Line
        sep_line = QFrame(self.card_frame)
        sep_line.setFrameShape(QFrame.HLine)
        sep_line.setStyleSheet("background-color: #1F2937; margin: 4px 0;")
        card_layout.addWidget(sep_line)

        # Heading: System Operator Login
        heading_lbl = QLabel("Operator Authentication", self.card_frame)
        heading_lbl.setObjectName("SectionHeading")
        heading_lbl.setAlignment(Qt.AlignLeft)
        card_layout.addWidget(heading_lbl)

        # Username field
        lbl_username = QLabel("Username", self.card_frame)
        lbl_username.setObjectName("InputLabel")
        card_layout.addWidget(lbl_username)

        self.edit_username = QLineEdit(self.card_frame)
        self.edit_username.setObjectName("EditUsername")
        self.edit_username.setProperty("class", "AuthInput")
        self.edit_username.setPlaceholderText("Enter username (admin)")
        self.edit_username.setText("admin")  # Pre-fill for convenience
        self.edit_username.returnPressed.connect(self.on_username_enter)
        card_layout.addWidget(self.edit_username)

        # Password field
        lbl_password = QLabel("Password", self.card_frame)
        lbl_password.setObjectName("InputLabel")
        card_layout.addWidget(lbl_password)

        # Password input container for eye toggle
        pass_container = QWidget(self.card_frame)
        pass_layout = QHBoxLayout(pass_container)
        pass_layout.setContentsMargins(0, 0, 0, 0)
        pass_layout.setSpacing(0)

        self.edit_password = QLineEdit(pass_container)
        self.edit_password.setObjectName("EditPassword")
        self.edit_password.setProperty("class", "AuthInput")
        self.edit_password.setEchoMode(QLineEdit.Password)
        self.edit_password.setPlaceholderText("Enter password (admin01)")
        self.edit_password.returnPressed.connect(self.handle_login)
        pass_layout.addWidget(self.edit_password)

        # Eye Toggle Action Button inside QLineEdit
        self.action_toggle_pass = QAction(self.edit_password)
        self.action_toggle_pass.setText("👁️")
        self.action_toggle_pass.setToolTip("Show Password")
        self.action_toggle_pass.triggered.connect(self.toggle_password_visibility)
        self.edit_password.addAction(self.action_toggle_pass, QLineEdit.TrailingPosition)

        card_layout.addWidget(pass_container)

        # Status & Error Message Label
        self.lbl_status = QLabel("", self.card_frame)
        self.lbl_status.setObjectName("StatusMessage")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet("color: #9CA3AF;")
        card_layout.addWidget(self.lbl_status)

        # Login Action Button
        self.btn_login = QPushButton("AUTHENTICATE & ENTER  ➔", self.card_frame)
        self.btn_login.setObjectName("LoginButton")
        self.btn_login.setCursor(Qt.PointingHandCursor)
        self.btn_login.clicked.connect(self.handle_login)
        card_layout.addWidget(self.btn_login)

        # Footer Hint
        card_layout.addSpacing(4)
        footer_lbl = QLabel("Default Credentials: admin / admin01\nMCA Final Year Security Project", self.card_frame)
        footer_lbl.setObjectName("FooterText")
        footer_lbl.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(footer_lbl)

        root_layout.addWidget(self.card_frame)

        # Set initial focus to password field since username is prefilled
        QTimer.singleShot(150, lambda: self.edit_password.setFocus())

    def play_fade_in(self):
        """Smoothly fades in the login window on launch."""
        self.setWindowOpacity(0.0)
        self.fade_anim = QPropertyAnimation(self, b"windowOpacity")
        self.fade_anim.setDuration(400)
        self.fade_anim.setStartValue(0.0)
        self.fade_anim.setEndValue(1.0)
        self.fade_anim.setEasingCurve(QEasingCurve.OutCubic)
        self.fade_anim.start()

    def toggle_password_visibility(self):
        """Toggles password field between masked (dots) and plaintext."""
        if self.edit_password.echoMode() == QLineEdit.Password:
            self.edit_password.setEchoMode(QLineEdit.Normal)
            self.action_toggle_pass.setText("🙈")
            self.action_toggle_pass.setToolTip("Hide Password")
        else:
            self.edit_password.setEchoMode(QLineEdit.Password)
            self.action_toggle_pass.setText("👁️")
            self.action_toggle_pass.setToolTip("Show Password")
        self.edit_password.setFocus()

    def on_username_enter(self):
        """When user presses Enter in username input, move to password or login."""
        if not self.edit_password.text():
            self.edit_password.setFocus()
        else:
            self.handle_login()

    def play_shake_animation(self):
        """Plays a live horizontal shake animation on the card when authentication fails."""
        orig_pos = self.card_frame.pos()
        self.shake_anim = QPropertyAnimation(self.card_frame, b"pos")
        self.shake_anim.setDuration(450)
        self.shake_anim.setEasingCurve(QEasingCurve.InOutQuad)

        # Keyframe offsets: Left -> Right -> Left -> Right -> Rest
        self.shake_anim.setKeyValueAt(0.0, orig_pos)
        self.shake_anim.setKeyValueAt(0.15, orig_pos + QPoint(-14, 0))
        self.shake_anim.setKeyValueAt(0.35, orig_pos + QPoint(14, 0))
        self.shake_anim.setKeyValueAt(0.55, orig_pos + QPoint(-10, 0))
        self.shake_anim.setKeyValueAt(0.75, orig_pos + QPoint(10, 0))
        self.shake_anim.setKeyValueAt(0.90, orig_pos + QPoint(-4, 0))
        self.shake_anim.setKeyValueAt(1.0, orig_pos)
        self.shake_anim.start()

    def show_error(self, message):
        """Displays error status with red styling and plays shake animation."""
        self.lbl_status.setText(f"❌  {message}")
        self.lbl_status.setStyleSheet("color: #EF4444; font-weight: bold;")
        self.card_frame.setProperty("class", "ErrorState")
        self.card_frame.style().unpolish(self.card_frame)
        self.card_frame.style().polish(self.card_frame)
        
        # Shake card
        self.play_shake_animation()
        
        # Highlight password input
        self.edit_password.selectAll()
        self.edit_password.setFocus()

    def show_success(self, message):
        """Displays success status with green styling."""
        self.lbl_status.setText(f"✓  {message}")
        self.lbl_status.setStyleSheet("color: #10B981; font-weight: bold;")
        self.card_frame.setProperty("class", "SuccessState")
        self.card_frame.style().unpolish(self.card_frame)
        self.card_frame.style().polish(self.card_frame)

    def handle_login(self):
        """Validates credentials against repository and transitions on success."""
        username = self.edit_username.text().strip()
        password = self.edit_password.text().strip()

        if not username:
            self.show_error("Please enter your username.")
            self.edit_username.setFocus()
            return

        if not password:
            self.show_error("Please enter your password.")
            self.edit_password.setFocus()
            return

        # UI feedback during authentication
        self.btn_login.setEnabled(False)
        self.btn_login.setText("VERIFYING CREDENTIALS...")
        self.lbl_status.setText("Checking security credentials...")
        self.lbl_status.setStyleSheet("color: #00E5FF;")
        QApplication.processEvents()

        # Perform authentication
        success, user_data, msg = SecureScanRepository.authenticate_user(username, password)

        if success:
            self.show_success("Access Granted! Loading system...")
            self.authenticated_user = user_data or {"username": username, "role": "admin"}
            
            # Smooth transition to main app after brief pause
            QTimer.singleShot(400, self.complete_login)
        else:
            self.btn_login.setEnabled(True)
            self.btn_login.setText("AUTHENTICATE & ENTER  ➔")
            self.show_error(msg or "Invalid username or password.")

    def complete_login(self):
        """Closes the login window and executes success callback or emits signal."""
        self.login_successful.emit(self.authenticated_user)
        if self.on_success_callback:
            self.on_success_callback(self.authenticated_user)
        self.close()
