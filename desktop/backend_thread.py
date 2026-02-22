# ==================================
# FastAPI Backend Thread Wrapper
# ==================================

import sys
import threading
import time
import socket
from contextlib import closing
from PySide6.QtCore import QThread, Signal
import uvicorn
from uvicorn.config import Config

class BackendThread(QThread):
    """
    Runs FastAPI backend in a separate thread.
    Signals when server is ready or encounters errors.
    """
    
    server_ready = Signal(str)  # Emits server URL when ready
    server_error = Signal(str)  # Emits error message
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.port = self._find_free_port()
        self.host = "127.0.0.1"
        self.server = None
        self.should_stop = False
    
    def _find_free_port(self) -> int:
        """Find an available port for the backend server"""
        with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
            s.bind(('', 0))
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            return s.getsockname()[1]
    
    def run(self):
        """Run FastAPI server in this thread"""
        try:
            # Import here to avoid circular imports
            from app.main import app
            
            # Configure uvicorn
            config = Config(
                app=app,
                host=self.host,
                port=self.port,
                log_level="warning",  # Reduce console noise
                access_log=False
            )
            
            self.server = uvicorn.Server(config)
            
            # Notify that server is starting
            server_url = f"http://{self.host}:{self.port}"
            self.server_ready.emit(server_url)
            
            # Run server (blocking)
            self.server.run()
            
        except Exception as e:
            error_msg = f"Backend server error: {str(e)}"
            self.server_error.emit(error_msg)
            print(error_msg, file=sys.stderr)
    
    def stop(self):
        """Stop the backend server gracefully"""
        if self.server:
            self.server.should_exit = True
        self.should_stop = True
        self.wait(3000)  # Wait up to 3 seconds
        if self.isRunning():
            self.terminate()  # Force stop if still running
    
    def get_url(self) -> str:
        """Get the backend server URL"""
        return f"http://{self.host}:{self.port}"
