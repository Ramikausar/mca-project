from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QLineEdit,
    QTextEdit, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox
)
from PySide6.QtCore import Qt
from database.repository import SecureScanRepository
from core.helpers import create_card_title

class ProjectsPage(QWidget):
    """Projects panel allowing creation, listing, auditing and deletion of scan organization entities."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Main horizontal layout dividing project creation and projects list
        hbox = QHBoxLayout()
        hbox.setSpacing(20)

        # LEFT COLUMN: Create Project Card
        create_frame = QFrame()
        create_frame.setProperty("class", "CardFrame")
        create_frame.setFixedWidth(300)
        create_vbox = QVBoxLayout(create_frame)
        create_vbox.setContentsMargins(15, 15, 15, 15)
        create_vbox.setSpacing(12)

        create_vbox.addWidget(create_card_title("New Project Creation", create_frame))

        create_vbox.addWidget(QLabel("Project Name:", create_frame))
        self.edit_name = QLineEdit()
        self.edit_name.setPlaceholderText("Enter unique name...")
        create_vbox.addWidget(self.edit_name)

        create_vbox.addWidget(QLabel("Description Details:", create_frame))
        self.edit_desc = QTextEdit()
        self.edit_desc.setPlaceholderText("Optional description details...")
        self.edit_desc.setMaximumHeight(150)
        create_vbox.addWidget(self.edit_desc)

        self.btn_create = QPushButton("Create Project Entity")
        self.btn_create.setProperty("class", "PrimaryButton")
        self.btn_create.clicked.connect(self.create_project)
        create_vbox.addWidget(self.btn_create)
        create_vbox.addStretch()

        hbox.addWidget(create_frame)

        # RIGHT COLUMN: Projects Table & Details
        right_widget = QWidget()
        right_vbox = QVBoxLayout(right_widget)
        right_vbox.setContentsMargins(0, 0, 0, 0)
        right_vbox.setSpacing(15)

        table_frame = QFrame()
        table_frame.setProperty("class", "CardFrame")
        table_vbox = QVBoxLayout(table_frame)
        table_vbox.setContentsMargins(15, 15, 15, 15)
        table_vbox.addWidget(create_card_title("Active Projects Inventory", table_frame))

        self.table_projects = QTableWidget(0, 4)
        self.table_projects.setHorizontalHeaderLabels(["ID", "Project Name", "Description Details", "Created Date"])
        self.table_projects.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_projects.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table_projects.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table_projects.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_projects.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_projects.setFocusPolicy(Qt.NoFocus)
        table_vbox.addWidget(self.table_projects)

        right_vbox.addWidget(table_frame)

        # Action Buttons
        actions_hbox = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh Table")
        self.btn_refresh.setProperty("class", "SecondaryButton")
        self.btn_refresh.clicked.connect(self.load_projects)
        actions_hbox.addWidget(self.btn_refresh)

        right_vbox.addLayout(actions_hbox)

        hbox.addWidget(right_widget)
        layout.addLayout(hbox)

        # Load initial data
        self.load_projects()

    def load_projects(self):
        """Loads projects from repository and populates the table view."""
        self.table_projects.setRowCount(0)
        projects = SecureScanRepository.list_projects()
        
        for p in projects:
            row = self.table_projects.rowCount()
            self.table_projects.insertRow(row)
            
            self.table_projects.setItem(row, 0, QTableWidgetItem(str(p.id)))
            self.table_projects.setItem(row, 1, QTableWidgetItem(p.name))
            self.table_projects.setItem(row, 2, QTableWidgetItem(p.description or "No description"))
            
            created_str = p.created_at.strftime("%Y-%m-%d %H:%M") if p.created_at else "N/A"
            self.table_projects.setItem(row, 3, QTableWidgetItem(created_str))

    def create_project(self):
        name = self.edit_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Invalid Name", "Please enter a project name.")
            return

        desc = self.edit_desc.toPlainText().strip()
        
        proj = SecureScanRepository.get_or_create_project(name, desc)
        if proj:
            QMessageBox.information(self, "Success", f"Project '{name}' created successfully.")
            self.edit_name.clear()
            self.edit_desc.clear()
            self.load_projects()
            if self.main_window:
                self.main_window.refresh_data()
        else:
            QMessageBox.critical(self, "Error", "Failed to create the project. Name might already be in use.")

    def refresh_data(self):
        self.load_projects()
