# ==================================
# WebSocket Support for Real-time Updates
# ==================================

from fastapi import WebSocket, WebSocketDisconnect
from typing import List, Dict, Any
import asyncio
import json
import logging

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.subscriptions: Dict[str, List[WebSocket]] = {
            "logs": [],
            "metrics": [],
            "incidents": []
        }
    
    async def connect(self, websocket: WebSocket, channel: str = "logs"):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        if channel in self.subscriptions:
            self.subscriptions[channel].append(websocket)
        logger.info(f"WebSocket connected to channel: {channel}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove disconnected WebSocket"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        
        for channel in self.subscriptions.values():
            if websocket in channel:
                channel.remove(websocket)
        
        logger.info("WebSocket disconnected")
    
    async def broadcast(self, message: Dict[str, Any], channel: str = "logs"):
        """Broadcast message to all subscribers of a channel"""
        if channel not in self.subscriptions:
            return
        
        disconnected = []
        for connection in self.subscriptions[channel]:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected sockets
        for conn in disconnected:
            self.disconnect(conn)
    
    async def send_personal(self, websocket: WebSocket, message: Dict[str, Any]):
        """Send message to specific connection"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Failed to send message: {e}")


# Global connection manager
ws_manager = ConnectionManager()


async def broadcast_log_update(log_data: Dict[str, Any]):
    """Broadcast new log entry to all subscribers"""
    await ws_manager.broadcast({
        "type": "new_log",
        "data": log_data
    }, channel="logs")


async def broadcast_incident(incident_data: Dict[str, Any]):
    """Broadcast security incident"""
    await ws_manager.broadcast({
        "type": "incident",
        "data": incident_data
    }, channel="incidents")


async def broadcast_metrics(metrics: Dict[str, Any]):
    """Broadcast metrics update"""
    await ws_manager.broadcast({
        "type": "metrics",
        "data": metrics
    }, channel="metrics")
