"""
Hand Tracking Module for GestureNav AI
Uses MediaPipe Hands for 21-landmark hand detection and tracking
"""

import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
import mediapipe as mp

from utils.config import config
from utils.logger import get_logger
from utils.helpers import calculate_distance, calculate_midpoint

logger = get_logger(__name__)


class HandTracker:
    """Tracks hands using MediaPipe Hands"""
    
    def __init__(self):
        """Initialize hand tracker with MediaPipe"""
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=config.gesture.MAX_HANDS,
            model_complexity=config.gesture.MODEL_COMPLEXITY,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Connection colors
        self.connection_color = (0, 255, 127)
        self.landmark_color = (255, 0, 0)
        self.bbox_color = (0, 255, 255)
        
        logger.info("Hand tracker initialized with MediaPipe")
    
    def process_frame(self, frame: np.ndarray) -> Tuple[List[Dict], np.ndarray]:
        """
        Process frame to detect hands
        
        Args:
            frame: Input frame (BGR)
            
        Returns:
            Tuple of (hand_data_list, processed_frame)
        """
        try:
            # Convert BGR to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self.hands.process(rgb_frame)
            
            hand_data_list = []
            
            if results.multi_hand_landmarks and results.multi_handedness:
                for idx, (landmarks, handedness) in enumerate(zip(
                    results.multi_hand_landmarks,
                    results.multi_handedness
                )):
                    hand_data = self._extract_hand_data(
                        landmarks, handedness, frame.shape
                    )
                    hand_data_list.append(hand_data)
                    
                    # Draw landmarks and connections
                    self._draw_hand(frame, landmarks)
            
            return hand_data_list, frame
            
        except Exception as e:
            logger.error(f"Hand tracking error: {str(e)}", exc_info=True)
            return [], frame
    
    def _extract_hand_data(
        self,
        landmarks,
        handedness,
        frame_shape: Tuple[int, int, int]
    ) -> Dict:
        """
        Extract hand data from MediaPipe landmarks
        
        Args:
            landmarks: MediaPipe hand landmarks
            handedness: MediaPipe handedness info
            frame_shape: Frame shape (height, width, channels)
            
        Returns:
            Dictionary containing hand data
        """
        height, width = frame_shape[:2]
        
        # Extract landmark coordinates
        landmark_coords = []
        for lm in landmarks.landmark:
            x = int(lm.x * width)
            y = int(lm.y * height)
            landmark_coords.append((x, y))
        
        # Calculate palm center (landmark 9 - middle finger MCP)
        palm_center = landmark_coords[9]
        
        # Calculate bounding box
        x_coords = [coord[0] for coord in landmark_coords]
        y_coords = [coord[1] for coord in landmark_coords]
        bbox = {
            'x_min': min(x_coords),
            'y_min': min(y_coords),
            'x_max': max(x_coords),
            'y_max': max(y_coords)
        }
        
        # Get finger tips (landmarks 4, 8, 12, 16, 20)
        finger_tips = {
            'thumb': landmark_coords[4],
            'index': landmark_coords[8],
            'middle': landmark_coords[12],
            'ring': landmark_coords[16],
            'pinky': landmark_coords[20]
        }
        
        # Get handedness
        hand_label = handedness.classification[0].label
        hand_score = handedness.classification[0].score
        
        return {
            'landmarks': landmark_coords,
            'palm_center': palm_center,
            'bbox': bbox,
            'finger_tips': finger_tips,
            'handedness': hand_label,
            'confidence': hand_score,
            'landmarks_obj': landmarks
        }
    
    def _draw_hand(self, frame: np.ndarray, landmarks) -> None:
        """
        Draw hand landmarks and connections on frame
        
        Args:
            frame: Frame to draw on
            landmarks: MediaPipe landmarks
        """
        # Draw landmarks
        self.mp_draw.draw_landmarks(
            frame,
            landmarks,
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_drawing_styles.get_default_hand_landmarks_style(),
            self.mp_drawing_styles.get_default_hand_connections_style()
        )
    
    def draw_custom_overlay(
        self,
        frame: np.ndarray,
        hand_data: Dict,
        gesture_name: str = "",
        confidence: float = 0.0
    ) -> np.ndarray:
        """
        Draw custom overlay on frame
        
        Args:
            frame: Frame to draw on
            hand_data: Hand data dictionary
            gesture_name: Detected gesture name
            confidence: Gesture confidence
            
        Returns:
            Frame with overlay
        """
        try:
            # Draw bounding box
            bbox = hand_data['bbox']
            cv2.rectangle(
                frame,
                (bbox['x_min'], bbox['y_min']),
                (bbox['x_max'], bbox['y_max']),
                self.bbox_color,
                2
            )
            
            # Draw palm center
            palm_center = hand_data['palm_center']
            cv2.circle(frame, palm_center, 8, (0, 255, 0), -1)
            
            # Draw handedness label
            hand_label = hand_data['handedness']
            label_pos = (bbox['x_min'], bbox['y_min'] - 10)
            cv2.putText(
                frame,
                f"{hand_label} Hand",
                label_pos,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
            
            # Draw gesture name if provided
            if gesture_name:
                gesture_pos = (bbox['x_min'], bbox['y_max'] + 25)
                cv2.putText(
                    frame,
                    f"Gesture: {gesture_name}",
                    gesture_pos,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 255),
                    2
                )
                
                # Draw confidence
                conf_pos = (bbox['x_min'], bbox['y_max'] + 50)
                cv2.putText(
                    frame,
                    f"Confidence: {confidence:.1f}%",
                    conf_pos,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 0),
                    2
                )
            
            return frame
            
        except Exception as e:
            logger.error(f"Custom overlay error: {str(e)}", exc_info=True)
            return frame
    
    def get_finger_states(self, hand_data: Dict) -> Dict[str, bool]:
        """
        Determine if fingers are extended or folded
        
        Args:
            hand_data: Hand data dictionary
            
        Returns:
            Dictionary with finger states (True=extended, False=folded)
        """
        try:
            landmarks = hand_data['landmarks']
            
            # Finger tip and pip indices
            finger_indices = {
                'thumb': (4, 3),
                'index': (8, 6),
                'middle': (12, 10),
                'ring': (16, 14),
                'pinky': (20, 18)
            }
            
            finger_states = {}
            
            for finger_name, (tip_idx, pip_idx) in finger_indices.items():
                tip = landmarks[tip_idx]
                pip = landmarks[pip_idx]
                
                # For thumb, check x distance (different logic)
                if finger_name == 'thumb':
                    # Simple check: tip is further from palm than pip
                    palm = landmarks[9]
                    tip_dist = calculate_distance(tip, palm)
                    pip_dist = calculate_distance(pip, palm)
                    finger_states[finger_name] = tip_dist > pip_dist
                else:
                    # For other fingers, tip is above pip (lower y value)
                    finger_states[finger_name] = tip[1] < pip[1]
            
            return finger_states
            
        except Exception as e:
            logger.error(f"Finger state detection error: {str(e)}", exc_info=True)
            return {finger: False for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']}
    
    def release(self) -> None:
        """Release MediaPipe resources"""
        if self.hands:
            self.hands.close()
        logger.info("Hand tracker resources released")
