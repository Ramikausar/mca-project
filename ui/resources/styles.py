# Central stylesheet and theme definitions for SecureScan Pro

GLOBAL_STYLE = """
QMainWindow {
    background-color: #0B1120;
}

* {
    outline: none;
}

*:focus {
    outline: none;
}

/* Sidebar Styling */
#SidebarFrame {
    background-color: #111827;
    border-right: 1px solid #1F2937;
}

#SidebarTitle {
    color: #00E5FF;
    font-size: 18px;
    font-weight: bold;
    padding: 15px 10px;
    letter-spacing: 1px;
}

/* Sidebar Buttons */
QPushButton.SidebarButton {
    background-color: transparent;
    color: #9CA3AF;
    border: none;
    border-radius: 8px;
    padding: 12px 15px;
    text-align: left;
    font-size: 14px;
    font-weight: 500;
}

QPushButton.SidebarButton:hover {
    background-color: rgba(0, 229, 255, 0.08);
    color: #00E5FF;
}

QPushButton.SidebarButton:checked {
    background-color: rgba(0, 229, 255, 0.15);
    color: #00E5FF;
    border-left: 3px solid #00E5FF;
    border-radius: 0px 8px 8px 0px;
}

/* Top Navigation Bar */
#TopBarFrame {
    background-color: #111827;
    border-bottom: 1px solid #1F2937;
    padding: 10px 20px;
}

#TopBarTitle {
    font-size: 20px;
    font-weight: bold;
    color: #F9FAFB;
}

#TopBarSubtitle {
    font-size: 12px;
    color: #9CA3AF;
}

/* Card Widget (Glassmorphism Effect) */
QFrame.CardFrame {
    background-color: rgba(17, 24, 39, 0.75);
    border: 1px solid #1F2937;
    border-radius: 18px;
}

QLabel.CardTitle {
    color: #00E5FF;
    font-size: 15px;
    font-weight: bold;
    border-left: 3px solid #00E5FF;
    padding-left: 8px;
    margin-bottom: 10px;
}

/* Metric Display Widgets */
QLabel.MetricValue {
    font-size: 28px;
    font-weight: bold;
    color: #F9FAFB;
}

QLabel.MetricLabel {
    font-size: 12px;
    color: #9CA3AF;
    text-transform: uppercase;
}

/* Standard Inputs & Controls */
QLineEdit, QComboBox, QSpinBox, QTextEdit {
    background-color: #1F2937;
    border: 1px solid #374151;
    border-radius: 8px;
    padding: 8px 12px;
    color: #F9FAFB;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QTextEdit:focus {
    border: 1px solid #00E5FF;
}

/* ScrollBars */
QScrollBar:vertical {
    border: none;
    background: #0B1120;
    width: 8px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #374151;
    min-height: 20px;
    border-radius: 4px;
}

QScrollBar::handle:vertical:hover {
    background: #00E5FF;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* Primary/Accent Action Buttons */
QPushButton.PrimaryButton {
    background-color: #00E5FF;
    color: #0B1120;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
}

QPushButton.PrimaryButton:hover {
    background-color: #00B2CC;
}

QPushButton.PrimaryButton:pressed {
    background-color: #008A9E;
}

/* Secondary Actions Buttons */
QPushButton.SecondaryButton {
    background-color: #1F2937;
    color: #F9FAFB;
    border: 1px solid #374151;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
}

QPushButton.SecondaryButton:hover {
    background-color: #374151;
    border-color: #4B5563;
}

/* Danger Action Buttons */
QPushButton.DangerButton {
    background-color: #EF4444;
    color: #FFFFFF;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 13px;
}

QPushButton.DangerButton:hover {
    background-color: #DC2626;
}

/* Status Badges */
QLabel.Badge {
    font-size: 11px;
    font-weight: bold;
    padding: 3px 8px;
    border-radius: 4px;
}

QLabel.BadgeCritical {
    background-color: rgba(239, 68, 68, 0.15);
    color: #EF4444;
    border: 1px solid #EF4444;
}

QLabel.BadgeHigh {
    background-color: rgba(245, 158, 11, 0.15);
    color: #F59E0B;
    border: 1px solid #F59E0B;
}

QLabel.BadgeMedium {
    background-color: rgba(59, 130, 246, 0.15);
    color: #3B82F6;
    border: 1px solid #3B82F6;
}

QLabel.BadgeLow {
    background-color: rgba(16, 185, 129, 0.15);
    color: #10B981;
    border: 1px solid #10B981;
}

QLabel.BadgeInfo {
    background-color: rgba(156, 163, 175, 0.15);
    color: #9CA3AF;
    border: 1px solid #9CA3AF;
}

/* Tables, Lists, and Views styling */
QAbstractItemView {
    outline: none;
}

QTableWidget, QTableView, QListWidget, QListView, QTreeWidget, QTreeView {
    background-color: #111827;
    border: 1px solid #1F2937;
    border-radius: 8px;
    gridline-color: #1F2937;
    outline: none;
}

QTableWidget::item, QTableView::item, QListWidget::item, QListView::item, QTreeWidget::item, QTreeView::item {
    padding: 8px;
    border: none;
    border-bottom: 1px solid #1F2937;
    outline: none;
}

QTableWidget::item:focus, QTableView::item:focus, QListWidget::item:focus, QListView::item:focus, QTreeWidget::item:focus, QTreeView::item:focus {
    outline: none;
    border: none;
    border-bottom: 1px solid #1F2937;
    background-color: rgba(0, 229, 255, 0.12);
}

QTableWidget::item:selected, QTableView::item:selected, QListWidget::item:selected, QListView::item:selected, QTreeWidget::item:selected, QTreeView::item:selected {
    background-color: rgba(0, 229, 255, 0.15);
    color: #00E5FF;
    outline: none;
    border: none;
    border-bottom: 1px solid #1F2937;
}

QTableWidget::item:selected:focus, QTableView::item:selected:focus, QListWidget::item:selected:focus, QListView::item:selected:focus, QTreeWidget::item:selected:focus, QTreeView::item:selected:focus {
    background-color: rgba(0, 229, 255, 0.15);
    color: #00E5FF;
    outline: none;
    border: none;
    border-bottom: 1px solid #1F2937;
}

QHeaderView::section {
    background-color: #1F2937;
    color: #00E5FF;
    font-weight: bold;
    padding: 6px;
    border: none;
    border-bottom: 1px solid #374151;
}

QTabWidget::pane {
    border: 1px solid #1F2937;
    background-color: #111827;
    border-radius: 8px;
}

QTabBar::tab {
    background-color: #1F2937;
    color: #9CA3AF;
    padding: 8px 15px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}

QTabBar::tab:hover {
    background-color: #374151;
    color: #F9FAFB;
}

QTabBar::tab:selected {
    background-color: #111827;
    color: #00E5FF;
    border-bottom: 2px solid #00E5FF;
}

/* Progress Bar */
QProgressBar {
    border: 1px solid #1F2937;
    background-color: #111827;
    border-radius: 6px;
    text-align: center;
    color: #FFFFFF;
    font-weight: bold;
}

QProgressBar::chunk {
    background-color: #00E5FF;
    border-radius: 5px;
}
"""
