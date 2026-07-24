"""
Map Renderer Module for GestureNav AI
Handles Folium map rendering for Streamlit dashboard
"""

import folium
from streamlit_folium import st_folium
from typing import Optional
from utils.config import config
from utils.logger import get_logger
from map.map_state import MapState

logger = get_logger(__name__)


class MapRenderer:
    """Renders interactive Folium maps for gesture-controlled navigation"""
    
    def __init__(self):
        """Initialize map renderer"""
        self.last_rendered_state = None
        logger.info("Map renderer initialized")
    
    def render_map(self, state: MapState, key: str = "navigation_map") -> Optional[st_folium]:
        """
        Render Folium map based on current state
        
        Args:
            state: Current MapState
            key: Unique key for Streamlit component
            
        Returns:
            Streamlit Folium component or None on error
        """
        try:
            # Check if state has changed (optimization)
            current_state_dict = state.get_state_dict()
            
            if self.last_rendered_state == current_state_dict:
                # State hasn't changed, skip re-render
                return None
            
            # Get map parameters
            center = state.get_center()
            zoom = state.get_zoom()
            
            # Create Folium map
            m = folium.Map(
                location=center,
                zoom_start=zoom,
                tiles="OpenStreetMap",
                control_scale=True,
                zoom_control=True,
                scrollWheelZoom=False,
                dragging=True
            )
            
            # Add center marker
            folium.Marker(
                location=center,
                popup="Current Location",
                icon=folium.Icon(color="blue", icon="info-sign")
            ).add_to(m)
            
            # Add circle around center for visibility
            folium.Circle(
                location=center,
                radius=100,
                color="blue",
                fill=True,
                fill_color="blue",
                fill_opacity=0.1
            ).add_to(m)
            
            # Render with streamlit-folium
            map_component = st_folium(
                m,
                width="100%",
                height=400,
                returned_objects=["last_clicked"],
                key=key
            )
            
            # Update last rendered state
            self.last_rendered_state = current_state_dict
            
            logger.debug(f"Map rendered at ({center[0]:.4f}, {center[1]:.4f}), zoom {zoom}")
            
            return map_component
            
        except Exception as e:
            logger.error(f"Map rendering error: {str(e)}", exc_info=True)
            return None
    
    def render_static_map(self, state: MapState) -> Optional[folium.Map]:
        """
        Render static Folium map (for debugging or export)
        
        Args:
            state: Current MapState
            
        Returns:
            Folium Map object or None on error
        """
        try:
            center = state.get_center()
            zoom = state.get_zoom()
            
            m = folium.Map(
                location=center,
                zoom_start=zoom,
                tiles="OpenStreetMap"
            )
            
            folium.Marker(
                location=center,
                popup="Current Location"
            ).add_to(m)
            
            logger.debug(f"Static map rendered at ({center[0]:.4f}, {center[1]:.4f})")
            
            return m
            
        except Exception as e:
            logger.error(f"Static map rendering error: {str(e)}", exc_info=True)
            return None
    
    def force_rerender(self) -> None:
        """Force map to rerender on next call"""
        self.last_rendered_state = None
        logger.debug("Map rerender forced")
    
    def reset(self) -> None:
        """Reset renderer state"""
        self.last_rendered_state = None
        logger.info("Map renderer reset")
