# ==========================================
# Dashboard Widget
# ==========================================

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout
)
from PySide6.QtCore import Qt
from desktop.styles import get_color


class DashboardWidget(QWidget):
    """Dashboard view showing KPIs and recent activity"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("Dashboard")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # KPI Cards
        kpi_layout = QGridLayout()
        kpi_layout.setSpacing(16)
        
        self.kpi_cards = {
            "total": self._create_kpi_card("Total Requests", "0", get_color("primary")),
            "blocked": self._create_kpi_card("Blocked", "0", get_color("error")),
            "avg_risk": self._create_kpi_card("Avg Risk Score", "0.0", get_color("warning")),
            "uptime": self._create_kpi_card("Status", "Online", get_color("secondary"))
        }
        
        kpi_layout.addWidget(self.kpi_cards["total"], 0, 0)
        kpi_layout.addWidget(self.kpi_cards["blocked"], 0, 1)
        kpi_layout.addWidget(self.kpi_cards["avg_risk"], 1, 0)
        kpi_layout.addWidget(self.kpi_cards["uptime"], 1, 1)
        
        layout.addLayout(kpi_layout)
        
        # Info
        info = QLabel("Welcome to AI Sentinel Desktop. Configure your OpenAI API key in Settings to get started.")
        info.setObjectName("subtitle")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def _create_kpi_card(self, title: str, value: str, color: str) -> QFrame:
        """Create a KPI card widget"""
        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(120)
        
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(20, 20, 20, 20)
        
        title_label = QLabel(title)
        title_label.setObjectName("subtitle")
        card_layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setObjectName("metric")
        value_label.setStyleSheet(f"color: {color};")
        card_layout.addWidget(value_label)
        
        card_layout.addStretch()
        card.setLayout(card_layout)
        
        return card
    
    def update_stats(self, stats: dict):
        """Update KPI cards with new stats"""
        if "total" in stats:
            self.kpi_cards["total"].findChild(QLabel, "metric").setText(str(stats["total"]))
        if "blocked" in stats:
            self.kpi_cards["blocked"].findChild(QLabel, "metric").setText(str(stats["blocked"]))
        if "avg_risk" in stats:
            self.kpi_cards["avg_risk"].findChild(QLabel, "metric").setText(f"{stats['avg_risk']:.2f}")
        if "status" in stats:
            self.kpi_cards["uptime"].findChild(QLabel, "metric").setText(stats["status"])
