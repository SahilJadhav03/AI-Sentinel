# ==================================
# Settings Dialog
# ==================================

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QDoubleSpinBox, QGroupBox, QFormLayout
)
from PySide6.QtCore import Signal
from desktop.config import config


class SettingsDialog(QDialog):
    """Settings dialog for configuring API keys and preferences"""
    
    settings_saved = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(500)
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # API Configuration Group
        api_group = QGroupBox("API Configuration")
        api_layout = QFormLayout()
        
        self.openai_key_input = QLineEdit()
        self.openai_key_input.setEchoMode(QLineEdit.Password)
        self.openai_key_input.setPlaceholderText("sk-...")
        api_layout.addRow("OpenAI API Key:", self.openai_key_input)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        # LLM Settings Group
        llm_group = QGroupBox("LLM Settings")
        llm_layout = QFormLayout()
        
        self.model_combo = QComboBox()
        self.model_combo.addItems([
            "gpt-3.5-turbo",
            "gpt-4",
            "gpt-4-turbo-preview"
        ])
        llm_layout.addRow("Default Model:", self.model_combo)
        
        self.temperature_spin = QDoubleSpinBox()
        self.temperature_spin.setRange(0.0, 2.0)
        self.temperature_spin.setSingleStep(0.1)
        self.temperature_spin.setDecimals(1)
        llm_layout.addRow("Temperature:", self.temperature_spin)
        
        self.max_tokens_spin = QComboBox()
        self.max_tokens_spin.addItems(["500", "1000", "2000", "4000"])
        self.max_tokens_spin.setEditable(True)
        llm_layout.addRow("Max Tokens:", self.max_tokens_spin)
        
        llm_group.setLayout(llm_layout)
        layout.addWidget(llm_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_settings)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondaryButton")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_settings(self):
        """Load settings from config"""
        api_key = config.get_openai_key()
        if api_key:
            self.openai_key_input.setText(api_key)
        
        model = config.get("default_model", "gpt-3.5-turbo")
        index = self.model_combo.findText(model)
        if index >= 0:
            self.model_combo.setCurrentIndex(index)
        
        self.temperature_spin.setValue(config.get("temperature", 0.7))
        self.max_tokens_spin.setCurrentText(str(config.get("max_tokens", 1000)))
    
    def save_settings(self):
        """Save settings to config"""
        api_key = self.openai_key_input.text().strip()
        if api_key:
            config.set_openai_key(api_key)
        
        config.set("default_model", self.model_combo.currentText())
        config.set("temperature", self.temperature_spin.value())
        config.set("max_tokens", int(self.max_tokens_spin.currentText()))
        
        self.settings_saved.emit()
        self.accept()
