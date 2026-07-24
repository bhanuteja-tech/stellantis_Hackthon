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
    """Tracks and smooths confidence scores with EMA"""
    
    def __init__(self, window_size: int = 10, alpha: float = 0.3):
        """
        Initialize confidence tracker
        
        Args:
            window_size: Number of samples to average
            alpha: EMA smoothing factor (0-1, lower = smoother)
        """
        self.window_size = window_size
        self.alpha = alpha
        self.confidences: deque = deque(maxlen=window_size)
        self.ema_value = 0.0
        self.ema_initialized = False
    
    def update(self, confidence: float) -> float:
        """
        Update confidence tracker with EMA smoothing
        
        Args:
            confidence: New confidence value (0-100)
            
        Returns:
            Smoothed confidence value (EMA)
        """
        self.confidences.append(confidence)
        
        # Initialize EMA on first value
        if not self.ema_initialized:
            self.ema_value = confidence
            self.ema_initialized = True
        else:
            # Apply EMA formula: EMA = alpha * new + (1 - alpha) * old
            self.ema_value = self.alpha * confidence + (1 - self.alpha) * self.ema_value
        
        return self.ema_value
    
    def get_average(self) -> float:
        """
        Get current average confidence (simple moving average)
        
        Returns:
            Average confidence value
        """
        if len(self.confidences) == 0:
            return 0.0
        return sum(self.confidences) / len(self.confidences)
    
    def get_ema(self) -> float:
        """
        Get current EMA value
        
        Returns:
            EMA smoothed confidence value
        """
        return self.ema_value
    
    def reset(self) -> None:
        """Reset confidence tracker"""
        self.confidences.clear()
        self.ema_value = 0.0
        self.ema_initialized = False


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


class AdaptiveThreshold:
    """Adaptive threshold that adjusts based on recent performance"""
    
    def __init__(self, initial_threshold: float = 60.0, min_threshold: float = 40.0, max_threshold: float = 80.0):
        """
        Initialize adaptive threshold
        
        Args:
            initial_threshold: Starting threshold value
            min_threshold: Minimum allowed threshold
            max_threshold: Maximum allowed threshold
        """
        self.threshold = initial_threshold
        self.min_threshold = min_threshold
        self.max_threshold = max_threshold
        self.recent_confidences: deque = deque(maxlen=20)
        self.adjustment_factor = 0.1
    
    def update(self, confidence: float) -> float:
        """
        Update threshold based on recent confidence
        
        Args:
            confidence: New confidence value
            
        Returns:
            Current threshold value
        """
        self.recent_confidences.append(confidence)
        
        if len(self.recent_confidences) >= 5:
            avg_confidence = sum(self.recent_confidences) / len(self.recent_confidences)
            
            # Adjust threshold based on average confidence
            if avg_confidence > self.threshold + 10:
                # High confidence, increase threshold
                self.threshold = min(self.max_threshold, self.threshold + self.adjustment_factor)
            elif avg_confidence < self.threshold - 10:
                # Low confidence, decrease threshold
                self.threshold = max(self.min_threshold, self.threshold - self.adjustment_factor)
        
        return self.threshold
    
    def check(self, value: float) -> bool:
        """
        Check if value meets current threshold
        
        Args:
            value: Value to check
            
        Returns:
            True if value meets threshold, False otherwise
        """
        return value >= self.threshold
    
    def reset(self) -> None:
        """Reset threshold to initial value"""
        self.threshold = 60.0
        self.recent_confidences.clear()


class GestureHoldDetector:
    """Detects when a gesture is being held steadily"""
    
    def __init__(self, hold_duration: float = 1.0, stability_window: float = 0.5):
        """
        Initialize gesture hold detector
        
        Args:
            hold_duration: Minimum duration to consider gesture held
            stability_window: Time window to check stability
        """
        self.hold_duration = hold_duration
        self.stability_window = stability_window
        self.gesture_start_time = 0.0
        self.current_gesture = None
        self.gesture_changes: List[float] = []
    
    def update(self, gesture: str) -> Tuple[bool, float]:
        """
        Update hold detector with new gesture
        
        Args:
            gesture: Current gesture
            
        Returns:
            Tuple of (is_held, hold_duration)
        """
        current_time = time.time()
        
        # Reset on gesture change
        if gesture != self.current_gesture:
            self.current_gesture = gesture
            self.gesture_start_time = current_time
            self.gesture_changes = [current_time]
            return False, 0.0
        
        # Track gesture changes for stability
        self.gesture_changes.append(current_time)
        
        # Remove old changes outside stability window
        self.gesture_changes = [
            t for t in self.gesture_changes
            if (current_time - t) <= self.stability_window
        ]
        
        # Check if gesture is stable (few changes in window)
        is_stable = len(self.gesture_changes) <= 2
        hold_duration = current_time - self.gesture_start_time
        
        # Gesture is held if stable and duration met
        is_held = is_stable and hold_duration >= self.hold_duration
        
        return is_held, hold_duration
    
    def reset(self) -> None:
        """Reset hold detector"""
        self.current_gesture = None
        self.gesture_start_time = 0.0
        self.gesture_changes.clear()


class MicroMovementFilter:
    """Filters out micro-movements to prevent accidental actions"""
    
    def __init__(self, movement_threshold: float = 0.001, min_movement_duration: float = 0.2):
        """
        Initialize micro-movement filter
        
        Args:
            movement_threshold: Minimum movement to register
            min_movement_duration: Minimum duration to consider intentional
        """
        self.movement_threshold = movement_threshold
        self.min_movement_duration = min_movement_duration
        self.last_position = None
        self.movement_start_time = 0.0
        self.current_movement = 0.0
    
    def update(self, position: float) -> Tuple[bool, float]:
        """
        Update filter with new position
        
        Args:
            position: Current position value
            
        Returns:
            Tuple of (is_intentional, movement_magnitude)
        """
        current_time = time.time()
        
        if self.last_position is None:
            self.last_position = position
            return False, 0.0
        
        # Calculate movement
        movement = abs(position - self.last_position)
        self.current_movement = movement
        self.last_position = position
        
        # Check if movement exceeds threshold
        if movement > self.movement_threshold:
            if self.movement_start_time == 0.0:
                self.movement_start_time = current_time
            
            # Check if movement duration is sufficient
            duration = current_time - self.movement_start_time
            is_intentional = duration >= self.min_movement_duration
            
            return is_intentional, movement
        else:
            # Reset if movement is below threshold
            self.movement_start_time = 0.0
            return False, movement
    
    def reset(self) -> None:
        """Reset filter"""
        self.last_position = None
        self.movement_start_time = 0.0
        self.current_movement = 0.0
