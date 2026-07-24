"""
Gesture Controller Module for GestureNav AI
Connects Camera, Hand Tracking, Face Detection, and Gesture Detection
Provides a simple interface for the dashboard
"""

import cv2
import numpy as np
from typing import Tuple, Optional, Dict

from vision.camera import CameraManager
from vision.hand_tracking import HandTracker
from vision.face_tracking import FaceTracker
from gesture.gesture_detector import GestureDetector
from utils.config import config
from utils.logger import get_logger
from utils.helpers import FPSCounter

logger = get_logger(__name__)


class GestureController:
    """Main controller connecting all computer vision components"""
    
    def __init__(self):
        """Initialize gesture controller with all components"""
        self.camera = CameraManager()
        self.hand_tracker = HandTracker()
        self.face_tracker = FaceTracker()
        self.gesture_detector = GestureDetector()
        self.fps_counter = FPSCounter()
        
        self.is_initialized = False
        self.is_running = False
        
        logger.info("Gesture controller initialized")
    
    def initialize(self) -> bool:
        """
        Initialize all components
        
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            # Connect camera
            if not self.camera.connect():
                logger.error("Failed to connect camera")
                return False
            
            self.is_initialized = True
            self.is_running = True
            logger.info("Gesture controller initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Controller initialization error: {str(e)}", exc_info=True)
            return False
    
    def get_processed_frame(self) -> Dict:
        """
        Get processed frame with all overlays and gesture information
        
        Returns:
            Dictionary containing:
            - frame: Processed frame with overlays
            - gesture: Current gesture name
            - confidence: Gesture confidence (0-100)
            - fps: Current FPS
            - driver_status: Driver detection status
            - camera_status: Camera connection status
            - hand_detected: Whether hand is detected
        """
        result = {
            'frame': None,
            'gesture': 'Idle',
            'confidence': 0.0,
            'fps': 0,
            'driver_status': 'Unknown',
            'camera_status': 'Disconnected',
            'hand_detected': False
        }
        
        if not self.is_initialized or not self.is_running:
            return result
        
        try:
            # Update FPS
            self.fps_counter.update()
            
            # Get frame from camera
            frame, camera_connected = self.camera.get_frame()
            
            if frame is None:
                result['camera_status'] = 'Disconnected'
                result['fps'] = int(self.fps_counter.get_fps())
                return result
            
            result['camera_status'] = 'Connected' if camera_connected else 'Disconnected'
            
            # Process face detection
            face_data, frame = self.face_tracker.process_frame(frame)
            result['driver_status'] = self.face_tracker.get_driver_status()
            
            # Only process gestures if driver is present
            if self.face_tracker.is_driver_present():
                # Process hand tracking
                hand_data_list, frame = self.hand_tracker.process_frame(frame)
                result['hand_detected'] = len(hand_data_list) > 0
                
                # Process gesture detection for first detected hand
                if hand_data_list:
                    hand_data = hand_data_list[0]
                    gesture, confidence = self.gesture_detector.detect_gesture(hand_data)
                    
                    result['gesture'] = gesture
                    result['confidence'] = confidence
                    
                    # Draw custom overlay with gesture info
                    frame = self.hand_tracker.draw_custom_overlay(
                        frame,
                        hand_data,
                        gesture_name=gesture,
                        confidence=confidence
                    )
                else:
                    result['gesture'] = 'Idle'
                    result['confidence'] = 0.0
            else:
                # Driver not present - pause gesture recognition
                result['gesture'] = 'Paused'
                result['confidence'] = 0.0
                result['hand_detected'] = False
            
            # Draw face status overlay
            frame = self.face_tracker.draw_status_overlay(frame)
            
            # Draw FPS on frame
            fps = int(self.fps_counter.get_fps())
            cv2.putText(
                frame,
                f"FPS: {fps}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )
            
            result['frame'] = frame
            result['fps'] = fps
            
            return result
            
        except Exception as e:
            logger.error(f"Frame processing error: {str(e)}", exc_info=True)
            result['camera_status'] = 'Error'
            return result
    
    def get_rgb_frame(self) -> Optional[np.ndarray]:
        """
        Get processed frame in RGB format for Streamlit
        
        Returns:
            RGB frame or None if error
        """
        result = self.get_processed_frame()
        if result['frame'] is not None:
            return self.camera.bgr_to_rgb(result['frame'])
        return None
    
    def start(self) -> bool:
        """
        Start the gesture controller
        
        Returns:
            True if started successfully, False otherwise
        """
        if not self.is_initialized:
            return self.initialize()
        
        self.is_running = True
        logger.info("Gesture controller started")
        return True
    
    def stop(self) -> None:
        """Stop the gesture controller"""
        self.is_running = False
        logger.info("Gesture controller stopped")
    
    def release(self) -> None:
        """Release all resources"""
        try:
            self.stop()
            self.camera.release()
            self.hand_tracker.release()
            self.face_tracker.release()
            self.gesture_detector.reset()
            self.is_initialized = False
            logger.info("Gesture controller resources released")
        except Exception as e:
            logger.error(f"Controller release error: {str(e)}", exc_info=True)
    
    def get_status(self) -> Dict:
        """
        Get current controller status
        
        Returns:
            Dictionary with status information
        """
        return {
            'initialized': self.is_initialized,
            'running': self.is_running,
            'camera_connected': self.camera.is_connected,
            'driver_status': self.face_tracker.get_driver_status(),
            'fps': int(self.fps_counter.get_fps())
        }
    
    def __enter__(self):
        """Context manager entry"""
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.release()
