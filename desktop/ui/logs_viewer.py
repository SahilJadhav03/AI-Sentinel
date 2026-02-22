# ==========================================
# Logs Viewer Widget
# ==========================================

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QPushButton, QHeaderView, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from datetime import datetime
from desktop.styles import get_color


class LogsViewerWidget(QWidget):
    """Audit logs viewer with table display and filtering"""
    
    log_selected = Signal(int)  # Emits log ID when row clicked
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logs_data = []
        self.filter_mode = "all"  # all, blocked, critical
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("Audit Logs")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Filter buttons
        self.filter_all_btn = QPushButton("All")
        self.filter_all_btn.clicked.connect(lambda: self.set_filter("all"))
        header_layout.addWidget(self.filter_all_btn)
        
        self.filter_blocked_btn = QPushButton("Blocked")
        self.filter_blocked_btn.setObjectName("secondaryButton")
        self.filter_blocked_btn.clicked.connect(lambda: self.set_filter("blocked"))
        header_layout.addWidget(self.filter_blocked_btn)
        
        self.filter_critical_btn = QPushButton("Critical")
        self.filter_critical_btn.setObjectName("secondaryButton")
        self.filter_critical_btn.clicked.connect(lambda: self.set_filter("critical"))
        header_layout.addWidget(self.filter_critical_btn)
        
        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_requested)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Time", "Type", "Severity", "Blocked", "Risk Score"
        ])
        
        # Configure table
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        
        # Column sizing
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Time
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # Type
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Severity
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Blocked
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Risk
        
        self.table.cellClicked.connect(self.on_row_clicked)
        
        layout.addWidget(self.table)
        
        # Status
        self.status_label = QLabel("No logs loaded")
        self.status_label.setObjectName("subtitle")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)
    
    def set_filter(self, mode: str):
        """Set filter mode and update button states"""
        self.filter_mode = mode
        
        # Update button styles
        for btn in [self.filter_all_btn, self.filter_blocked_btn, self.filter_critical_btn]:
            btn.setObjectName("secondaryButton" if btn != self.sender() else "")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        
        self.apply_filter()
    
    def load_logs(self, logs: list):
        """Load logs data from API"""
        self.logs_data = logs
        self.apply_filter()
    
    def apply_filter(self):
        """Apply current filter and populate table"""
        # Filter logs
        filtered = self.logs_data
        
        if self.filter_mode == "blocked":
            filtered = [log for log in self.logs_data if log.get("blocked", False)]
        elif self.filter_mode == "critical":
            filtered = [log for log in self.logs_data if log.get("severity") == "critical"]
        
        # Populate table
        self.table.setRowCount(len(filtered))
        
        for row, log in enumerate(filtered):
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(log.get("id", ""))))
            
            # Time
            timestamp = log.get("created_at", "")
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                    time_str = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    time_str = timestamp[:16]
            else:
                time_str = ""
            self.table.setItem(row, 1, QTableWidgetItem(time_str))
            
            # Type
            log_type = "Injection" if log.get("prompt_injection_detected") else \
                      "Hallucination" if log.get("hallucination_detected") else \
                      "Normal"
            self.table.setItem(row, 2, QTableWidgetItem(log_type))
            
            # Severity
            severity = log.get("severity", "low").upper()
            severity_item = QTableWidgetItem(severity)
            severity_item.setForeground(self._get_severity_color(severity))
            self.table.setItem(row, 3, severity_item)
            
            # Blocked
            blocked = "Yes" if log.get("blocked", False) else "No"
            blocked_item = QTableWidgetItem(blocked)
            if blocked == "Yes":
                blocked_item.setForeground(QColor(get_color("error")))
            self.table.setItem(row, 4, blocked_item)
            
            # Risk Score
            risk = log.get("risk_score", 0.0)
            self.table.setItem(row, 5, QTableWidgetItem(f"{risk:.2f}"))
        
        # Update status
        self.status_label.setText(f"Showing {len(filtered)} of {len(self.logs_data)} logs")
    
    def _get_severity_color(self, severity: str) -> QColor:
        """Get color for severity level"""
        severity = severity.lower()
        if severity == "critical":
            return QColor(get_color("error"))
        elif severity == "high":
            return QColor(get_color("warning"))
        elif severity == "medium":
            return QColor("#F59E0B")
        else:
            return QColor(get_color("secondary"))
    
    def on_row_clicked(self, row: int, column: int):
        """Handle row click"""
        id_item = self.table.item(row, 0)
        if id_item:
            log_id = int(id_item.text())
            self.log_selected.emit(log_id)
    
    def refresh_requested(self):
        """Emit refresh signal (handled by parent)"""
        # This will be connected in main window
        pass
