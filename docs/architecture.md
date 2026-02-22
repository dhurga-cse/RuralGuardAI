# RuralGuard AI - System Architecture

## High-Level Architecture

```mermaid
graph TB
    subgraph "Edge Layer"
        CAM[Webcam/Video Input]
        YOLO[YOLOv8 Detector]
        ALERT[Alert Engine]
        SIREN[Siren Player]
        VOICE[Voice Output]
        EVIDENCE[Evidence Storage]
    end
    
    subgraph "Backend Layer"
        API[FastAPI Server]
        AUTH[JWT Auth]
        DB[(SQLite DB)]
        ANALYTICS[Analytics Service]
    end
    
    subgraph "Frontend Layer"
        LOGIN[Login Page]
        FARMER[Farmer Dashboard]
        ADMIN[Admin Dashboard]
        OFFICER[Officer Dashboard]
    end
    
    CAM --> YOLO
    YOLO --> ALERT
    ALERT --> SIREN
    ALERT --> VOICE
    ALERT --> EVIDENCE
    ALERT --> API
    
    API --> AUTH
    API --> DB
    API --> ANALYTICS
    
    LOGIN --> API
    FARMER --> API
    ADMIN --> API
    OFFICER --> API
```

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant Webcam
    participant YOLOv8
    participant AlertEngine
    participant Actions
    participant Backend
    participant Dashboard
    
    Webcam->>YOLOv8: Capture Frame
    YOLOv8->>YOLOv8: Run Inference
    YOLOv8->>AlertEngine: Detections
    AlertEngine->>AlertEngine: Check Confidence
    AlertEngine->>AlertEngine: Check Cooldown
    
    alt Alert Triggered
        AlertEngine->>Actions: Trigger Siren
        AlertEngine->>Actions: Trigger Voice
        AlertEngine->>Actions: Save Evidence
        AlertEngine->>Backend: POST /alerts
        Backend->>Dashboard: WebSocket/Polling
        Dashboard->>Dashboard: Show Alert
    else No Alert
        AlertEngine->>Webcam: Continue Monitoring
    end
```

## Component Architecture

### 1. Edge Detection Service

```
edge/
├── edge_inference.py       # Main orchestrator
├── vision_detector.py      # YOLOv8 wrapper
│   ├── detect()           # Run inference
│   ├── filter_wildlife()  # Filter detections
│   └── draw_detections()  # Annotate frames
├── alert_engine.py         # Decision logic
│   ├── should_trigger_alert()
│   ├── get_highest_severity()
│   └── cooldown management
├── siren_player.py         # Audio alerts
├── voice_output.py         # TTS (Tamil/English)
└── evidence_storage.py     # Screenshot storage
```

**Key Responsibilities:**
- Capture video frames
- Run YOLOv8 inference
- Filter wildlife detections
- Apply confidence thresholds
- Manage alert cooldown
- Trigger actions (siren, voice, evidence)
- Send alerts to backend

### 2. Backend API Service

```
backend_api/
├── main.py                 # FastAPI app
│   ├── /auth/login
│   ├── /auth/me
│   ├── /alerts (GET, POST)
│   ├── /alerts/stats/analytics
│   └── /alerts/export/csv
├── database.py             # SQLite operations
│   ├── init_db()
│   ├── create_alert()
│   ├── get_alerts()
│   └── get_alert_stats()
└── auth.py                 # JWT authentication
    ├── create_access_token()
    └── decode_access_token()
```

**Key Responsibilities:**
- User authentication (JWT)
- Alert storage and retrieval
- Analytics computation
- CSV export
- User management
- Audit logging

### 3. Dashboard Frontend

```
dashboard/
├── login.html              # Authentication
├── farmer.html             # Farmer view
├── admin.html              # Admin analytics
├── js/
│   ├── api.js             # API client
│   ├── charts.js          # Chart.js wrapper
│   └── i18n.js            # Multilingual support
└── i18n/
    ├── english.json
    └── tamil.json
```

**Key Responsibilities:**
- User authentication UI
- Real-time alert display
- Analytics visualization
- Language switching
- Evidence viewing
- CSV export

## Database Schema

### Users Table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,           -- farmer, admin, officer
    full_name TEXT,
    email TEXT,
    phone TEXT,
    language TEXT DEFAULT 'english',
    created_at TIMESTAMP
);
```

### Alerts Table

```sql
CREATE TABLE alerts (
    id INTEGER PRIMARY KEY,
    timestamp TIMESTAMP NOT NULL,
    animal_type TEXT NOT NULL,    -- elephant, wild_boar, deer, etc.
    confidence REAL NOT NULL,     -- 0.0 to 1.0
    severity TEXT NOT NULL,       -- HIGH, MEDIUM, LOW
    location TEXT,
    evidence_image_path TEXT,
    language_used TEXT,
    triggered_actions TEXT,       -- JSON array
    bbox TEXT,                    -- JSON array [x1, y1, x2, y2]
    user_id INTEGER,
    status TEXT DEFAULT 'active',
    created_at TIMESTAMP
);
```

### Audit Logs Table

```sql
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT,
    ip_address TEXT,
    timestamp TIMESTAMP
);
```

## API Specification

### Authentication Endpoints

**POST /auth/login**
```json
Request:
{
  "username": "farmer1",
  "password": "farmer123"
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "farmer1",
    "role": "farmer",
    "full_name": "Farmer User"
  }
}
```

**GET /auth/me**
```
Headers: Authorization: Bearer <token>

Response:
{
  "id": 1,
  "username": "farmer1",
  "role": "farmer",
  "full_name": "Farmer User"
}
```

### Alert Endpoints

**POST /alerts**
```json
Request:
{
  "timestamp": "2024-01-15T10:30:00",
  "animal_type": "elephant",
  "confidence": 0.87,
  "severity": "HIGH",
  "location": "Farm Boundary Camera 1",
  "evidence_image_path": "evidence/20240115_103000_elephant.jpg",
  "language_used": "tamil",
  "triggered_actions": ["siren", "voice", "light", "notification"],
  "bbox": [100, 150, 400, 500]
}

Response:
{
  "id": 42,
  "status": "created",
  "alert": {...}
}
```

**GET /alerts?limit=100&severity=HIGH**
```json
Response:
{
  "alerts": [
    {
      "id": 42,
      "timestamp": "2024-01-15T10:30:00",
      "animal_type": "elephant",
      "confidence": 0.87,
      "severity": "HIGH",
      ...
    }
  ],
  "count": 15
}
```

**GET /alerts/stats/analytics**
```json
Response:
{
  "total": 150,
  "by_animal": [
    {"animal_type": "elephant", "count": 45},
    {"animal_type": "wild_boar", "count": 60},
    {"animal_type": "deer", "count": 45}
  ],
  "by_severity": [
    {"severity": "HIGH", "count": 50},
    {"severity": "MEDIUM", "count": 70},
    {"severity": "LOW", "count": 30}
  ],
  "by_day": [
    {"date": "2024-01-10", "count": 12},
    {"date": "2024-01-11", "count": 18}
  ],
  "by_hour": [
    {"hour": "00", "count": 5},
    {"hour": "01", "count": 8}
  ]
}
```

## Detection Algorithm

### YOLOv8 Detection Pipeline

```python
def detect_wildlife(frame):
    # 1. Run YOLOv8 inference
    results = yolo_model(frame, conf=0.65)
    
    # 2. Extract detections
    detections = []
    for result in results:
        for box in result.boxes:
            detection = {
                'class': model.names[box.cls],
                'confidence': box.conf,
                'bbox': box.xyxy
            }
            detections.append(detection)
    
    # 3. Filter wildlife
    wildlife = []
    for det in detections:
        if det['class'] in WILDLIFE_CLASSES:
            if det['confidence'] >= WILDLIFE_CLASSES[det['class']]['threshold']:
                wildlife.append(det)
    
    return wildlife
```

### Alert Decision Logic

```python
def should_trigger_alert(detections):
    # 1. Check if any detections
    if not detections:
        return None
    
    # 2. Check cooldown
    if time.now() - last_alert_time < COOLDOWN_SECONDS:
        return None
    
    # 3. Get highest severity
    best = None
    for det in detections:
        severity = WILDLIFE_CLASSES[det['class']]['severity']
        if severity == 'HIGH':
            best = det
            break
        elif severity == 'MEDIUM' and not best:
            best = det
    
    # 4. Create alert
    if best:
        return create_alert_data(best)
    
    return None
```

## Multilingual Architecture

### i18n Implementation

```javascript
// Load translations
translations = {
  english: { "login": "Login", "alerts": "Alerts", ... },
  tamil: { "login": "உள்நுழை", "alerts": "எச்சரிக்கைகள்", ... }
}

// Translate function
function t(key) {
  return translations[currentLanguage][key] || key;
}

// Update UI
function updateUI() {
  document.querySelectorAll('[data-i18n]').forEach(el => {
    el.textContent = t(el.getAttribute('data-i18n'));
  });
}
```

### Voice Output

```python
messages = {
    'english': {
        'elephant': "Warning! Elephant detected near your farm."
    },
    'tamil': {
        'elephant': "எச்சரிக்கை! யானை கண்டறியப்பட்டது."
    }
}

def speak(animal, language):
    message = messages[language][animal]
    tts_engine.say(message)
    tts_engine.runAndWait()
```

## Security Architecture

### Authentication Flow

```
1. User submits credentials
2. Backend validates against database
3. Backend generates JWT token
4. Token includes: username, role, expiry
5. Client stores token in localStorage
6. Client sends token in Authorization header
7. Backend validates token on each request
```

### JWT Token Structure

```json
{
  "sub": "farmer1",
  "role": "farmer",
  "exp": 1705334400
}
```

## Deployment Architecture

### Local Deployment

```
Laptop
├── Backend (Port 8000)
├── Dashboard (Port 8080)
└── Edge Detection (Local process)
```

### Docker Deployment

```
Docker Network
├── backend container (Port 8000)
├── dashboard container (Port 8080)
└── edge container (with webcam access)
```

### Cloud Deployment (Future)

```
AWS/Azure
├── EC2/VM: Backend API
├── S3/Blob: Evidence storage
├── RDS/SQL: Database
└── CloudFront/CDN: Dashboard
```

## Performance Considerations

### Optimization Strategies

1. **Model Selection**
   - YOLOv8n (nano): Fast, 80% accuracy
   - YOLOv8s (small): Balanced
   - YOLOv8m (medium): Accurate, slower

2. **Frame Processing**
   - Skip frames: Process every 2nd frame
   - Reduce resolution: 640x480 default
   - GPU acceleration: CUDA if available

3. **Alert Throttling**
   - Cooldown: 30 seconds default
   - Max alerts per hour: 20
   - Confidence threshold: 0.65

4. **Database Optimization**
   - Index on timestamp
   - Index on animal_type
   - Periodic cleanup of old evidence

## Scalability

### Horizontal Scaling

- Multiple edge devices → Single backend
- Load balancer for backend API
- Database replication
- CDN for dashboard

### Vertical Scaling

- Increase backend CPU/RAM
- GPU for edge detection
- SSD for evidence storage

## Monitoring & Logging

### Metrics to Track

- Detection latency
- Alert frequency
- False positive rate
- API response time
- Database query time
- Evidence storage usage

### Logging Strategy

```python
# Edge logs
logger.info(f"Detection: {animal} @ {confidence}")
logger.warning(f"Alert triggered: {alert_id}")

# Backend logs
logger.info(f"API request: {endpoint} by {user}")
logger.error(f"Database error: {error}")
```

## Error Handling

### Edge Service

- Webcam failure → Retry with different camera ID
- Model load failure → Download model
- Backend unreachable → Queue alerts locally

### Backend Service

- Database connection failure → Retry with backoff
- Invalid token → Return 401
- Missing data → Return 400 with details

### Dashboard

- API failure → Show error message
- Network timeout → Retry with exponential backoff
- Invalid credentials → Clear and redirect to login

---

**Architecture Version**: 1.0  
**Last Updated**: 2024  
**Status**: Production Ready
