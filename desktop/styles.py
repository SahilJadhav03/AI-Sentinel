# ==================================
# Material Design 3 Styles for PySide6
# ==================================

# Color tokens matching web version
COLORS = {
    # Primary
    "primary": "#6366F1",
    "on_primary": "#FFFFFF",
    "primary_container": "#E0E7FF",
    "on_primary_container": "#312E81",
    
    # Secondary
    "secondary": "#10B981",
    "on_secondary": "#FFFFFF",
    "secondary_container": "#D1FAE5",
    "on_secondary_container": "#065F46",
    
    # Error/Warning
    "error": "#EF4444",
    "on_error": "#FFFFFF",
    "warning": "#F59E0B",
    "on_warning": "#FFFFFF",
    
    # Surface (Dark theme)
    "surface": "#1E1B2E",
    "surface_variant": "#2A2640",
    "on_surface": "#E9E9EC",
    "on_surface_variant": "#B8B8BD",
    
    # Outline
    "outline": "#3D3A4B",
    "outline_variant": "#2F2C3A",
}

# Material Design 3 stylesheet (QSS)
DARK_THEME = f"""
/* ==================================
   GLOBAL STYLES
   ================================== */

QWidget {{
    background-color: {COLORS['surface']};
    color: {COLORS['on_surface']};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 14px;
}}

QMainWindow {{
    background-color: {COLORS['surface']};
}}

/* ==================================
   BUTTONS
   ================================== */

QPushButton {{
    background-color: {COLORS['primary']};
    color: {COLORS['on_primary']};
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-weight: 600;
    min-height: 40px;
}}

QPushButton:hover {{
    background-color: #7C3AED;
}}

QPushButton:pressed {{
    background-color: #5B21B6;
}}

QPushButton:disabled {{
    background-color: {COLORS['outline']};
    color: {COLORS['on_surface_variant']};
}}

QPushButton#secondaryButton {{
    background-color: transparent;
    border: 2px solid {COLORS['outline']};
    color: {COLORS['primary']};
}}

QPushButton#secondaryButton:hover {{
    background-color: {COLORS['primary_container']};
}}

/* ==================================
   INPUT FIELDS
   ================================== */

QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface']};
    border: 1px solid {COLORS['outline']};
    border-radius: 8px;
    padding: 12px;
    selection-background-color: {COLORS['primary']};
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border: 2px solid {COLORS['primary']};
}}

/* ==================================
   COMBO BOX (SELECT)
   ================================== */

QComboBox {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface']};
    border: 1px solid {COLORS['outline']};
    border-radius: 8px;
    padding: 8px 12px;
    min-width: 150px;
}}

QComboBox:hover {{
    border-color: {COLORS['primary']};
}}

QComboBox::drop-down {{
    border: none;
    width: 30px;
}}

QComboBox::down-arrow {{
    image: url(none);
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid {COLORS['on_surface']};
    margin-right: 10px;
}}

QComboBox QAbstractItemView {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface']};
    border: 1px solid {COLORS['outline']};
    selection-background-color: {COLORS['primary']};
    selection-color: {COLORS['on_primary']};
}}

/* ==================================
   CARDS
   ================================== */

QFrame#card {{
    background-color: {COLORS['surface_variant']};
    border-radius: 12px;
    border: 1px solid {COLORS['outline_variant']};
}}

/* ==================================
   TABLE WIDGET
   ================================== */

QTableWidget {{
    background-color: {COLORS['surface']};
    alternate-background-color: {COLORS['surface_variant']};
    gridline-color: {COLORS['outline_variant']};
    border: 1px solid {COLORS['outline']};
    border-radius: 8px;
}}

QTableWidget::item {{
    padding: 12px;
    color: {COLORS['on_surface']};
}}

QTableWidget::item:selected {{
    background-color: {COLORS['primary_container']};
    color: {COLORS['on_primary_container']};
}}

QHeaderView::section {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface_variant']};
    padding: 12px;
    border: none;
    border-bottom: 2px solid {COLORS['outline']};
    font-weight: 600;
    text-transform: uppercase;
    font-size: 12px;
}}

/* ==================================
   SCROLL BAR
   ================================== */

QScrollBar:vertical {{
    background-color: {COLORS['surface']};
    width: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS['outline']};
    border-radius: 6px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS['on_surface_variant']};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* ==================================
   LABELS
   ================================== */

QLabel {{
    color: {COLORS['on_surface']};
}}

QLabel#title {{
    font-size: 24px;
    font-weight: 700;
    color: {COLORS['on_surface']};
}}

QLabel#subtitle {{
    font-size: 14px;
    color: {COLORS['on_surface_variant']};
}}

QLabel#metric {{
    font-size: 32px;
    font-weight: 700;
    color: {COLORS['on_surface']};
}}

/* ==================================
   BADGES
   ================================== */

QLabel#badge-critical {{
    background-color: {COLORS['error']};
    color: {COLORS['on_error']};
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
}}

QLabel#badge-high {{
    background-color: {COLORS['warning']};
    color: {COLORS['on_warning']};
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
}}

QLabel#badge-low {{
    background-color: {COLORS['secondary']};
    color: {COLORS['on_secondary']};
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
}}

/* ==================================
   MENU BAR
   ================================== */

QMenuBar {{
    background-color: {COLORS['surface']};
    color: {COLORS['on_surface']};
    border-bottom: 1px solid {COLORS['outline']};
}}

QMenuBar::item:selected {{
    background-color: {COLORS['primary_container']};
}}

QMenu {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface']};
    border: 1px solid {COLORS['outline']};
}}

QMenu::item:selected {{
    background-color: {COLORS['primary_container']};
}}

/* ==================================
   STATUS BAR
   ================================== */

QStatusBar {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface_variant']};
    border-top: 1px solid {COLORS['outline']};
}}

/* ==================================
   PROGRESS BAR
   ================================== */

QProgressBar {{
    background-color: {COLORS['surface_variant']};
    border-radius: 8px;
    text-align: center;
    color: {COLORS['on_surface']};
    height: 8px;
}}

QProgressBar::chunk {{
    background-color: {COLORS['primary']};
    border-radius: 8px;
}}

/* ==================================
   SPIN BOX
   ================================== */

QSpinBox, QDoubleSpinBox {{
    background-color: {COLORS['surface_variant']};
    color: {COLORS['on_surface']};
    border: 1px solid {COLORS['outline']};
    border-radius: 8px;
    padding: 8px;
}}

/* ==================================
   SLIDER
   ================================== */

QSlider::groove:horizontal {{
    background-color: {COLORS['outline']};
    height: 4px;
    border-radius: 2px;
}}

QSlider::handle:horizontal {{
    background-color: {COLORS['primary']};
    width: 16px;
    height: 16px;
    border-radius: 8px;
    margin: -6px 0;
}}

QSlider::handle:horizontal:hover {{
    background-color: #7C3AED;
}}
"""

def get_stylesheet():
    """Get the complete Material Design 3 stylesheet"""
    return DARK_THEME

def get_color(color_name: str) -> str:
    """Get hex color value by name"""
    return COLORS.get(color_name, "#FFFFFF")
