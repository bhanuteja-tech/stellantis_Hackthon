"""
Map Controller Module for GestureNav AI
Handles all map business logic and gesture-to-map action translation
"""

from typing import Optional, Tuple
from collections import deque
import time
from utils.config import config
from utils.logger import get_logger
from map.map_state import MapState

logger = get_logger(__name__)


class MapController:
    """Controls map operations based on gestures"""
    
    def __init__(self):
        """Initialize map controller with state"""
        self.state = MapState()
        self.state.set_ready(True)
        
        # Smooth movement parameters
        self.zoom_increment = 1  # Small incremental zoom change
        self.pan_step = 0.002  # Degrees per pan step
        self.pan_dead_zone = 0.0005  # Dead zone for accidental movement
        self.movement_threshold = 0.001  # Minimum movement to register
        
        # Velocity-based panning
        self.velocity_history = deque(maxlen=5)
        self.current_velocity = 0.0
        self.max_velocity = 0.01  # Maximum velocity cap
        self.velocity_smoothing = 0.3  # Velocity smoothing factor
        
        # Direction smoothing
        self.direction_history = deque(maxlen=3)
        self.current_direction = None
        
        # Gesture safety thresholds
        self.min_confidence_threshold = 60.0  # Minimum confidence for actions
        self.min_stable_duration = 0.5  # Minimum stable gesture duration
        
        # Cooldown tracking
        self.last_action_time = 0.0
        self.action_cooldown = 0.3  # Seconds between actions
        
        # Safety status tracking
        self.safety_status = "Ready"
        self.last_safety_update = 0.0
        
        logger.info("Map controller initialized")
    
    def process_gesture(
        self,
        gesture: str,
        confidence: float,
        is_stable: bool,
        gesture_duration: float,
        driver_present: bool
    ) -> bool:
        """
        Process gesture and execute corresponding map action
        
        Args:
            gesture: Detected gesture name
            confidence: Gesture confidence (0-100)
            is_stable: Whether gesture is stable
            gesture_duration: How long gesture has been held
            driver_present: Whether driver face is detected
            
        Returns:
            True if action was executed, False otherwise
        """
        # Gesture safety checks
        if not self._is_gesture_safe(
            gesture, confidence, is_stable, gesture_duration, driver_present
        ):
            return False
        
        # Execute corresponding action
        action_executed = False
        
        if gesture == "Pinch":
            action_executed = self.zoom_in()
        elif gesture == "Pinch Release":
            action_executed = self.zoom_out()
        elif gesture == "Open Palm":
            action_executed = self.enable_pan_mode()
        elif gesture == "Move Left":
            action_executed = self.pan_left()
        elif gesture == "Move Right":
            action_executed = self.pan_right()
        elif gesture == "Move Up":
            action_executed = self.pan_up()
        elif gesture == "Move Down":
            action_executed = self.pan_down()
        
        # Update state
        if action_executed:
            self.state.set_last_gesture(gesture)
            self.last_action_time = gesture_duration
        
        return action_executed
    
    def _is_gesture_safe(
        self,
        gesture: str,
        confidence: float,
        is_stable: bool,
        gesture_duration: float,
        driver_present: bool
    ) -> bool:
        """
        Check if gesture meets all safety requirements and update safety status
        
        Args:
            gesture: Detected gesture name
            confidence: Gesture confidence (0-100)
            is_stable: Whether gesture is stable
            gesture_duration: How long gesture has been held
            driver_present: Whether driver face is detected
            
        Returns:
            True if gesture is safe to execute, False otherwise
        """
        current_time = time.time()
        
        # Driver must be present
        if not driver_present:
            self.safety_status = "Driver Not Visible"
            self.last_safety_update = current_time
            logger.debug("Gesture ignored: driver not present")
            return False
        
        # Confidence must be above threshold
        if confidence < self.min_confidence_threshold:
            self.safety_status = "Low Confidence"
            self.last_safety_update = current_time
            logger.debug(f"Gesture ignored: confidence {confidence:.1f} below threshold")
            return False
        
        # Gesture must be stable
        if not is_stable:
            self.safety_status = "Waiting For Stable Gesture"
            self.last_safety_update = current_time
            logger.debug("Gesture ignored: gesture not stable")
            return False
        
        # Gesture must have minimum duration
        if gesture_duration < self.min_stable_duration:
            self.safety_status = "Gesture Locked"
            self.last_safety_update = current_time
            logger.debug(f"Gesture ignored: duration {gesture_duration:.2f}s below threshold")
            return False
        
        # Cooldown must have elapsed
        if current_time - self.last_action_time < self.action_cooldown:
            self.safety_status = "Cooldown Active"
            self.last_safety_update = current_time
            logger.debug("Gesture ignored: cooldown not elapsed")
            return False
        
        # All checks passed
        self.safety_status = "Gesture Accepted"
        self.last_safety_update = current_time
        return True
    
    def get_safety_status(self) -> str:
        """
        Get current safety status message
        
        Returns:
            Current safety status string
        """
        # Reset to Ready if status is stale (> 2 seconds)
        if time.time() - self.last_safety_update > 2.0:
            self.safety_status = "Ready"
        
        return self.safety_status
    
    def zoom_in(self) -> bool:
        """
        Zoom map in by one increment
        
        Returns:
            True if zoom changed, False otherwise
        """
        try:
            current_zoom = self.state.get_zoom()
            new_zoom = current_zoom + self.zoom_increment
            
            if new_zoom <= self.state.max_zoom:
                self.state.set_zoom(new_zoom)
                self.state.set_current_action("Zoom In")
                logger.info(f"Zoomed in to level {new_zoom}")
                return True
            else:
                logger.debug("Already at maximum zoom level")
                return False
        except Exception as e:
            logger.error(f"Zoom in error: {str(e)}", exc_info=True)
            return False
    
    def zoom_out(self) -> bool:
        """
        Zoom map out by one increment
        
        Returns:
            True if zoom changed, False otherwise
        """
        try:
            current_zoom = self.state.get_zoom()
            new_zoom = current_zoom - self.zoom_increment
            
            if new_zoom >= self.state.min_zoom:
                self.state.set_zoom(new_zoom)
                self.state.set_current_action("Zoom Out")
                logger.info(f"Zoomed out to level {new_zoom}")
                return True
            else:
                logger.debug("Already at minimum zoom level")
                return False
        except Exception as e:
            logger.error(f"Zoom out error: {str(e)}", exc_info=True)
            return False
    
    def _calculate_smoothed_pan(self, direction: str) -> float:
        """
        Calculate smoothed pan distance using velocity-based interpolation
        
        Args:
            direction: Pan direction (left, right, up, down)
            
        Returns:
            Smoothed pan distance
        """
        # Update direction history
        self.direction_history.append(direction)
        
        # Calculate velocity based on recent direction consistency
        if len(self.direction_history) >= 2:
            consistency = sum(1 for d in self.direction_history if d == direction) / len(self.direction_history)
            
            # Higher consistency = higher velocity
            target_velocity = self.pan_step * (0.5 + consistency)
        else:
            target_velocity = self.pan_step
        
        # Smooth velocity
        self.velocity_history.append(target_velocity)
        if len(self.velocity_history) > 0:
            self.current_velocity = (
                self.velocity_smoothing * target_velocity + 
                (1 - self.velocity_smoothing) * self.current_velocity
            )
        else:
            self.current_velocity = target_velocity
        
        # Cap velocity
        self.current_velocity = min(self.current_velocity, self.max_velocity)
        
        return self.current_velocity
    
    def pan_left(self) -> bool:
        """
        Pan map left with velocity-based smooth movement
        
        Returns:
            True if pan executed, False otherwise
        """
        try:
            lat, lon = self.state.get_center()
            pan_distance = self._calculate_smoothed_pan("left")
            new_lon = lon - pan_distance
            
            # Apply dead zone check
            if abs(new_lon - lon) < self.pan_dead_zone:
                return False
            
            self.state.set_center(lat, new_lon)
            self.state.set_current_action("Pan Left")
            logger.info(f"Panned left to ({lat:.4f}, {new_lon:.4f})")
            return True
        except Exception as e:
            logger.error(f"Pan left error: {str(e)}", exc_info=True)
            return False
    
    def pan_right(self) -> bool:
        """
        Pan map right with velocity-based smooth movement
        
        Returns:
            True if pan executed, False otherwise
        """
        try:
            lat, lon = self.state.get_center()
            pan_distance = self._calculate_smoothed_pan("right")
            new_lon = lon + pan_distance
            
            # Apply dead zone check
            if abs(new_lon - lon) < self.pan_dead_zone:
                return False
            
            self.state.set_center(lat, new_lon)
            self.state.set_current_action("Pan Right")
            logger.info(f"Panned right to ({lat:.4f}, {new_lon:.4f})")
            return True
        except Exception as e:
            logger.error(f"Pan right error: {str(e)}", exc_info=True)
            return False
    
    def pan_up(self) -> bool:
        """
        Pan map up with velocity-based smooth movement
        
        Returns:
            True if pan executed, False otherwise
        """
        try:
            lat, lon = self.state.get_center()
            pan_distance = self._calculate_smoothed_pan("up")
            new_lat = lat + pan_distance
            
            # Apply dead zone check
            if abs(new_lat - lat) < self.pan_dead_zone:
                return False
            
            self.state.set_center(new_lat, lon)
            self.state.set_current_action("Pan Up")
            logger.info(f"Panned up to ({new_lat:.4f}, {lon:.4f})")
            return True
        except Exception as e:
            logger.error(f"Pan up error: {str(e)}", exc_info=True)
            return False
    
    def pan_down(self) -> bool:
        """
        Pan map down with velocity-based smooth movement
        
        Returns:
            True if pan executed, False otherwise
        """
        try:
            lat, lon = self.state.get_center()
            pan_distance = self._calculate_smoothed_pan("down")
            new_lat = lat - pan_distance
            
            # Apply dead zone check
            if abs(new_lat - lat) < self.pan_dead_zone:
                return False
            
            self.state.set_center(new_lat, lon)
            self.state.set_current_action("Pan Down")
            logger.info(f"Panned down to ({new_lat:.4f}, {lon:.4f})")
            return True
        except Exception as e:
            logger.error(f"Pan down error: {str(e)}", exc_info=True)
            return False
    
    def enable_pan_mode(self) -> bool:
        """
        Enable pan mode for navigation
        
        Returns:
            True if mode enabled, False otherwise
        """
        try:
            self.state.set_current_mode("Pan")
            self.state.set_current_action("Enable Pan Mode")
            logger.info("Pan mode enabled")
            return True
        except Exception as e:
            logger.error(f"Enable pan mode error: {str(e)}", exc_info=True)
            return False
    
    def reset_map(self) -> bool:
        """
        Reset map to default position and zoom
        
        Returns:
            True if reset successful, False otherwise
        """
        try:
            self.state.reset_to_defaults()
            self.state.set_current_action("Reset Map")
            logger.info("Map reset to defaults")
            return True
        except Exception as e:
            logger.error(f"Reset map error: {str(e)}", exc_info=True)
            return False
    
    def get_state(self) -> MapState:
        """
        Get current map state
        
        Returns:
            Current MapState object
        """
        return self.state
    
    def has_changed(self, previous_state: dict) -> bool:
        """
        Check if map state has changed since previous state
        
        Args:
            previous_state: Previous state dictionary
            
        Returns:
            True if state changed, False otherwise
        """
        current_state = self.state.get_state_dict()
        
        return (
            current_state['center_latitude'] != previous_state.get('center_latitude') or
            current_state['center_longitude'] != previous_state.get('center_longitude') or
            current_state['zoom_level'] != previous_state.get('zoom_level')
        )
