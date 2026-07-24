"""
GestureNav AI - Touchless Navigation Brain
Main Streamlit Application
Phase 3: Gesture-Controlled Navigation Map
"""

import streamlit as st
import time
from utils.config import config
from utils.logger import get_logger
from ui.styles import load_custom_css
from ui.dashboard import (
    render_dashboard,
    initialize_system_state,
    get_system_state,
    update_system_state,
    add_system_log
)
from gesture.gesture_controller import GestureController
from map.map_controller import MapController
from map.map_renderer import MapRenderer

# Initialize logger
logger = get_logger(__name__)

# Page configuration
st.set_page_config(
    page_title=config.system.APP_NAME,
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="collapsed"
)


def process_frame():
    """Process a single frame and update state"""
    try:
        # Get or create controller from session state
        if 'gesture_controller' not in st.session_state:
            st.session_state.gesture_controller = GestureController()
            if not st.session_state.gesture_controller.initialize():
                add_system_log("Failed to initialize camera")
                return None
        
        controller = st.session_state.gesture_controller
        
        # Get processed frame
        result = controller.get_processed_frame()
        
        # Update system state
        update_system_state('camera_status', result['camera_status'])
        update_system_state('driver_status', result['driver_status'])
        update_system_state('gesture_status', result['gesture'])
        update_system_state('fps', result['fps'])
        update_system_state('gesture', result['gesture'])
        update_system_state('confidence', int(result['confidence']))
        
        # Get gesture state for safety checks
        gesture_state = controller.gesture_detector.get_current_gesture()
        is_stable = gesture_state.get('is_stable', False)
        gesture_duration = gesture_state.get('duration', 0.0)
        driver_present = result['driver_status'] == 'Detected'
        
        # Process gesture for map control if map controller exists
        if 'map_controller' in st.session_state:
            map_controller = st.session_state.map_controller
            action_executed = map_controller.process_gesture(
                result['gesture'],
                result['confidence'],
                is_stable,
                gesture_duration,
                driver_present
            )
            
            if action_executed:
                add_system_log(f"Map action: {map_controller.get_state().get_current_action()}")
        
        # Update current action based on gesture
        if result['gesture'] != 'Idle' and result['gesture'] != 'Paused':
            update_system_state('current_action', result['gesture'])
        else:
            update_system_state('current_action', '')
        
        return result
        
    except Exception as e:
        logger.error(f"Frame processing error: {str(e)}", exc_info=True)
        add_system_log(f"Processing error: {str(e)}")
        return None


def main():
    """Main application function"""
    try:
        # Load custom CSS
        load_custom_css()
        
        # Initialize system state
        initialize_system_state()
        
        # Add start button for camera
        col1, col2 = st.columns([1, 4])
        with col1:
            start_button = st.button("Start Camera", key="start_camera")
            stop_button = st.button("Stop Camera", key="stop_camera")
        
        # Handle start button
        if start_button:
            if 'gesture_controller' not in st.session_state:
                controller = GestureController()
                if controller.initialize():
                    st.session_state.gesture_controller = controller
                    st.session_state.camera_running = True
                    add_system_log("Camera connected successfully")
                    
                    # Initialize map controller and renderer
                    st.session_state.map_controller = MapController()
                    st.session_state.map_renderer = MapRenderer()
                    add_system_log("Map controller initialized")
                else:
                    add_system_log("Failed to initialize camera")
                    st.error("Failed to initialize camera. Please check your webcam.")
        
        # Handle stop button
        if stop_button:
            if 'gesture_controller' in st.session_state:
                st.session_state.gesture_controller.release()
                del st.session_state.gesture_controller
                st.session_state.camera_running = False
                add_system_log("Camera disconnected")
                
                # Clean up map controller and renderer
                if 'map_controller' in st.session_state:
                    del st.session_state.map_controller
                if 'map_renderer' in st.session_state:
                    del st.session_state.map_renderer
                add_system_log("Map controller cleaned up")
        
        # Render dashboard
        render_dashboard()
        
        # Process and display frame if camera is running
        if st.session_state.get('camera_running', False):
            result = process_frame()
            
            if result and result['frame'] is not None:
                # Get camera placeholder and display frame
                if 'camera_placeholder' in st.session_state:
                    rgb_frame = st.session_state.gesture_controller.camera.bgr_to_rgb(result['frame'])
                    st.session_state.camera_placeholder.image(rgb_frame, channels="RGB", use_container_width=True)
                
                # Auto-refresh for live updates
                time.sleep(0.033)  # ~30 FPS
                st.rerun()
        
    except Exception as e:
        logger.error(f"Application error: {str(e)}", exc_info=True)
        st.error(f"Application Error: {str(e)}")


if __name__ == "__main__":
    main()
