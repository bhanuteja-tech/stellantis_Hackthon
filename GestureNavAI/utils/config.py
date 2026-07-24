"""
Centralized Configuration for GestureNav AI
All application constants and settings are managed from this file
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class CameraConfig:
    """Camera configuration settings"""
    CAMERA_ID: int = 0
    FRAME_WIDTH: int = 1280
    FRAME_HEIGHT: int = 720
    FPS_TARGET: int = 30
    BUFFER_SIZE: int = 1


@dataclass
class GestureConfig:
    """Gesture recognition thresholds and settings"""
    CONFIDENCE_THRESHOLD: float = 0.7
    MIN_DETECTION_CONFIDENCE: float = 0.5
    MIN_TRACKING_CONFIDENCE: float = 0.5
    MAX_HANDS: int = 2
    MODEL_COMPLEXITY: int = 1
    PINCH_THRESHOLD: float = 0.05
    SWIPE_THRESHOLD: float = 0.1
    HOLD_DURATION: float = 1.0


@dataclass
class MapConfig:
    """Map configuration settings"""
    DEFAULT_LOCATION: Tuple[float, float] = (12.9716, 77.5946)  # Bangalore
    DEFAULT_ZOOM: int = 13
    MIN_ZOOM: int = 3
    MAX_ZOOM: int = 18
    TILE_LAYER: str = "OpenStreetMap"
    MAP_WIDTH: int = 700
    MAP_HEIGHT: int = 500


@dataclass
class VoiceConfig:
    """Voice recognition configuration placeholders"""
    LANGUAGE: str = "en-US"
    ENERGY_THRESHOLD: int = 4000
    DYNAMIC_ENERGY_THRESHOLD: bool = True
    PAUSE_THRESHOLD: float = 0.8
    PHRASE_THRESHOLD: float = 0.3
    NON_SPEAKING_DURATION: float = 0.5
    TIMEOUT: float = 5.0
    TTS_RATE: int = 150
    TTS_VOLUME: float = 0.9


@dataclass
class ThemeConfig:
    """UI theme colors and styling"""
    PRIMARY_COLOR: str = "#00D4FF"
    SECONDARY_COLOR: str = "#7B2CBF"
    ACCENT_COLOR: str = "#FF6B6B"
    SUCCESS_COLOR: str = "#00FF88"
    WARNING_COLOR: str = "#FFB800"
    ERROR_COLOR: str = "#FF4444"
    BACKGROUND_COLOR: str = "#0A0E27"
    CARD_BACKGROUND: str = "rgba(20, 30, 60, 0.7)"
    TEXT_COLOR: str = "#FFFFFF"
    GRADIENT_START: str = "#667eea"
    GRADIENT_END: str = "#764ba2"
    BORDER_RADIUS: int = 15
    GLASS_BLUR: int = 10


@dataclass
class LoggingConfig:
    """Logging configuration"""
    LOG_DIR: str = "logs"
    LOG_FILE: str = "gesturenav.log"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"
    MAX_BYTES: int = 10485760  # 10MB
    BACKUP_COUNT: int = 5


@dataclass
class SystemConfig:
    """System-wide constants"""
    APP_NAME: str = "GestureNav AI"
    APP_TAGLINE: str = "Touchless Navigation Brain"
    VERSION: str = "1.0.0"
    AUTHOR: str = "Stellantis Hackathon Team"
    REFRESH_INTERVAL: int = 50  # milliseconds
    STATUS_UPDATE_INTERVAL: int = 1000  # milliseconds
    MAX_LOG_DISPLAY: int = 100


class Config:
    """Main configuration class"""
    
    def __init__(self):
        self.camera = CameraConfig()
        self.gesture = GestureConfig()
        self.map = MapConfig()
        self.voice = VoiceConfig()
        self.theme = ThemeConfig()
        self.logging = LoggingConfig()
        self.system = SystemConfig()
    
    def get_dashboard_title(self) -> str:
        """Get formatted dashboard title"""
        return f"{self.system.APP_NAME} - {self.system.APP_TAGLINE}"
    
    def get_theme_colors(self) -> dict:
        """Get all theme colors as dictionary"""
        return {
            "primary": self.theme.PRIMARY_COLOR,
            "secondary": self.theme.SECONDARY_COLOR,
            "accent": self.theme.ACCENT_COLOR,
            "success": self.theme.SUCCESS_COLOR,
            "warning": self.theme.WARNING_COLOR,
            "error": self.theme.ERROR_COLOR,
            "background": self.theme.BACKGROUND_COLOR,
            "card_bg": self.theme.CARD_BACKGROUND,
            "text": self.theme.TEXT_COLOR,
            "gradient_start": self.theme.GRADIENT_START,
            "gradient_end": self.theme.GRADIENT_END
        }


# Global configuration instance
config = Config()
