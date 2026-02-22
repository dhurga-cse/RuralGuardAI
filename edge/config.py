# RuralGuard AI - Edge Configuration

# YOLO Model Configuration
YOLO_MODEL = "yolov8n.pt"  # nano model for speed
CONFIDENCE_THRESHOLD = 0.65
IOU_THRESHOLD = 0.45

# Wildlife Classes (COCO dataset mapping)
WILDLIFE_CLASSES = {
    'elephant': {'severity': 'HIGH', 'threshold': 0.65},
    'bear': {'severity': 'HIGH', 'threshold': 0.70},
    'tiger': {'severity': 'HIGH', 'threshold': 0.70},
    'wild_boar': {'severity': 'MEDIUM', 'threshold': 0.65},
    'deer': {'severity': 'LOW', 'threshold': 0.60},
    'zebra': {'severity': 'MEDIUM', 'threshold': 0.65},  
}

# Ignore classes
IGNORE_CLASSES = ['person', 'car', 'truck', 'bicycle']
DOMESTIC_CLASSES = ['dog', 'cat', 'cow', 'horse', 'sheep']
DOMESTIC_THRESHOLD = 0.90  # higher threshold for domestic animals

# Alert Configuration
COOLDOWN_SECONDS = 30
MAX_ALERTS_PER_HOUR = 20

# Backend API
BACKEND_URL = "http://localhost:8000"
API_TIMEOUT = 5

# Evidence Storage
EVIDENCE_DIR = "evidence"
MAX_EVIDENCE_FILES = 1000

# Audio Configuration
# SIREN_SOUND = "dashboard/assets/siren.mp3"
SIREN_SOUND = "../dashboard/assets/siren.wav"
SIREN_DURATION = 5  # seconds

# Language
DEFAULT_LANGUAGE = "english"  # or "tamil"

# Camera Configuration
CAMERA_ID = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30
