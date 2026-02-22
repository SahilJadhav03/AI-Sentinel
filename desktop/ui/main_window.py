# ==========================================
# Main Window
# ==========================================

import sys
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame, QStatusBar,
    QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
from desktop.ui.dashboard import DashboardWidget
from desktop.ui.logs_viewer import LogsViewerWidget
from desktop.ui.prompt_panel import PromptPanelWidget
from desktop.ui.settings_dialog import SettingsDialog
from desktop.backend_thread import BackendThread
from desktop.api_client import SyncAPIClient
from desktop.config import config
import os


class MainWindow(QMainWindow):
    """AI Sentinel Desktop main application window"""
    
    def __init__(self):
        super().__init__()
        self.backend_thread = None
        self.api_client = None
        self.current_view = "dashboard"
        
        self.setup_window()
        self.setup_ui()
        self.start_backend()
        
        # Check API key on startup
        if not config.has_openai_key():
            QTimer.singleShot(500, self.show_api_key_prompt)
    
    def setup_window(self):
        """Configure main window"""
        self.setWindowTitle("AI Sentinel Desktop")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)
        
        # Set app icon if available (check multiple formats)
        resources_dir = os.path.join(os.path.dirname(__file__), "..", "resources")
        for ext in ["icon.png", "icon.ico", "app_icon.png"]:
            icon_path = os.path.join(resources_dir, ext)
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                break
    
    def setup_ui(self):
        """Build UI components"""
        central_widget = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content area
        content_frame = QFrame()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Views
        self.stack = QStackedWidget()
        
        self.dashboard_view = DashboardWidget()
        self.stack.addWidget(self.dashboard_view)
        
        self.logs_view = LogsViewerWidget()
        self.logs_view.refresh_requested = self.refresh_logs
        self.stack.addWidget(self.logs_view)
        
        self.prompt_view = PromptPanelWidget()
        self.prompt_view.prompt_submitted.connect(self.on_prompt_submitted)
        self.stack.addWidget(self.prompt_view)
        
        content_layout.addWidget(self.stack)
        content_frame.setLayout(content_layout)
        main_layout.addWidget(content_frame, 1)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.status_label = QLabel("Starting backend...")
        self.status_bar.addPermanentWidget(self.status_label)
        self.setStatusBar(self.status_bar)
    
    def create_sidebar(self) -> QFrame:
        """Create navigation sidebar"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setMinimumWidth(220)
        sidebar.setMaximumWidth(220)
        sidebar.setStyleSheet(f"""
            QFrame#sidebar {{
                background-color: #1A1625;
                border-right: 1px solid #2F2C3A;
            }}
            QPushButton {{
                text-align: left;
                padding: 12px 20px;
                border: none;
                border-radius: 0;
                background-color: transparent;
            }}
            QPushButton:hover {{
                background-color: #2A2640;
            }}
            QPushButton:checked {{
                background-color: #6366F1;
                border-left: 4px solid #A5B4FC;
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(4)
        
        # App title
        title = QLabel("🛡️ AI Sentinel")
        title.setObjectName("title")
        title.setStyleSheet("padding: 20px; color: #E9E9EC; font-size: 18px;")
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # Navigation buttons
        self.nav_buttons = []
        
        dashboard_btn = QPushButton("📊 Dashboard")
        dashboard_btn.setCheckable(True)
        dashboard_btn.setChecked(True)
        dashboard_btn.clicked.connect(lambda: self.switch_view(0, "dashboard"))
        self.nav_buttons.append(dashboard_btn)
        layout.addWidget(dashboard_btn)
        
        logs_btn = QPushButton("📝 Audit Logs")
        logs_btn.setCheckable(True)
        logs_btn.clicked.connect(lambda: self.switch_view(1, "logs"))
        self.nav_buttons.append(logs_btn)
        layout.addWidget(logs_btn)
        
        prompt_btn = QPushButton("🧪 Test Lab")
        prompt_btn.setCheckable(True)
        prompt_btn.clicked.connect(lambda: self.switch_view(2, "prompt"))
        self.nav_buttons.append(prompt_btn)
        layout.addWidget(prompt_btn)
        
        layout.addStretch()
        
        # Settings button
        settings_btn = QPushButton("⚙️ Settings")
        settings_btn.clicked.connect(self.show_settings)
        layout.addWidget(settings_btn)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def switch_view(self, index: int, view_name: str):
        """Switch to different view"""
        self.stack.setCurrentIndex(index)
        self.current_view = view_name
        
        # Update button states
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        
        # Load data if needed
        if view_name == "logs" and self.api_client:
            self.refresh_logs()
    
    def start_backend(self):
        """Start FastAPI backend in thread"""
        # Set environment variables from config
        for key, value in config.export_env().items():
            os.environ[key] = value
        
        self.backend_thread = BackendThread()
        self.backend_thread.server_ready.connect(self.on_backend_ready)
        self.backend_thread.server_error.connect(self.on_backend_error)
        self.backend_thread.start()
    
    def on_backend_ready(self, url: str):
        """Backend server started successfully"""
        self.status_label.setText(f"✅ Backend ready: {url}")
        
        # Initialize API client
        self.api_client = SyncAPIClient(url, config.get_gateway_api_key())
        
        # Do health check
        QTimer.singleShot(1000, self.check_health)
    
    def on_backend_error(self, error: str):
        """Backend server error"""
        self.status_label.setText(f"❌ Backend error: {error}")
        QMessageBox.critical(self, "Backend Error", error)
    
    def check_health(self):
        """Check backend health"""
        if not self.api_client:
            return
        
        health = self.api_client.health_check()
        status = health.get("status", "unknown")
        
        if status == "healthy":
            self.status_label.setText("✅ All systems operational")
        else:
            self.status_label.setText(f"⚠️ Status: {status}")
    
    def show_api_key_prompt(self):
        """Prompt user to configure API key"""
        reply = QMessageBox.question(
            self,
            "API Key Required",
            "OpenAI API key not configured. Would you like to configure it now?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.show_settings()
    
    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self)
        dialog.settings_saved.connect(self.on_settings_saved)
        dialog.exec()
    
    def on_settings_saved(self):
        """Handle settings saved"""
        # Update environment
        for key, value in config.export_env().items():
            os.environ[key] = value
        
        QMessageBox.information(
            self,
            "Settings Saved",
            "Settings saved successfully. Some changes may require an app restart."
        )
    
    def on_prompt_submitted(self, prompt: str, options: dict):
        """Handle prompt submission"""
        if not self.api_client:
            self.prompt_view.response_output.setPlainText("❌ Backend not ready")
            return
        
        if not config.has_openai_key():
            self.prompt_view.response_output.setPlainText("❌ Please configure OpenAI API key in Settings")
            return
        
        # Submit to backend
        response = self.api_client.submit_prompt(prompt, **options)
        self.prompt_view.display_response(response)
        
        # Refresh logs if on logs view
        if self.current_view == "logs":
            QTimer.singleShot(500, self.refresh_logs)
    
    def refresh_logs(self):
        """Refresh audit logs"""
        if not self.api_client:
            return
        
        logs = self.api_client.get_logs(limit=100)
        self.logs_view.load_logs(logs)
        
        # Update dashboard stats
        if logs:
            total = len(logs)
            blocked = sum(1 for log in logs if log.get("blocked", False))
            total_risk = sum(log.get("risk_score", 0.0) for log in logs)
            avg_risk = total_risk / total if total > 0 else 0.0
            
            self.dashboard_view.update_stats({
                "total": total,
                "blocked": blocked,
                "avg_risk": avg_risk,
                "status": "Online"
            })
    
    def closeEvent(self, event):
        """Handle window close"""
        # Stop backend
        if self.backend_thread:
            self.backend_thread.stop()
        
        # Close API client
        if self.api_client:
            self.api_client.close()
        
        event.accept()
