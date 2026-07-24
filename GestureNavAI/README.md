# GestureNav AI - Touchless Navigation Brain

A futuristic automotive dashboard that enables touchless navigation through hand gestures and voice commands using computer vision and speech recognition.

## Project Overview

GestureNav AI is a Streamlit-based application designed for automotive environments, allowing drivers to interact with OpenStreetMap navigation without physical contact. The system uses a laptop webcam and microphone to capture hand gestures and voice commands, providing a safe and intuitive driving experience.

## Features

- **Touchless Navigation**: Control maps using hand gestures via MediaPipe
- **Voice Commands**: Navigate using speech recognition
- **Real-time Computer Vision**: Face and hand detection with OpenCV
- **Interactive Maps**: OpenStreetMap integration with Folium
- **Futuristic UI**: Premium automotive infotainment dashboard design
- **Glassmorphism Design**: Modern dark theme with gradient effects
- **Real-time Status**: Live system health and performance monitoring

## Folder Structure

```
GestureNavAI/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── assets/               # Static assets (images, icons)
├── gesture/              # Gesture recognition modules
├── vision/               # Computer vision processing
├── voice/                # Speech recognition and TTS
├── map/                  # Map integration and control
├── utils/                # Utility modules
│   ├── config.py         # Centralized configuration
│   ├── logger.py         # Logging system
│   └── helpers.py        # Helper functions
└── logs/                 # Application logs
```

## Installation

### Prerequisites

- Python 3.11 or higher
- Webcam
- Microphone

### Setup Steps

1. Clone the repository:
```bash
cd GestureNavAI
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install PyAudio (Windows specific):
```bash
pip install pipwin
pipwin install pyaudio
```

## How to Run

1. Activate your virtual environment (if created)

2. Run the Streamlit application:
```bash
streamlit run app.py
```

3. The application will open in your default web browser at `http://localhost:8501`

## Libraries Used

- **Streamlit**: Web application framework
- **OpenCV**: Computer vision and image processing
- **MediaPipe**: Hand and face detection (21 hand landmarks)
- **NumPy**: Numerical computing
- **Pandas**: Data manipulation
- **Folium**: Interactive maps
- **streamlit-folium**: Streamlit-Folium integration
- **SpeechRecognition**: Speech-to-text
- **PyAudio**: Audio input/output
- **pyttsx3**: Text-to-speech
- **Pillow**: Image processing

## Architecture

The application follows a modular architecture:

- **Configuration Layer**: Centralized settings in `utils/config.py`
- **Utility Layer**: Reusable functions in `utils/helpers.py`
- **Logging Layer**: Structured logging in `utils/logger.py`
- **Vision Layer**: Computer vision processing in `vision/`
- **Gesture Layer**: Gesture recognition in `gesture/`
- **Voice Layer**: Speech recognition in `voice/`
- **Map Layer**: Navigation control in `map/`
- **Presentation Layer**: Streamlit UI in `app.py`

## Future Scope

- Advanced gesture patterns (pinch, swipe, rotate)
- Multi-language voice support
- Offline map caching
- Driver attention monitoring
- Vehicle integration (CAN bus)
- Mobile companion app
- Cloud synchronization
- ML-based gesture personalization

## Demo Instructions

1. Launch the application using `streamlit run app.py`
2. Allow camera and microphone permissions when prompted
3. Position yourself in front of the webcam
4. The dashboard will display:
   - Camera feed with status indicators
   - Interactive map panel
   - System health metrics
   - Real-time logs
5. Use hand gestures to control map navigation (Phase 2+)
6. Use voice commands for navigation (Phase 2+)

## System Requirements

- Operating System: Windows/Linux/macOS
- RAM: 8GB minimum (16GB recommended)
- Processor: Intel i5 or equivalent
- Webcam: 720p or higher
- Microphone: Built-in or external

## License

This project is developed for the Stellantis Hackathon.

## Contact

For questions or feedback, please contact the development team.
