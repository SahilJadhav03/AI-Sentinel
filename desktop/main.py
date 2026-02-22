# ==========================================
# AI Sentinel Desktop - Main Entry Point
# ==========================================

import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from desktop.ui.main_window import MainWindow
from desktop.styles import get_stylesheet


def main():
    """Application entry point"""
    # Enable High DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("AI Sentinel Desktop")
    app.setOrganizationName("AI Sentinel")
    app.setApplicationVersion("1.0.0")
    
    # Apply stylesheet
    app.setStyleSheet(get_stylesheet())
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
