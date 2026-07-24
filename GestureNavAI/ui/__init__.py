"""
UI package for GestureNav AI
"""

from ui.styles import load_custom_css
from ui.components import (
    render_header,
    render_status_indicator,
    render_camera_placeholder,
    render_map_placeholder,
    render_value_card,
    render_glass_card
)
from ui.dashboard import (
    initialize_system_state,
    get_system_state,
    update_system_state,
    add_system_log,
    render_dashboard
)

__all__ = [
    'load_custom_css',
    'render_header',
    'render_status_indicator',
    'render_camera_placeholder',
    'render_map_placeholder',
    'render_value_card',
    'render_glass_card',
    'initialize_system_state',
    'get_system_state',
    'update_system_state',
    'add_system_log',
    'render_dashboard'
]
