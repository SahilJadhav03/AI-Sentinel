# ==========================================
# Prompt Panel Widget
# ==========================================

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTextEdit,
    QPushButton, QComboBox, QSlider, QFrame, QGroupBox, QFormLayout
)
from PySide6.QtCore import Qt, Signal
from desktop.config import config
from desktop.styles import get_color


class PromptPanelWidget(QWidget):
    """Prompt submission panel with LLM interaction"""
    
    prompt_submitted = Signal(str, dict)  # prompt, options
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        # Title
        title = QLabel("Test Lab")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Settings
        settings_frame = QFrame()
        settings_frame.setObjectName("card")
        settings_layout = QFormLayout()
        settings_layout.setContentsMargins(16, 16, 16, 16)
        
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "gpt-3.5-turbo",
            "gpt-4",
            "gpt-4-turbo-preview"
        ])
        default_model = config.get("default_model", "gpt-3.5-turbo")
        index = self.model_combo.findText(default_model)
        if index >= 0:
            self.model_combo.setCurrentIndex(index)
        settings_layout.addRow("Model:", self.model_combo)
        
        self.temperature_slider = QSlider(Qt.Horizontal)
        self.temperature_slider.setMinimum(0)
        self.temperature_slider.setMaximum(20)
        self.temperature_slider.setValue(int(config.get("temperature", 0.7) * 10))
        self.temperature_slider.setTickPosition(QSlider.TicksBelow)
        self.temperature_slider.setTickInterval(5)
        
        temp_layout = QHBoxLayout()
        temp_layout.addWidget(self.temperature_slider)
        self.temp_label = QLabel(f"{config.get('temperature', 0.7):.1f}")
        temp_layout.addWidget(self.temp_label)
        self.temperature_slider.valueChanged.connect(
            lambda v: self.temp_label.setText(f"{v/10:.1f}")
        )
        settings_layout.addRow("Temperature:", temp_layout)
        
        settings_frame.setLayout(settings_layout)
        layout.addWidget(settings_frame)
        
        # Prompt Input
        prompt_label = QLabel("Prompt:")
        prompt_label.setObjectName("subtitle")
        layout.addWidget(prompt_label)
        
        self.prompt_input = QTextEdit()
        self.prompt_input.setPlaceholderText("Enter your prompt here...")
        self.prompt_input.setMinimumHeight(120)
        layout.addWidget(self.prompt_input)
        
        # Submit Button
        submit_btn = QPushButton("Submit")
        submit_btn.clicked.connect(self.on_submit)
        submit_btn.setMinimumHeight(44)
        layout.addWidget(submit_btn)
        
        # Security Indicators
        self.security_frame = QFrame()
        self.security_frame.setObjectName("card")
        self.security_frame.setVisible(False)
        security_layout = QVBoxLayout()
        security_layout.setContentsMargins(16, 16, 16, 16)
        
        self.security_title = QLabel("Security Analysis")
        self.security_title.setObjectName("subtitle")
        security_layout.addWidget(self.security_title)
        
        self.security_info = QLabel("")
        self.security_info.setWordWrap(True)
        security_layout.addWidget(self.security_info)
        
        self.security_frame.setLayout(security_layout)
        layout.addWidget(self.security_frame)
        
        # Response
        response_label = QLabel("Response:")
        response_label.setObjectName("subtitle")
        layout.addWidget(response_label)
        
        self.response_output = QTextEdit()
        self.response_output.setReadOnly(True)
        self.response_output.setPlaceholderText("Response will appear here...")
        self.response_output.setMinimumHeight(200)
        layout.addWidget(self.response_output)
        
        self.setLayout(layout)
    
    def on_submit(self):
        """Handle submit button click"""
        prompt = self.prompt_input.toPlainText().strip()
        if not prompt:
            self.response_output.setPlainText("❌ Please enter a prompt")
            return
        
        options = {
            "model": self.model_combo.currentText(),
            "temperature": self.temperature_slider.value() / 10.0,
            "max_tokens": config.get("max_tokens", 1000)
        }
        
        self.prompt_submitted.emit(prompt, options)
        self.response_output.setPlainText("⏳ Processing...")
        self.security_frame.setVisible(False)
    
    def display_response(self, response_data: dict):
        """Display LLM response and security analysis"""
        status_code = response_data.get("status_code", 200)
        data = response_data.get("data", {})
        
        if status_code == 403:
            # Blocked
            self.response_output.setPlainText("🚫 REQUEST BLOCKED BY SECURITY FILTERS\n\nThis prompt was flagged as potentially malicious.")
        elif "error" in response_data:
            self.response_output.setPlainText(f"❌ Error: {response_data['error']}")
        else:
            response_text = data.get("response", "No response")
            self.response_output.setPlainText(response_text)
        
        # Show security analysis
        security = data.get("security", {})
        if security:
            self.show_security_analysis(security)
    
    def show_security_analysis(self, security: dict):
        """Display security analysis"""
        blocked = security.get("blocked", False)
        risk_score = security.get("risk_score", 0.0)
        severity = security.get("severity", "low").upper()
        violations = security.get("violations", [])
        
        # Build info text
        info_parts = [
            f"<b>Risk Score:</b> {risk_score:.2f}/10.0",
            f"<b>Severity:</b> {severity}",
            f"<b>Status:</b> {'🚫 BLOCKED' if blocked else '✅ ALLOWED'}"
        ]
        
        if violations:
            info_parts.append(f"<b>Violations:</b> {', '.join(violations)}")
        
        if security.get("prompt_injection_detected"):
            score = security.get("prompt_injection_score", 0)
            info_parts.append(f"<b>Prompt Injection:</b> Detected ({score:.2f})")
        
        if security.get("hallucination_detected"):
            score = security.get("hallucination_score", 0)
            info_parts.append(f"<b>Hallucination Risk:</b> Detected ({score:.2f})")
        
        self.security_info.setText("<br>".join(info_parts))
        self.security_frame.setVisible(True)
        
        # Change frame color based on severity
        color = get_color("error") if blocked else get_color("secondary")
        self.security_frame.setStyleSheet(f"""
            QFrame#card {{
                border-left: 4px solid {color};
            }}
        """)
    
    def clear_all(self):
        """Clear all fields"""
        self.prompt_input.clear()
        self.response_output.clear()
        self.security_frame.setVisible(False)
