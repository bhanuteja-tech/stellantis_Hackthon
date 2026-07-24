"""
Gesture State Management Module for GestureNav AI
Contains reusable state management classes for gesture recognition
These classes do NOT depend on Streamlit
"""

import time
from typing import List, Optional, Tuple
from collections import deque
from utils.logger import get_logger

logger = get_logger(__name__)


class GestureState:
    """Manages current gesture state and transitions"""
    
    def __init__(self):
        """Initialize gesture state"""
        self.current_gesture = "Idle"
        self.previous_gesture = "Idle"
        self.gesture_start_time = 0.0
        self.gesture_duration = 0.0
        self.is_gesture_stable = False
        self.gesture_confidence = 0.0
    
    def update(self, gesture: str, confidence: float) -> None:
        """
        Update gesture state
        
        Args:
            gesture: Detected gesture name
            confidence: Gesture confidence score (0-100)
        """
        if gesture != self.current_gesture:
            self.previous_gesture = self.current_gesture
            self.current_gesture = gesture
            self.gesture_start_time = time.time()
            self.is_gesture_stable = False
            logger.debug(f"Gesture transition: {self.previous_gesture} -> {gesture}")
        
        self.gesture_confidence = confidence
        self.gesture_duration = time.time() - self.gesture_start_time
    
    def mark_stable(self) -> None:
        """Mark current gesture as stable"""
        self.is_gesture_stable = True
    
    def reset(self) -> None:
        """Reset gesture state to idle"""
        self.current_gesture = "Idle"
        self.previous_gesture = "Idle"
        self.gesture_start_time = 0.0
        self.gesture_duration = 0.0
        self.is_gesture_stable = False
        self.gesture_confidence = 0.0
    
    def get_state(self) -> dict:
        """Get current gesture state as dictionary"""
        return {
            'gesture': self.current_gesture,
            'previous_gesture': self.previous_gesture,
            'duration': self.gesture_duration,
            'is_stable': self.is_gesture_stable,
            'confidence': self.gesture_confidence
        }


class GestureHistory:
    """Manages gesture history for tracking patterns"""
    
    def __init__(self, max_history: int = 50):
        """
        Initialize gesture history
        
        Args:
            max_history: Maximum number of gestures to store
        """
        self.max_history = max_history
        self.history: List[dict] = []
    
    def add(self, gesture: str, confidence: float, timestamp: Optional[float] = None) -> None:
        """
        Add gesture to history
        
        Args:
            gesture: Gesture name
            confidence: Gesture confidence
            timestamp: Optional timestamp (defaults to current time)
        """
        if timestamp is None:
            timestamp = time.time()
        
        entry = {
            'gesture': gesture,
            'confidence': confidence,
            'timestamp': timestamp
        }
        
        self.history.append(entry)
        
        # Maintain max history size
        if len(self.history) > self.max_history:
            self.history.pop(0)
    
    def get_recent(self, count: int = 5) -> List[dict]:
        """
        Get recent gestures from history
        
        Args:
            count: Number of recent gestures to return
            
        Returns:
            List of recent gesture entries
        """
        return self.history[-count:] if self.history else []
    
    def get_frequency(self, gesture: str, window_seconds: float = 5.0) -> int:
        """
        Get frequency of a gesture in recent time window
        
        Args:
            gesture: Gesture to count
            window_seconds: Time window in seconds
            
        Returns:
            Count of gesture occurrences in window
        """
        current_time = time.time()
        count = 0
        
        for entry in self.history:
            if entry['gesture'] == gesture and (current_time - entry['timestamp']) <= window_seconds:
                count += 1
        
        return count
    
    def clear(self) -> None:
        """Clear gesture history"""
        self.history.clear()
    
    def get_all(self) -> List[dict]:
        """Get all gesture history"""
        return self.history.copy()


class CooldownTimer:
    """Manages cooldown periods between gesture actions"""
    
    def __init__(self, cooldown_seconds: float = 1.0):
        """
        Initialize cooldown timer
        
        Args:
            cooldown_seconds: Cooldown duration in seconds
        """
        self.cooldown_seconds = cooldown_seconds
        self.last_trigger_time = 0.0
    
    def can_trigger(self) -> bool:
        """
        Check if action can be triggered (cooldown expired)
        
        Returns:
            True if cooldown has expired, False otherwise
        """
        current_time = time.time()
        return (current_time - self.last_trigger_time) >= self.cooldown_seconds
    
    def trigger(self) -> None:
        """Record that action was triggered"""
        self.last_trigger_time = time.time()
    
    def reset(self) -> None:
        """Reset cooldown timer"""
        self.last_trigger_time = 0.0
    
    def get_remaining(self) -> float:
        """
        Get remaining cooldown time
        
        Returns:
            Remaining cooldown seconds (0 if expired)
        """
        current_time = time.time()
        elapsed = current_time - self.last_trigger_time
        remaining = self.cooldown_seconds - elapsed
        return max(0.0, remaining)


class Debouncer:
    """Debounces rapid state changes to prevent flickering"""
    
    def __init__(self, debounce_time: float = 0.3):
        """
        Initialize debouncer
        
        Args:
            debounce_time: Minimum time between state changes
        """
        self.debounce_time = debounce_time
        self.last_state = None
        self.last_change_time = 0.0
    
    def update(self, state: str) -> Optional[str]:
        """
        Update debounced state
        
        Args:
            state: New state to consider
            
        Returns:
            Debounced state if change accepted, None otherwise
        """
        current_time = time.time()
        
        if self.last_state is None:
            self.last_state = state
            self.last_change_time = current_time
            return state
        
        if state != self.last_state:
            if (current_time - self.last_change_time) >= self.debounce_time:
                self.last_state = state
                self.last_change_time = current_time
                return state
        
        return None
    
    def reset(self) -> None:
        """Reset debouncer state"""
        self.last_state = None
        self.last_change_time = 0.0


class ConfidenceTracker:
    """Tracks and smooths confidence scores"""
    
    def __init__(self, window_size: int = 10):
        """
        Initialize confidence tracker
        
        Args:
            window_size: Number of samples to average
        """
        self.window_size = window_size
        self.confidences: deque = deque(maxlen=window_size)
    
    def update(self, confidence: float) -> float:
        """
        Update confidence tracker
        
        Args:
            confidence: New confidence value (0-100)
            
        Returns:
            Smoothed confidence value
        """
        self.confidences.append(confidence)
        
        if len(self.confidences) == 0:
            return 0.0
        
        return sum(self.confidences) / len(self.confidences)
    
    def get_average(self) -> float:
        """
        Get current average confidence
        
        Returns:
            Average confidence value
        """
        if len(self.confidences) == 0:
            return 0.0
        return sum(self.confidences) / len(self.confidences)
    
    def reset(self) -> None:
        """Reset confidence tracker"""
        self.confidences.clear()


class MovingAverageFilter:
    """Generic moving average filter for smoothing values"""
    
    def __init__(self, window_size: int = 5):
        """
        Initialize moving average filter
        
        Args:
            window_size: Number of samples to average
        """
        self.window_size = window_size
        self.values: deque = deque(maxlen=window_size)
    
    def update(self, value: float) -> float:
        """
        Update filter with new value
        
        Args:
            value: New value to filter
            
        Returns:
            Filtered (averaged) value
        """
        self.values.append(value)
        
        if len(self.values) == 0:
            return 0.0
        
        return sum(self.values) / len(self.values)
    
    def get_filtered(self) -> float:
        """
        Get current filtered value
        
        Returns:
            Current filtered value
        """
        if len(self.values) == 0:
            return 0.0
        return sum(self.values) / len(self.values)
    
    def reset(self) -> None:
        """Reset filter"""
        self.values.clear()


class FalsePositiveFilter:
    """Filters out false positive gesture detections"""
    
    def __init__(self, min_occurrences: int = 3, window_seconds: float = 1.0):
        """
        Initialize false positive filter
        
        Args:
            min_occurrences: Minimum occurrences to accept gesture
            window_seconds: Time window to check occurrences
        """
        self.min_occurrences = min_occurrences
        self.window_seconds = window_seconds
        self.recent_detections: List[Tuple[str, float]] = []
    
    def update(self, gesture: str, confidence: float) -> Optional[str]:
        """
        Update filter with new detection
        
        Args:
            gesture: Detected gesture
            confidence: Detection confidence
            
        Returns:
            Gesture if accepted, None if filtered out
        """
        current_time = time.time()
        
        # Add current detection
        self.recent_detections.append((gesture, current_time))
        
        # Remove old detections outside window
        self.recent_detections = [
            (g, t) for g, t in self.recent_detections
            if (current_time - t) <= self.window_seconds
        ]
        
        # Count occurrences of current gesture
        count = sum(1 for g, _ in self.recent_detections if g == gesture)
        
        # Accept gesture if minimum occurrences reached
        if count >= self.min_occurrences:
            return gesture
        
        return None
    
    def reset(self) -> None:
        """Reset filter"""
        self.recent_detections.clear()
