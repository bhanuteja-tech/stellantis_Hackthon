"""
Gesture Detector Module for GestureNav AI
Recognizes gestures using MediaPipe landmark geometry
No AI/ML training - purely geometric calculations
"""

import numpy as np
from typing import Dict, Optional, Tuple
from collections import deque

from utils.config import config
from utils.logger import get_logger
from utils.helpers import calculate_distance
from gesture.gesture_state import (
    GestureState,
    GestureHistory,
    CooldownTimer,
    Debouncer,
    ConfidenceTracker,
    MovingAverageFilter,
    FalsePositiveFilter
)

logger = get_logger(__name__)


class GestureDetector:
    """Detects gestures from hand landmarks using geometric analysis"""
    
    def __init__(self):
        """Initialize gesture detector with state management"""
        self.gesture_state = GestureState()
        self.gesture_history = GestureHistory(max_history=50)
        self.cooldown_timer = CooldownTimer(cooldown_seconds=0.5)
        self.debouncer = Debouncer(debounce_time=0.3)
        self.confidence_tracker = ConfidenceTracker(window_size=10)
        self.moving_average_filter = MovingAverageFilter(window_size=5)
        self.false_positive_filter = FalsePositiveFilter(
            min_occurrences=3,
            window_seconds=0.8
        )
        
        # Movement tracking
        self.palm_center_history: deque = deque(maxlen=10)
        self.previous_palm_center = None
        self.movement_threshold = 0.05  # Normalized movement threshold
        
        # Pinch tracking
        self.is_pinching = False
        self.pinch_distance_history: deque = deque(maxlen=5)
        
        # Gesture thresholds
        self.pinch_threshold = config.gesture.PINCH_THRESHOLD
        self.swipe_threshold = config.gesture.SWIPE_THRESHOLD
        self.min_gesture_duration = config.gesture.HOLD_DURATION
        
        logger.info("Gesture detector initialized")
    
    def detect_gesture(self, hand_data: Dict) -> Tuple[str, float]:
        """
        Detect gesture from hand data
        
        Args:
            hand_data: Hand data dictionary from hand tracker
            
        Returns:
            Tuple of (gesture_name, confidence)
        """
        try:
            if not hand_data:
                return "Idle", 0.0
            
            # Get finger states
            finger_states = self._get_finger_states(hand_data)
            
            # Detect specific gestures
            gesture = self._classify_gesture(hand_data, finger_states)
            
            # Calculate confidence
            confidence = self._calculate_confidence(hand_data, gesture, finger_states)
            
            # Apply filtering
            filtered_gesture = self.false_positive_filter.update(gesture, confidence)
            
            if filtered_gesture:
                # Update state
                self.gesture_state.update(filtered_gesture, confidence)
                self.gesture_history.add(filtered_gesture, confidence)
                self.confidence_tracker.update(confidence)
                
                # Check stability
                if self.gesture_state.gesture_duration >= self.min_gesture_duration:
                    self.gesture_state.mark_stable()
                
                return filtered_gesture, confidence
            
            return "Idle", 0.0
            
        except Exception as e:
            logger.error(f"Gesture detection error: {str(e)}", exc_info=True)
            return "Idle", 0.0
    
    def _get_finger_states(self, hand_data: Dict) -> Dict[str, bool]:
        """
        Get finger extension states
        
        Args:
            hand_data: Hand data dictionary
            
        Returns:
            Dictionary of finger states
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
                
                if finger_name == 'thumb':
                    # Thumb: check distance from palm
                    palm = landmarks[9]
                    tip_dist = calculate_distance(tip, palm)
                    pip_dist = calculate_distance(pip, palm)
                    finger_states[finger_name] = tip_dist > pip_dist
                else:
                    # Other fingers: tip is above pip
                    finger_states[finger_name] = tip[1] < pip[1]
            
            return finger_states
            
        except Exception as e:
            logger.error(f"Finger state error: {str(e)}", exc_info=True)
            return {finger: False for finger in ['thumb', 'index', 'middle', 'ring', 'pinky']}
    
    def _classify_gesture(
        self,
        hand_data: Dict,
        finger_states: Dict[str, bool]
    ) -> str:
        """
        Classify gesture based on finger states and movement
        
        Args:
            hand_data: Hand data dictionary
            finger_states: Finger extension states
            
        Returns:
            Detected gesture name
        """
        try:
            # Check for pinch
            pinch_gesture = self._detect_pinch(hand_data)
            if pinch_gesture:
                return pinch_gesture
            
            # Check for open palm
            if self._is_open_palm(finger_states):
                return "Open Palm"
            
            # Check for closed fist
            if self._is_closed_fist(finger_states):
                return "Closed Fist"
            
            # Check for movement gestures
            movement_gesture = self._detect_movement(hand_data)
            if movement_gesture:
                return movement_gesture
            
            return "Idle"
            
        except Exception as e:
            logger.error(f"Gesture classification error: {str(e)}", exc_info=True)
            return "Idle"
    
    def _detect_pinch(self, hand_data: Dict) -> Optional[str]:
        """
        Detect pinch gesture (thumb and index finger together)
        
        Args:
            hand_data: Hand data dictionary
            
        Returns:
            "Pinch" or "Pinch Release" or None
        """
        try:
            finger_tips = hand_data['finger_tips']
            thumb_tip = finger_tips['thumb']
            index_tip = finger_tips['index']
            
            # Calculate distance
            distance = calculate_distance(thumb_tip, index_tip)
            self.pinch_distance_history.append(distance)
            
            # Normalize distance (approximate based on frame size)
            bbox = hand_data['bbox']
            frame_diagonal = ((bbox['x_max'] - bbox['x_min']) ** 2 + 
                            (bbox['y_max'] - bbox['y_min']) ** 2) ** 0.5
            normalized_distance = distance / frame_diagonal if frame_diagonal > 0 else 1.0
            
            # Check pinch threshold
            if normalized_distance < self.pinch_threshold:
                if not self.is_pinching:
                    self.is_pinching = True
                    return "Pinch"
            else:
                if self.is_pinching:
                    self.is_pinching = False
                    return "Pinch Release"
            
            return None
            
        except Exception as e:
            logger.error(f"Pinch detection error: {str(e)}", exc_info=True)
            return None
    
    def _is_open_palm(self, finger_states: Dict[str, bool]) -> bool:
        """
        Check if hand is in open palm gesture
        
        Args:
            finger_states: Finger extension states
            
        Returns:
            True if open palm, False otherwise
        """
        # All fingers extended
        return all(finger_states.values())
    
    def _is_closed_fist(self, finger_states: Dict[str, bool]) -> bool:
        """
        Check if hand is in closed fist gesture
        
        Args:
            finger_states: Finger extension states
            
        Returns:
            True if closed fist, False otherwise
        """
        # All fingers folded (except thumb can be either)
        return (not finger_states['index'] and 
                not finger_states['middle'] and 
                not finger_states['ring'] and 
                not finger_states['pinky'])
    
    def _detect_movement(self, hand_data: Dict) -> Optional[str]:
        """
        Detect movement gestures (left, right, up, down)
        
        Args:
            hand_data: Hand data dictionary
            
        Returns:
            Movement gesture name or None
        """
        try:
            palm_center = hand_data['palm_center']
            bbox = hand_data['bbox']
            
            # Normalize palm center
            width = bbox['x_max'] - bbox['x_min']
            height = bbox['y_max'] - bbox['y_min']
            norm_center = (
                palm_center[0] / (bbox['x_max'] + width),
                palm_center[1] / (bbox['y_max'] + height)
            )
            
            # Track palm center history
            self.palm_center_history.append(norm_center)
            
            if len(self.palm_center_history) < 3:
                return None
            
            # Calculate movement vector
            recent_centers = list(self.palm_center_history)[-3:]
            movement_x = recent_centers[-1][0] - recent_centers[0][0]
            movement_y = recent_centers[-1][1] - recent_centers[0][1]
            
            # Determine direction based on movement
            if abs(movement_x) > abs(movement_y):
                # Horizontal movement
                if abs(movement_x) > self.swipe_threshold:
                    if movement_x > 0:
                        return "Move Right"
                    else:
                        return "Move Left"
            else:
                # Vertical movement
                if abs(movement_y) > self.swipe_threshold:
                    if movement_y > 0:
                        return "Move Down"
                    else:
                        return "Move Up"
            
            return None
            
        except Exception as e:
            logger.error(f"Movement detection error: {str(e)}", exc_info=True)
            return None
    
    def _calculate_confidence(
        self,
        hand_data: Dict,
        gesture: str,
        finger_states: Dict[str, bool]
    ) -> float:
        """
        Calculate gesture confidence score (0-100)
        
        Args:
            hand_data: Hand data dictionary
            gesture: Detected gesture
            finger_states: Finger extension states
            
        Returns:
            Confidence score (0-100)
        """
        try:
            base_confidence = hand_data.get('confidence', 0.0) * 100
            
            # Adjust confidence based on gesture type
            if gesture == "Idle":
                return 0.0
            
            # Boost confidence for clear gestures
            if gesture in ["Open Palm", "Closed Fist"]:
                # Check finger state consistency
                if gesture == "Open Palm" and all(finger_states.values()):
                    return min(95, base_confidence + 20)
                elif gesture == "Closed Fist" and not any([finger_states['index'], 
                                                          finger_states['middle'],
                                                          finger_states['ring'],
                                                          finger_states['pinky']]):
                    return min(95, base_confidence + 20)
            
            # Movement gestures have lower base confidence
            if gesture.startswith("Move"):
                return min(85, base_confidence + 15)
            
            # Pinch gestures
            if gesture in ["Pinch", "Pinch Release"]:
                return min(90, base_confidence + 25)
            
            return base_confidence
            
        except Exception as e:
            logger.error(f"Confidence calculation error: {str(e)}", exc_info=True)
            return 50.0
    
    def get_current_gesture(self) -> Dict:
        """
        Get current gesture state
        
        Returns:
            Dictionary with current gesture information
        """
        return self.gesture_state.get_state()
    
    def get_gesture_history(self, count: int = 5) -> list:
        """
        Get recent gesture history
        
        Args:
            count: Number of recent gestures to return
            
        Returns:
            List of recent gesture entries
        """
        return self.gesture_history.get_recent(count)
    
    def reset(self) -> None:
        """Reset gesture detector state"""
        self.gesture_state.reset()
        self.gesture_history.clear()
        self.cooldown_timer.reset()
        self.debouncer.reset()
        self.confidence_tracker.reset()
        self.moving_average_filter.reset()
        self.false_positive_filter.reset()
        self.palm_center_history.clear()
        self.previous_palm_center = None
        self.is_pinching = False
        self.pinch_distance_history.clear()
        logger.info("Gesture detector reset")
