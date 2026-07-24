"""
UI Components Module for GestureNav AI
Contains reusable UI component rendering functions
"""

import streamlit as st
from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


def render_header():
    """Render the application header"""
    st.markdown("""
    <div class="header-container">
        <h1 class="header-title">GestureNav AI</h1>
        <p class="header-subtitle">Touchless Navigation Brain</p>
    </div>
    """, unsafe_allow_html=True)


def render_status_indicator(label: str, value: str, status: str) -> None:
    """
    Render a status indicator with animated dot
    
    Args:
        label: Status label
        value: Status value
        status: Status type (connected, disconnected, waiting, idle, ready)
    """
    st.markdown(f"""
    <div class="status-indicator">
        <div class="status-dot {status}"></div>
        <span class="status-label">{label}</span>
        <span class="status-value">{value}</span>
    </div>
    """, unsafe_allow_html=True)


def render_camera_placeholder():
    """Render the camera placeholder"""
    st.markdown("""
    <div class="camera-placeholder">
        <div>🎥 Camera Feed</div>
        <div style="font-size: 0.9rem; margin-top: 1rem;">Initializing in Phase 2...</div>
    </div>
    """, unsafe_allow_html=True)


def render_map_placeholder():
    """Render the map panel placeholder"""
    st.markdown("""
    <div class="map-placeholder">
        <div style="font-size: 3rem; margin-bottom: 1rem;">🌍</div>
        <div>Interactive Map</div>
        <div style="font-size: 0.9rem; margin-top: 1rem;">Loading in Phase 2...</div>
    </div>
    """, unsafe_allow_html=True)


def render_value_card(label: str, value: str, color: str = None) -> None:
    """
    Render a value card with label and value
    
    Args:
        label: Card label
        value: Card value
        color: Optional custom color for border
    """
    colors = config.get_theme_colors()
    border_color = color if color else colors['primary']
    
    st.markdown(f"""
    <div class="value-card" style="border-left-color: {border_color};">
        <div class="value-label">{label}</div>
        <div class="value-text">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def render_glass_card(title: str, content_func) -> None:
    """
    Render a glass card with title and content
    
    Args:
        title: Card title
        content_func: Function to render card content
    """
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="card-title">{title}</div>', unsafe_allow_html=True)
    content_func()
    st.markdown('</div>', unsafe_allow_html=True)
