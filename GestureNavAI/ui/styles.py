"""
UI Styles Module for GestureNav AI
Contains all CSS styling for the premium automotive dashboard
"""

import streamlit as st
from utils.config import config


def load_custom_css():
    """Load custom CSS for premium UI styling"""
    colors = config.get_theme_colors()
    
    st.markdown(f"""
    <style>
        /* Global Styles */
        .stApp {{
            background-color: {colors['background']};
        }}
        
        /* Hide Streamlit default elements */
        .stDeployButton {{
            display: none;
        }}
        
        #MainMenu {{
            visibility: hidden;
        }}
        
        footer {{
            visibility: hidden;
        }}
        
        /* Custom Font */
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;500;600;700&display=swap');
        
        body {{
            font-family: 'Rajdhani', sans-serif;
            color: {colors['text']};
        }}
        
        /* Header Styles */
        .header-container {{
            background: linear-gradient(135deg, {colors['gradient_start']}, {colors['gradient_end']});
            padding: 2rem;
            border-radius: {config.theme.BORDER_RADIUS}px;
            margin-bottom: 2rem;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .header-title {{
            font-family: 'Orbitron', sans-serif;
            font-size: 3rem;
            font-weight: 900;
            color: white;
            text-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
            margin: 0;
            letter-spacing: 2px;
        }}
        
        .header-subtitle {{
            font-family: 'Rajdhani', sans-serif;
            font-size: 1.5rem;
            color: rgba(255, 255, 255, 0.9);
            margin-top: 0.5rem;
            font-weight: 300;
            letter-spacing: 4px;
        }}
        
        /* Card Styles - Glassmorphism */
        .glass-card {{
            background: {colors['card_bg']};
            backdrop-filter: blur({config.theme.GLASS_BLUR}px);
            -webkit-backdrop-filter: blur({config.theme.GLASS_BLUR}px);
            border-radius: {config.theme.BORDER_RADIUS}px;
            padding: 1.5rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            margin-bottom: 1rem;
        }}
        
        .card-title {{
            font-family: 'Orbitron', sans-serif;
            font-size: 1.2rem;
            font-weight: 700;
            color: {colors['primary']};
            margin-bottom: 1rem;
            text-transform: uppercase;
            letter-spacing: 2px;
            border-bottom: 2px solid {colors['primary']};
            padding-bottom: 0.5rem;
        }}
        
        /* Status Indicator Styles */
        .status-indicator {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.75rem;
            border-radius: 8px;
            margin: 0.5rem 0;
            background: rgba(0, 0, 0, 0.3);
        }}
        
        .status-dot {{
            width: 12px;
            height: 12px;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }}
        
        .status-dot.connected {{
            background-color: {colors['success']};
            box-shadow: 0 0 10px {colors['success']};
        }}
        
        .status-dot.disconnected {{
            background-color: {colors['error']};
            box-shadow: 0 0 10px {colors['error']};
        }}
        
        .status-dot.waiting {{
            background-color: {colors['warning']};
            box-shadow: 0 0 10px {colors['warning']};
        }}
        
        .status-dot.idle {{
            background-color: {colors['secondary']};
            box-shadow: 0 0 10px {colors['secondary']};
        }}
        
        .status-dot.ready {{
            background-color: {colors['primary']};
            box-shadow: 0 0 10px {colors['primary']};
        }}
        
        @keyframes pulse {{
            0%, 100% {{
                opacity: 1;
                transform: scale(1);
            }}
            50% {{
                opacity: 0.7;
                transform: scale(1.1);
            }}
        }}
        
        .status-label {{
            font-weight: 600;
            color: rgba(255, 255, 255, 0.8);
            min-width: 80px;
        }}
        
        .status-value {{
            font-weight: 700;
            color: white;
            flex-grow: 1;
        }}
        
        /* Camera Placeholder */
        .camera-placeholder {{
            background: linear-gradient(135deg, rgba(0, 0, 0, 0.5), rgba(20, 30, 60, 0.5));
            border: 2px dashed rgba(0, 212, 255, 0.3);
            border-radius: {config.theme.BORDER_RADIUS}px;
            padding: 3rem;
            text-align: center;
            color: rgba(255, 255, 255, 0.5);
            font-size: 1.2rem;
        }}
        
        /* Map Placeholder */
        .map-placeholder {{
            background: linear-gradient(135deg, rgba(0, 0, 0, 0.5), rgba(20, 30, 60, 0.5));
            border: 2px dashed rgba(123, 44, 191, 0.3);
            border-radius: {config.theme.BORDER_RADIUS}px;
            padding: 2rem;
            text-align: center;
            color: rgba(255, 255, 255, 0.5);
            min-height: 400px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }}
        
        /* Log Panel */
        .log-panel {{
            background: rgba(0, 0, 0, 0.4);
            border-radius: 8px;
            padding: 1rem;
            font-family: 'Courier New', monospace;
            font-size: 0.85rem;
            max-height: 200px;
            overflow-y: auto;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .log-entry {{
            padding: 0.25rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }}
        
        .log-info {{ color: {colors['primary']}; }}
        .log-warning {{ color: {colors['warning']}; }}
        .log-error {{ color: {colors['error']}; }}
        
        /* FPS Display */
        .fps-display {{
            font-family: 'Orbitron', sans-serif;
            font-size: 2rem;
            font-weight: 900;
            color: {colors['success']};
            text-align: center;
        }}
        
        /* Value Cards */
        .value-card {{
            background: rgba(0, 0, 0, 0.3);
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
            border-left: 3px solid {colors['primary']};
        }}
        
        .value-label {{
            font-size: 0.9rem;
            color: rgba(255, 255, 255, 0.6);
            margin-bottom: 0.25rem;
        }}
        
        .value-text {{
            font-size: 1.2rem;
            font-weight: 700;
            color: white;
        }}
        
        /* Scrollbar Styling */
        ::-webkit-scrollbar {{
            width: 8px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: rgba(0, 0, 0, 0.3);
            border-radius: 4px;
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: {colors['primary']};
            border-radius: 4px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: {colors['secondary']};
        }}
    </style>
    """, unsafe_allow_html=True)
