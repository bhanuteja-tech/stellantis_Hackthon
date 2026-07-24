"""
Face Tracking Module for GestureNav AI
Uses MediaPipe Tasks FaceDetector for driver face detection
"""

import cv2
import numpy as np
import os
import time
from typing import Optional, Dict, Tuple
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from utils.config import config
from utils.logger import get_logger
from utils.helpers import calculate_midpoint

logger = get_logger(__name__)

# Path to the face detector model
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'face_detector.tflite')


class FaceTracker:
    """Tracks driver face using MediaPipe Tasks FaceDetector"""
    
    def __init__(self, detection_timeout: float = 2.0):
        """
        Initialize face tracker with MediaPipe Tasks API
        
        Args:
            detection_timeout: Seconds before face is considered lost
        """
        base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
        options = vision.FaceDetectorOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            min_detection_confidence=0.6
        )
        self.detector = vision.FaceDetector.create_from_options(options)
        self._timestamp_ms = 0
        
        self.detection_timeout = detection_timeout
        self.last_detection_time = 0.0
        self.is_face_detected = False
        self.face_lost_time = 0.0
        self.driver_status = "Unknown"
        
        # Drawing colors
        self.bbox_color = (0, 255, 0)
        self.center_color = (255, 0, 255)
        
        logger.info("Face tracker initialized with MediaPipe Tasks API")
    
    def process_frame(self, frame: np.ndarray) -> Tuple[Optional[Dict], np.ndarray]:
        """
        Process frame to detect face
        
        Args:
            frame: Input frame (BGR)
            
        Returns:
            Tuple of (face_data, processed_frame)
        """
        try:
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Create MediaPipe Image
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            
            # Increment timestamp for VIDEO mode
            self._timestamp_ms += 33  # ~30 FPS
            
            # Process with MediaPipe Tasks
            results = self.detector.detect_for_video(mp_image, self._timestamp_ms)
            
            face_data = None
            
            if results.detections:
                # Get the first (primary) face
                detection = results.detections[0]
                face_data = self._extract_face_data(detection, frame.shape)
                
                # Update detection time
                self.last_detection_time = time.time()
                self.is_face_detected = True
                self.driver_status = "Detected"
                
                # Draw face overlay
                self._draw_face(frame, detection)
            else:
                # Check if face is lost
                current_time = time.time()
                if self.is_face_detected and (current_time - self.last_detection_time) > self.detection_timeout:
                    self.is_face_detected = False
                    self.driver_status = "Lost"
                    self.face_lost_time = current_time
                    logger.warning("Driver face not detected")
            
            return face_data, frame
            
        except Exception as e:
            logger.error(f"Face tracking error: {str(e)}", exc_info=True)
            return None, frame
    
    def _extract_face_data(
        self,
        detection,
        frame_shape: Tuple[int, int, int]
    ) -> Dict:
        """
        Extract face data from MediaPipe Tasks detection
        
        Args:
            detection: MediaPipe Tasks Detection object
            frame_shape: Frame shape (height, width, channels)
            
        Returns:
            Dictionary containing face data
        """
        height, width = frame_shape[:2]
        
        # Get bounding box from Tasks API
        bbox = detection.bounding_box
        x_min = bbox.origin_x
        y_min = bbox.origin_y
        box_width = bbox.width
        box_height = bbox.height
        x_max = x_min + box_width
        y_max = y_min + box_height
        
        # Calculate face center
        face_center = calculate_midpoint((x_min, y_min), (x_max, y_max))
        
        # Get confidence from categories
        confidence = detection.categories[0].score if detection.categories else 0.0
        
        return {
            'bbox': {
                'x_min': x_min,
                'y_min': y_min,
                'x_max': x_max,
                'y_max': y_max,
                'width': box_width,
                'height': box_height
            },
            'center': face_center,
            'confidence': confidence
        }
    
    def _draw_face(self, frame: np.ndarray, detection) -> None:
        """
        Draw face detection overlay on frame
        
        Args:
            frame: Frame to draw on
            detection: MediaPipe Tasks Detection object
        """
        try:
            height, width = frame.shape[:2]
            
            # Get bounding box from Tasks API
            bbox = detection.bounding_box
            x_min = bbox.origin_x
            y_min = bbox.origin_y
            box_width = bbox.width
            box_height = bbox.height
            x_max = x_min + box_width
            y_max = y_min + box_height
            
            # Draw bounding box
            color = self.bbox_color if self.driver_status == "Detected" else (0, 0, 255)
            cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, 2)
            
            # Draw face center
            face_center = calculate_midpoint((x_min, y_min), (x_max, y_max))
            cv2.circle(frame, face_center, 5, self.center_color, -1)
            
            # Draw label
            confidence = detection.categories[0].score if detection.categories else 0.0
            label = f"Driver: {confidence:.2f}"
            label_position = (x_min, y_min - 10)
            
            cv2.putText(
                frame,
                label,
                label_position,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
            
        except Exception as e:
            logger.error(f"Face drawing error: {str(e)}", exc_info=True)
    
    def draw_status_overlay(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw driver status overlay on frame
        
        Args:
            frame: Frame to draw on
            
        Returns:
            Frame with status overlay
        """
        try:
            height, width = frame.shape[:2]
            
            # Status text
            status_text = f"Driver: {self.driver_status}"
            
            # Color based on status
            if self.driver_status == "Detected":
                color = (0, 255, 0)
            elif self.driver_status == "Lost":
                color = (0, 0, 255)
            else:
                color = (255, 255, 0)
            
            # Draw status at top of frame
            cv2.putText(
                frame,
                status_text,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )
            
            # If face lost, show warning
            if self.driver_status == "Lost":
                cv2.putText(
                    frame,
                    "PAUSED - Driver Not Detected",
                    (10, height - 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )
            
            return frame
            
        except Exception as e:
            logger.error(f"Status overlay error: {str(e)}", exc_info=True)
            return frame
    
    def get_driver_status(self) -> str:
        """
        Get current driver status
        
        Returns:
            Driver status string
        """
        return self.driver_status
    
    def is_driver_present(self) -> bool:
        """
        Check if driver is present
        
        Returns:
            True if driver detected, False otherwise
        """
        return self.driver_status == "Detected"
    
    def reset(self) -> None:
        """Reset face tracker state"""
        self.last_detection_time = 0.0
        self.is_face_detected = False
        self.driver_status = "Unknown"
        self.face_lost_time = 0.0
        logger.info("Face tracker reset")
    
    def release(self) -> None:
        """Release MediaPipe resources"""
        if self.detector:
            self.detector.close()
        logger.info("Face tracker resources released")
