"""
Utils package for GestureNav AI
"""

from utils.config import config
from utils.logger import get_logger, log_info, log_warning, log_error, log_debug
from utils.helpers import (
    FPSCounter,
    calculate_distance,
    calculate_midpoint,
    normalize_coordinates,
    denormalize_coordinates,
    get_timestamp,
    get_timestamp_ms,
    safe_execute,
    clamp,
    lerp,
    angle_between_points,
    smooth_value,
    DrawingHelper,
    MovingAverage
)

__all__ = [
    'config',
    'get_logger',
    'log_info',
    'log_warning',
    'log_error',
    'log_debug',
    'FPSCounter',
    'calculate_distance',
    'calculate_midpoint',
    'normalize_coordinates',
    'denormalize_coordinates',
    'get_timestamp',
    'get_timestamp_ms',
    'safe_execute',
    'clamp',
    'lerp',
    'angle_between_points',
    'smooth_value',
    'DrawingHelper',
    'MovingAverage'
]
