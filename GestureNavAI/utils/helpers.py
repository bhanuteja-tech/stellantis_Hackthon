"""
Reusable Helper Functions for GestureNav AI
Provides utility functions for calculations, transformations, and common operations
"""

import time
import math
from typing import Tuple, Optional, Any
from functools import wraps

import numpy as np


class FPSCounter:
    """FPS calculation helper class"""
    
    def __init__(self):
        self._start_time = time.time()
        self._frame_count = 0
        self._fps = 0.0
        self._last_update = time.time()
    
    def update(self) -> float:
        """
        Update FPS counter and return current FPS
        
        Returns:
            Current FPS value
        """
        self._frame_count += 1
        current_time = time.time()
        
        # Update FPS every second
        if current_time - self._last_update >= 1.0:
            self._fps = self._frame_count / (current_time - self._last_update)
            self._frame_count = 0
            self._last_update = current_time
        
        return self._fps
    
    def reset(self) -> None:
        """Reset FPS counter"""
        self._start_time = time.time()
        self._frame_count = 0
        self._fps = 0.0
        self._last_update = time.time()
    
    def get_fps(self) -> float:
        """Get current FPS value"""
        return self._fps


def calculate_distance(point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean distance between two points
    
    Args:
        point1: First point (x, y)
        point2: Second point (x, y)
        
    Returns:
        Euclidean distance between points
    """
    x1, y1 = point1
    x2, y2 = point2
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def calculate_midpoint(point1: Tuple[float, float], point2: Tuple[float, float]) -> Tuple[float, float]:
    """
    Calculate midpoint between two points
    
    Args:
        point1: First point (x, y)
        point2: Second point (x, y)
        
    Returns:
        Midpoint coordinates (x, y)
    """
    x1, y1 = point1
    x2, y2 = point2
    return ((x1 + x2) / 2, (y1 + y2) / 2)


def normalize_coordinates(
    x: float, 
    y: float, 
    width: int, 
    height: int
) -> Tuple[float, float]:
    """
    Normalize coordinates to range [0, 1]
    
    Args:
        x: X coordinate
        y: Y coordinate
        width: Image width
        height: Image height
        
    Returns:
        Normalized coordinates (norm_x, norm_y)
    """
    norm_x = x / width if width > 0 else 0.0
    norm_y = y / height if height > 0 else 0.0
    return (norm_x, norm_y)


def denormalize_coordinates(
    norm_x: float, 
    norm_y: float, 
    width: int, 
    height: int
) -> Tuple[float, float]:
    """
    Denormalize coordinates from [0, 1] to pixel values
    
    Args:
        norm_x: Normalized X coordinate
        norm_y: Normalized Y coordinate
        width: Image width
        height: Image height
        
    Returns:
        Pixel coordinates (x, y)
    """
    x = norm_x * width
    y = norm_y * height
    return (x, y)


def get_timestamp() -> str:
    """
    Get current timestamp as formatted string
    
    Returns:
        Timestamp string in format YYYY-MM-DD HH:MM:SS
    """
    return time.strftime("%Y-%m-%d %H:%M:%S")


def get_timestamp_ms() -> str:
    """
    Get current timestamp with milliseconds
    
    Returns:
        Timestamp string with milliseconds
    """
    return time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def safe_execute(func: Any) -> Any:
    """
    Decorator for safe exception handling
    
    Args:
        func: Function to wrap
        
    Returns:
        Wrapped function with exception handling
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            from utils.logger import log_error
            log_error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
            return None
    return wrapper


def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp a value between min and max
    
    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value
        
    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))


def lerp(start: float, end: float, t: float) -> float:
    """
    Linear interpolation between two values
    
    Args:
        start: Start value
        end: End value
        t: Interpolation factor (0.0 to 1.0)
        
    Returns:
        Interpolated value
    """
    t = clamp(t, 0.0, 1.0)
    return start + (end - start) * t


def angle_between_points(
    point1: Tuple[float, float],
    point2: Tuple[float, float],
    point3: Tuple[float, float]
) -> float:
    """
    Calculate angle between three points (point1 -> point2 -> point3)
    
    Args:
        point1: First point
        point2: Vertex point
        point3: Third point
        
    Returns:
        Angle in degrees
    """
    x1, y1 = point1
    x2, y2 = point2
    x3, y3 = point3
    
    # Vectors from point2
    v1 = (x1 - x2, y1 - y2)
    v2 = (x3 - x2, y3 - y2)
    
    # Calculate angle using dot product
    dot_product = v1[0] * v2[0] + v1[1] * v2[1]
    magnitude1 = math.sqrt(v1[0]**2 + v1[1]**2)
    magnitude2 = math.sqrt(v2[0]**2 + v2[1]**2)
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    cos_angle = dot_product / (magnitude1 * magnitude2)
    cos_angle = clamp(cos_angle, -1.0, 1.0)
    
    return math.degrees(math.acos(cos_angle))


def smooth_value(current: float, target: float, smoothing: float) -> float:
    """
    Smooth a value towards target using exponential smoothing
    
    Args:
        current: Current value
        target: Target value
        smoothing: Smoothing factor (0.0 to 1.0)
        
    Returns:
        Smoothed value
    """
    smoothing = clamp(smoothing, 0.0, 1.0)
    return current + (target - current) * smoothing


class DrawingHelper:
    """Placeholder for drawing helper functions"""
    
    @staticmethod
    def draw_circle_placeholder(image: np.ndarray, center: Tuple[int, int], radius: int, color: Tuple[int, int, int]) -> np.ndarray:
        """
        Placeholder for drawing circle on image
        Will be implemented in later phases
        """
        return image
    
    @staticmethod
    def draw_line_placeholder(image: np.ndarray, start: Tuple[int, int], end: Tuple[int, int], color: Tuple[int, int, int]) -> np.ndarray:
        """
        Placeholder for drawing line on image
        Will be implemented in later phases
        """
        return image
    
    @staticmethod
    def draw_text_placeholder(image: np.ndarray, text: str, position: Tuple[int, int], color: Tuple[int, int, int]) -> np.ndarray:
        """
        Placeholder for drawing text on image
        Will be implemented in later phases
        """
        return image


class MovingAverage:
    """Moving average calculator for smoothing data"""
    
    def __init__(self, window_size: int = 5):
        """
        Initialize moving average calculator
        
        Args:
            window_size: Number of samples to average
        """
        self.window_size = window_size
        self.values = []
    
    def update(self, value: float) -> float:
        """
        Update with new value and return moving average
        
        Args:
            value: New value to add
            
        Returns:
            Moving average
        """
        self.values.append(value)
        if len(self.values) > self.window_size:
            self.values.pop(0)
        return sum(self.values) / len(self.values)
    
    def reset(self) -> None:
        """Reset moving average"""
        self.values.clear()
