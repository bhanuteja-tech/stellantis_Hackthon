"""
Camera Manager Module for GestureNav AI
Handles webcam capture with automatic reconnection and FPS optimization
"""

import cv2
import threading
import time
from typing import Optional, Tuple
import numpy as np

from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class CameraManager:
    """Manages webcam capture with automatic reconnection"""
    
    def __init__(self):
        """Initialize camera manager"""
        self.camera: Optional[cv2.VideoCapture] = None
        self.camera_id = config.camera.CAMERA_ID
        self.frame_width = config.camera.FRAME_WIDTH
        self.frame_height = config.camera.FRAME_HEIGHT
        self.fps_target = config.camera.FPS_TARGET
        self.is_connected = False
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        self.lock = threading.Lock()
        self.last_frame_time = 0.0
        self.frame_interval = 1.0 / self.fps_target if self.fps_target > 0 else 0.033
    
    def connect(self) -> bool:
        """
        Connect to webcam
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            with self.lock:
                if self.camera is not None and self.camera.isOpened():
                    self.camera.release()
                
                self.camera = cv2.VideoCapture(self.camera_id)
                
                if not self.camera.isOpened():
                    logger.error(f"Failed to open camera {self.camera_id}")
                    return False
                
                # Set camera properties
                self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
                self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
                self.camera.set(cv2.CAP_PROP_FPS, self.fps_target)
                
                # Verify settings
                actual_width = int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH))
                actual_height = int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT))
                
                logger.info(f"Camera connected: {actual_width}x{actual_height}")
                self.is_connected = True
                self.reconnect_attempts = 0
                return True
                
        except Exception as e:
            logger.error(f"Camera connection error: {str(e)}", exc_info=True)
            self.is_connected = False
            return False
    
    def disconnect(self) -> None:
        """Disconnect from webcam"""
        try:
            with self.lock:
                if self.camera is not None:
                    self.camera.release()
                    self.camera = None
                self.is_connected = False
                logger.info("Camera disconnected")
        except Exception as e:
            logger.error(f"Camera disconnect error: {str(e)}", exc_info=True)
    
    def reconnect(self) -> bool:
        """
        Attempt to reconnect to camera
        
        Returns:
            True if reconnection successful, False otherwise
        """
        if self.reconnect_attempts >= self.max_reconnect_attempts:
            logger.error("Max reconnection attempts reached")
            return False
        
        self.reconnect_attempts += 1
        logger.warning(f"Attempting camera reconnection ({self.reconnect_attempts}/{self.max_reconnect_attempts})")
        time.sleep(1.0)  # Wait before reconnecting
        return self.connect()
    
    def read_frame(self) -> Optional[np.ndarray]:
        """
        Read a frame from camera with FPS control
        
        Returns:
            Frame as numpy array or None if failed
        """
        if not self.is_connected or self.camera is None:
            return None
        
        try:
            # FPS control
            current_time = time.time()
            elapsed = current_time - self.last_frame_time
            
            if elapsed < self.frame_interval:
                time.sleep(self.frame_interval - elapsed)
            
            with self.lock:
                success, frame = self.camera.read()
            
            if not success or frame is None:
                logger.warning("Failed to read frame from camera")
                self.is_connected = False
                return None
            
            self.last_frame_time = time.time()
            return frame
            
        except Exception as e:
            logger.error(f"Frame read error: {str(e)}", exc_info=True)
            self.is_connected = False
            return None
    
    def get_frame(self) -> Tuple[Optional[np.ndarray], bool]:
        """
        Get frame with automatic reconnection
        
        Returns:
            Tuple of (frame, is_connected)
        """
        frame = self.read_frame()
        
        if frame is None and not self.is_connected:
            if self.reconnect():
                frame = self.read_frame()
        
        return frame, self.is_connected
    
    def resize_frame(self, frame: np.ndarray, width: int, height: int) -> np.ndarray:
        """
        Resize frame to specified dimensions
        
        Args:
            frame: Input frame
            width: Target width
            height: Target height
            
        Returns:
            Resized frame
        """
        try:
            return cv2.resize(frame, (width, height))
        except Exception as e:
            logger.error(f"Frame resize error: {str(e)}", exc_info=True)
            return frame
    
    def bgr_to_rgb(self, frame: np.ndarray) -> np.ndarray:
        """
        Convert BGR frame to RGB
        
        Args:
            frame: BGR frame
            
        Returns:
            RGB frame
        """
        try:
            return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        except Exception as e:
            logger.error(f"BGR to RGB conversion error: {str(e)}", exc_info=True)
            return frame
    
    def rgb_to_bgr(self, frame: np.ndarray) -> np.ndarray:
        """
        Convert RGB frame to BGR
        
        Args:
            frame: RGB frame
            
        Returns:
            BGR frame
        """
        try:
            return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        except Exception as e:
            logger.error(f"RGB to BGR conversion error: {str(e)}", exc_info=True)
            return frame
    
    def get_properties(self) -> dict:
        """
        Get camera properties
        
        Returns:
            Dictionary of camera properties
        """
        if self.camera is None or not self.is_connected:
            return {}
        
        try:
            with self.lock:
                return {
                    'width': int(self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    'height': int(self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                    'fps': self.camera.get(cv2.CAP_PROP_FPS),
                    'brightness': self.camera.get(cv2.CAP_PROP_BRIGHTNESS),
                    'contrast': self.camera.get(cv2.CAP_PROP_CONTRAST)
                }
        except Exception as e:
            logger.error(f"Get properties error: {str(e)}", exc_info=True)
            return {}
    
    def release(self) -> None:
        """Release camera resources"""
        self.disconnect()
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()
