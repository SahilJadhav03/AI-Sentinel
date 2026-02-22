# AI Sentinel Desktop 🛡️

**Native Windows Application** - Standalone AI governance tool with no browser required

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![PySide6](https://img.shields.io/badge/PySide6-6.6-green.svg)](https://www.qt.io/qt-for-python)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## 🎯 Overview

AI Sentinel Desktop brings the full power of AI governance to your Windows desktop as a native application. Built with **PySide6** (Qt for Python), it provides a Material Design 3 interface with all the security features of the web version, packaged into a standalone `.exe`.

**No web browser needed. No server setup required. Just install and run.**

---

## ✨ Features

✅ **Native Windows GUI** - PySide6 with Material Design 3 styling  
✅ **Embedded Backend** - FastAPI runs locally in background thread  
✅ **Prompt Injection Detection** - Real-time security analysis  
✅ **Hallucination Checking** - Confidence scoring and validation  
✅ **Audit Logging** - Local SQLite database, exportable  
✅ **Encrypted Config** - API keys secured with Fernet encryption  
✅ **Professional Installer** - Start Menu, Desktop icon, Uninstaller  
✅ **No Dependencies** - Everything bundled in single executable  

---

## 🚀 Quick Start

### Option 1: Use Pre-built Installer (Recommended)

1. Download `AI_Sentinel_Setup.exe` from releases
2. Run installer and follow wizard
3. Launch from Start Menu or Desktop icon
4. Enter your OpenAI API key in Settings
5. Start using!

### Option 2: Build from Source

**Prerequisites:**
- Python 3.11+
- Git

**Steps:**

```powershell
# 1. Clone repository
git clone https://github.com/yourusername/ai-sentinel.git
cd ai-sentinel

# 2. Run setup script
.\setup.ps1

# 3. Install desktop dependencies
pip install -r requirements-desktop.txt

# 4. Run app in development mode
python desktop/main.py
```

---

## 🏗️ Building Executable

### Build .exe

```powershell
# Run build script
.\build_desktop.ps1

# Or manually:
pyinstaller AI_Sentinel.spec --clean
```

**Output:** `dist/AI_Sentinel.exe` (~100-150 MB)

### Create Installer

1. **Install Inno Setup:**
   - Download from https://jrsoftware.org/isdl.php
   - Install with default options

2. **Compile installer:**
   ```powershell
   iscc installer.iss
   ```

3. **Output:** `Output/AI_Sentinel_Setup.exe`

---

## 📖 Usage

### First Launch

On first launch, the app will:
1. Start local backend server (automatic)
2. Prompt for OpenAI API key (if not configured)
3. Create config folder in `%LOCALAPPDATA%\AI Sentinel`

### Main Interface

**Dashboard**
- View total requests, blocked count, avg risk score
- System status indicator

**Audit Logs**
- Table view of all LLM interactions
- Filter by status (All, Blocked, Critical)
- Color-coded severity levels
- Export logs (future feature)

**Test Lab**
- Submit prompts to test LLM responses
- Adjust model, temperature, max tokens
- Real-time security analysis display
- View prompt injection and hallucination scores

**Settings**
- Configure OpenAI API key (encrypted storage)
- Set default model and parameters
- Customize application preferences

---

## ⚙️ Configuration

All settings stored in: `%LOCALAPPDATA%\AI Sentinel\config.json`

**Configuration Options:**
```json
{
  "api_key_encrypted": "<encrypted>",
  "default_model": "gpt-3.5-turbo",
  "temperature": 0.7,
  "max_tokens": 1000,
  "theme": "dark",
  "database_path": "audit_logs.db"
}
```

**Database Location:** `%LOCALAPPDATA%\AI Sentinel\audit_logs.db`

---

## 🔒 Security

### API Key Storage
- API keys encrypted using **Fernet** (symmetric encryption)
- Encryption key unique per installation
- Stored in `%LOCALAPPDATA%\AI Sentinel\key.bin`
- Never transmitted or logged

### Local Backend
- Binds to `127.0.0.1` only (no external access)
- Random port selection (avoids conflicts)
- Authenticated with internal gateway key
- Shuts down gracefully on app close

### Audit Trail
- All interactions logged locally
- Immutable append-only database
- Includes full security analysis
- SQLite database for easy querying

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────┐
│      PySide6 GUI (Main Thread)          │
│  ┌────────────────────────────────────┐  │
│  │ Main Window                        │  │
│  │  ├─ Dashboard View                 │  │
│  │  ├─ Logs Viewer (QTableWidget)     │  │
│  │  ├─ Prompt Panel (QTextEdit)       │  │
│  │  └─ Settings Dialog                │  │
│  └────────────────────────────────────┘  │
│               ↕ Qt Signals/Slots          │
│  ┌────────────────────────────────────┐  │
│  │ Backend Thread (QThread)           │  │
│  │  └─ FastAPI (uvicorn on 127.0.0.1) │  │
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
         ↓ HTTP (localhost)
    ┌──────────┐       ┌────────┐
    │ OpenAI   │       │ SQLite │
    │   API    │       │   DB   │
    └──────────┘       └────────┘
```

---

## 📁 Project Structure

```
AI_Sentinal/
├── desktop/                    # Desktop app source
│   ├── main.py                # Entry point
│   ├── styles.py              # Material Design QSS
│   ├── config.py              # Config manager
│   ├── backend_thread.py      # FastAPI thread wrapper
│   ├── api_client.py          # HTTP client
│   ├── ui/
│   │   ├── main_window.py     # Main window
│   │   ├── dashboard.py       # Dashboard view
│   │   ├── logs_viewer.py     # Logs table
│   │   ├── prompt_panel.py    # Prompt input
│   │   └── settings_dialog.py # Settings
│   └── resources/
│       ├── icon.ico           # App icon
│       └── config.json        # Default config
├── app/                        # Backend (shared)
├── AI_Sentinel.spec           # PyInstaller spec
├── installer.iss              # Inno Setup script
├── build_desktop.ps1          # Build script
└── README_DESKTOP.md          # This file
```

---

## 🐛 Troubleshooting

### App Won't Start
- **Check logs:** `%TEMP%\ai_sentinel.log`
- **Run in console mode:** Change `console=False` to `console=True` in `.spec`
- **Rebuild:** `pyinstaller AI_Sentinel.spec --clean`

### Backend Error
- **Port conflict:** App will auto-select new port
- **Missing dependencies:** Reinstall with `pip install -r requirements.txt`

### API Key Error
- **Delete config:** Remove `%LOCALAPPDATA%\AI Sentinel` folder
- **Re-enter key:** Open Settings and re-enter API key

### Database Locked
- **Close app completely:** Check Task Manager
- **Delete DB:** Remove `audit_logs.db` (will recreate)

---

## 🔧 Development

### Run in Development Mode

```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Run directly
python desktop/main.py
```

### Modify UI

1. Edit files in `desktop/ui/`
2. Update styles in `desktop/styles.py`
3. Run app to see changes

### Debug Backend

Set environment variable for verbose logging:
```powershell
$env:LOG_LEVEL="DEBUG"
python desktop/main.py
```

---

## 📊 Bundle Size Optimization

**Current size:** ~140 MB (single file)

Reduce by excluding unused Qt modules:
```python
# In AI_Sentinel.spec
excludes=[
    'PySide6.QtWebEngineWidgets',
    'PySide6.QtPrintSupport',
    'PySide6.Qt3D',
]
```

---

## 🎯 Roadmap

**v1.1:**
- [ ] Auto-update mechanism
- [ ] Export logs to CSV
- [ ] Dark/Light theme toggle
- [ ] System tray icon

**v1.2:**
- [ ] Multiple API provider support
- [ ] Custom filter rules
- [ ] Data visualization charts

**v2.0:**
- [ ] Multi-language support
- [ ] Plugin system
- [ ] Cloud sync (optional)

---

## 📄 System Requirements

**Minimum:**
- Windows 10 (64-bit)
- 4 GB RAM
- 200 MB disk space

**Recommended:**
- Windows 11 (64-bit)
- 8 GB RAM
- 500 MB disk space
- Internet connection (for OpenAI API)

---

## 🤝 Contributing

Desktop app contributions welcome!

**Focus areas:**
- UI/UX improvements
- Performance optimization
- Bug fixes
- Documentation

---

## 📝 License

MIT License - See [LICENSE](../LICENSE) file

---

## 🙋 Support

- **Issues:** GitHub Issues
- **Documentation:** See `/docs`
- **Web Version:** See [README.md](../README.md)

---

**Built with ❤️ using Python, PySide6, FastAPI, and Material Design 3**

---

## 📸 Screenshots

### Dashboard
![Dashboard View](screenshots/dashboard.png)

### Test Lab
![Test Lab](screenshots/testlab.png)

### Audit Logs
![Logs Viewer](screenshots/logs.png)

*(Screenshots coming soon)*
