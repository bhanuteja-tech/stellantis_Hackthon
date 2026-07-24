"""
Map State Management Module for GestureNav AI
Manages all map-related state for gesture-controlled navigation
"""

from typing import Tuple
from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class MapState:
    """Manages map state for gesture-controlled navigation"""
    
    def __init__(self):
        """Initialize map state with default values"""
        self.center_latitude = config.map.DEFAULT_LOCATION[0]
        self.center_longitude = config.map.DEFAULT_LOCATION[1]
        self.zoom_level = config.map.DEFAULT_ZOOM
        self.current_action = ""
        self.current_mode = "Navigation"
        self.last_gesture = "Idle"
        self.map_ready = False
        self.min_zoom = config.map.MIN_ZOOM
        self.max_zoom = config.map.MAX_ZOOM
        
        logger.info("Map state initialized")
    
    def get_center(self) -> Tuple[float, float]:
        """
        Get current map center coordinates
        
        Returns:
            Tuple of (latitude, longitude)
        """
        return (self.center_latitude, self.center_longitude)
    
    def set_center(self, latitude: float, longitude: float) -> None:
        """
        Set map center coordinates
        
        Args:
            latitude: Center latitude
            longitude: Center longitude
        """
        self.center_latitude = latitude
        self.center_longitude = longitude
        logger.debug(f"Map center updated to ({latitude:.4f}, {longitude:.4f})")
    
    def get_zoom(self) -> int:
        """
        Get current zoom level
        
        Returns:
            Current zoom level
        """
        return self.zoom_level
    
    def set_zoom(self, zoom: int) -> None:
        """
        Set zoom level with validation
        
        Args:
            zoom: New zoom level
        """
        if self.min_zoom <= zoom <= self.max_zoom:
            self.zoom_level = zoom
            logger.debug(f"Zoom level updated to {zoom}")
        else:
            logger.warning(f"Invalid zoom level {zoom}, clamping to valid range")
            self.zoom_level = max(self.min_zoom, min(self.max_zoom, zoom))
    
    def get_current_action(self) -> str:
        """
        Get current action
        
        Returns:
            Current action string
        """
        return self.current_action
    
    def set_current_action(self, action: str) -> None:
        """
        Set current action
        
        Args:
            action: Action string
        """
        self.current_action = action
    
    def get_current_mode(self) -> str:
        """
        Get current mode
        
        Returns:
            Current mode string
        """
        return self.current_mode
    
    def set_current_mode(self, mode: str) -> None:
        """
        Set current mode
        
        Args:
            mode: Mode string
        """
        self.current_mode = mode
    
    def get_last_gesture(self) -> str:
        """
        Get last detected gesture
        
        Returns:
            Last gesture string
        """
        return self.last_gesture
    
    def set_last_gesture(self, gesture: str) -> None:
        """
        Set last detected gesture
        
        Args:
            gesture: Gesture string
        """
        self.last_gesture = gesture
    
    def is_ready(self) -> bool:
        """
        Check if map is ready
        
        Returns:
            True if map is ready, False otherwise
        """
        return self.map_ready
    
    def set_ready(self, ready: bool) -> None:
        """
        Set map ready status
        
        Args:
            ready: Ready status
        """
        self.map_ready = ready
    
    def reset_to_defaults(self) -> None:
        """Reset map state to default values"""
        self.center_latitude = config.map.DEFAULT_LOCATION[0]
        self.center_longitude = config.map.DEFAULT_LOCATION[1]
        self.zoom_level = config.map.DEFAULT_ZOOM
        self.current_action = ""
        self.current_mode = "Navigation"
        self.last_gesture = "Idle"
        logger.info("Map state reset to defaults")
    
    def get_state_dict(self) -> dict:
        """
        Get complete state as dictionary
        
        Returns:
            Dictionary with all state values
        """
        return {
            'center_latitude': self.center_latitude,
            'center_longitude': self.center_longitude,
            'zoom_level': self.zoom_level,
            'current_action': self.current_action,
            'current_mode': self.current_mode,
            'last_gesture': self.last_gesture,
            'map_ready': self.map_ready
        }
