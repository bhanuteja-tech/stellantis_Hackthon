"""
Dashboard Rendering Module for GestureNav AI
Contains main dashboard layout and rendering functions
"""

import streamlit as st
from utils.config import config
from utils.logger import get_logger
from utils.helpers import get_timestamp
from ui.components import (
    render_header,
    render_status_indicator,
    render_camera_placeholder,
    render_map_placeholder,
    render_value_card,
    render_glass_card
)

logger = get_logger(__name__)


def initialize_system_state():
    """Initialize system state dictionary in session state"""
    if 'system_state' not in st.session_state:
        st.session_state.system_state = {
            'camera_status': 'Disconnected',
            'driver_status': 'Unknown',
            'gesture_status': 'Waiting',
            'voice_status': 'Idle',
            'map_status': 'Ready',
            'fps': 0,
            'gesture': '',
            'confidence': 0,
            'zoom_level': config.map.DEFAULT_ZOOM,
            'coordinates': config.map.DEFAULT_LOCATION,
            'current_action': '',
            'current_mode': 'Navigation',
            'gesture_history': [],
            'voice_history': [],
            'system_logs': [
                f"[{get_timestamp()}] System initialized",
                f"[{get_timestamp()}] Configuration loaded",
                f"[{get_timestamp()}] Logger started",
                f"[{get_timestamp()}] UI components ready",
                f"[{get_timestamp()}] Waiting for camera connection...",
            ]
        }


def get_system_state():
    """Get system state from session state"""
    return st.session_state.system_state


def update_system_state(key: str, value):
    """
    Update a system state value
    
    Args:
        key: State key to update
        value: New value
    """
    st.session_state.system_state[key] = value


def add_system_log(message: str):
    """
    Add a log message to system logs
    
    Args:
        message: Log message
    """
    timestamp = get_timestamp()
    st.session_state.system_state['system_logs'].append(f"[{timestamp}] {message}")
    
    # Keep only last N logs
    if len(st.session_state.system_state['system_logs']) > config.system.MAX_LOG_DISPLAY * 2:
        st.session_state.system_state['system_logs'] = st.session_state.system_state['system_logs'][-config.system.MAX_LOG_DISPLAY * 2:]


def render_camera_panel():
    """Render the camera panel with placeholder for live feed"""
    state = get_system_state()
    
    def content():
        camera_placeholder = st.empty()
        camera_placeholder.markdown("""
        <div class="camera-placeholder">
            <div>🎥 Camera Feed</div>
            <div style="font-size: 0.9rem; margin-top: 1rem;">Initializing in Phase 2...</div>
        </div>
        """, unsafe_allow_html=True)
        st.session_state.camera_placeholder = camera_placeholder
    
    render_glass_card("📷 Camera Feed", content)


def render_status_card():
    """Render the status card with system indicators"""
    state = get_system_state()
    
    def content():
        # Map status to CSS class
        status_map = {
            'Connected': 'connected',
            'Disconnected': 'disconnected',
            'Waiting': 'waiting',
            'Unknown': 'idle',
            'Idle': 'idle',
            'Ready': 'ready',
            'Detected': 'connected',
            'Lost': 'disconnected'
        }
        
        render_status_indicator("Camera", state['camera_status'], status_map.get(state['camera_status'], 'idle'))
        render_status_indicator("Gesture", state['gesture_status'], status_map.get(state['gesture_status'], 'waiting'))
        render_status_indicator("Driver", state['driver_status'], status_map.get(state['driver_status'], 'idle'))
        render_status_indicator("Voice", state['voice_status'], status_map.get(state['voice_status'], 'idle'))
        render_status_indicator("Map", state['map_status'], status_map.get(state['map_status'], 'ready'))
    
    render_glass_card("📊 System Status", content)


def render_gesture_info_card():
    """Render gesture information card with mode, action, and confidence"""
    state = get_system_state()
    colors = config.get_theme_colors()
    
    def content():
        render_value_card("Current Mode", state['current_mode'], colors['secondary'])
        render_value_card("Current Action", state['current_action'] if state['current_action'] else 'None', colors['accent'])
        
        confidence_color = colors['success'] if state['confidence'] > 70 else colors['warning'] if state['confidence'] > 40 else colors['error']
        render_value_card("Gesture Confidence", f"{state['confidence']}%", confidence_color)
    
    render_glass_card("🤚 Gesture Info", content)


def render_map_panel():
    """Render the map panel placeholder"""
    def content():
        render_map_placeholder()
    
    render_glass_card("🗺️ Navigation Map", content)


def render_map_controls():
    """Render map control cards"""
    state = get_system_state()
    
    def content():
        lat, lon = state['coordinates']
        render_value_card("Current Zoom", str(state['zoom_level']))
        render_value_card("Latitude", f"{lat:.4f}")
        render_value_card("Longitude", f"{lon:.4f}")
    
    render_glass_card("🔍 Zoom Level", content)
    
    def content2():
        lat, lon = state['coordinates']
        render_value_card("Latitude", f"{lat:.4f}")
        render_value_card("Longitude", f"{lon:.4f}")
    
    render_glass_card("📍 Coordinates", content2)


def render_voice_status():
    """Render voice status panel"""
    state = get_system_state()
    
    def content():
        status_map = {
            'Idle': 'idle',
            'Listening': 'connected',
            'Processing': 'waiting',
            'Speaking': 'connected'
        }
        render_status_indicator("Status", state['voice_status'], status_map.get(state['voice_status'], 'idle'))
        render_value_card("Language", config.voice.LANGUAGE)
    
    render_glass_card("🎤 Voice Control", content)


def render_system_health():
    """Render system health panel"""
    colors = config.get_theme_colors()
    
    def content():
        render_value_card("Application", config.system.APP_NAME)
        render_value_card("Version", config.system.VERSION)
        render_value_card("Status", "Operational", colors['success'])
    
    render_glass_card("💻 System Health", content)


def render_logs_panel():
    """Render logs panel"""
    state = get_system_state()
    colors = config.get_theme_colors()
    
    def content():
        log_html = '<div class="log-panel">'
        for log in state['system_logs'][-config.system.MAX_LOG_DISPLAY:]:
            log_class = "log-info"
            if "WARNING" in log:
                log_class = "log-warning"
            elif "ERROR" in log:
                log_class = "log-error"
            log_html += f'<div class="log-entry {log_class}">{log}</div>'
        log_html += '</div>'
        st.markdown(log_html, unsafe_allow_html=True)
    
    render_glass_card("📋 System Logs", content)


def render_fps_card():
    """Render FPS display card"""
    state = get_system_state()
    
    def content():
        st.markdown(f"""
        <div class="fps-display">{state['fps']} FPS</div>
        """, unsafe_allow_html=True)
    
    render_glass_card("⚡ Performance", content)


def render_dashboard():
    """Render the complete dashboard layout"""
    try:
        # Initialize system state
        initialize_system_state()
        
        # Render header
        render_header()
        
        # Create main layout with columns
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # Left column: Camera and Status
            render_camera_panel()
            render_status_card()
            render_gesture_info_card()
        
        with col2:
            # Right column: Map and Controls
            render_map_panel()
            render_map_controls()
        
        # Bottom section
        col3, col4, col5, col6 = st.columns([1, 1, 2, 1])
        
        with col3:
            render_voice_status()
        
        with col4:
            render_system_health()
        
        with col5:
            render_logs_panel()
        
        with col6:
            render_fps_card()
        
        logger.info("Dashboard rendered successfully")
        
    except Exception as e:
        logger.error(f"Dashboard rendering error: {str(e)}", exc_info=True)
        st.error(f"Dashboard Error: {str(e)}")
