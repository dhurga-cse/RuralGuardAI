"""
RuralGuard AI - Backend API
FastAPI application
"""
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uvicorn

from database import Database
from auth import create_access_token, decode_access_token, verify_password, hash_password

app = FastAPI(title="RuralGuard AI API", version="1.0.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


db = Database()


class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

class AlertCreate(BaseModel):
    timestamp: str
    animal_type: str
    confidence: float
    severity: str
    location: str
    evidence_image_path: Optional[str] = None
    language_used: str = "english"
    triggered_actions: List[str] = []
    bbox: List[float] = []

class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    full_name: Optional[str] = None
    email: Optional[str] = None

# Dependency to get current user
def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        token = authorization.replace("Bearer ", "")
        payload = decode_access_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        username = payload.get("sub")
        user = db.get_user_by_username(username)
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        return user
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

# Routes
@app.get("/")
def root():
    return {
        "message": "RuralGuard AI API",
        "version": "1.0.0",
        "status": "active"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/auth/login", response_model=LoginResponse)
def login(request: LoginRequest):
    """User login"""
    user = db.get_user_by_username(request.username)
    
    if not user or not verify_password(request.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user['username'], "role": user['role']})
    
    # Remove password hash from response
    user_data = {k: v for k, v in user.items() if k != 'password_hash'}
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_data
    }

@app.get("/auth/me")
def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user info"""
    user_data = {k: v for k, v in current_user.items() if k != 'password_hash'}
    return user_data

@app.post("/alerts")
def create_alert(alert: AlertCreate, current_user: dict = Depends(get_current_user)):
    """Create new alert"""
    alert_data = alert.dict()
    alert_id = db.create_alert(alert_data)
    
    db.log_audit(current_user['id'], "alert_created", f"Alert ID: {alert_id}")
    
    return {"id": alert_id, "status": "created", "alert": alert_data}

@app.get("/alerts")
def get_alerts(limit: int = 100, severity: Optional[str] = None, 
               current_user: dict = Depends(get_current_user)):
    """Get alerts"""
    alerts = db.get_alerts(limit=limit, severity=severity)
    return {"alerts": alerts, "count": len(alerts)}

@app.get("/alerts/{alert_id}")
def get_alert(alert_id: int, current_user: dict = Depends(get_current_user)):
    """Get specific alert"""
    alerts = db.get_alerts(limit=1000)
    alert = next((a for a in alerts if a['id'] == alert_id), None)
    
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    return alert

@app.get("/alerts/stats/analytics")
def get_analytics(current_user: dict = Depends(get_current_user)):
    """Get alert statistics for analytics dashboard"""
    if current_user['role'] not in ['admin', 'officer']:
        raise HTTPException(status_code=403, detail="Access denied")
    
    stats = db.get_alert_stats()
    return stats

@app.get("/alerts/export/csv")
def export_alerts_csv(current_user: dict = Depends(get_current_user)):
    """Export alerts as CSV"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    alerts = db.get_alerts(limit=10000)
    
    # Generate CSV content
    csv_lines = ["id,timestamp,animal_type,confidence,severity,location"]
    for alert in alerts:
        csv_lines.append(
            f"{alert['id']},{alert['timestamp']},{alert['animal_type']},"
            f"{alert['confidence']},{alert['severity']},{alert['location']}"
        )
    
    return {"csv": "\n".join(csv_lines), "count": len(alerts)}

@app.post("/users")
def create_user(user: UserCreate, current_user: dict = Depends(get_current_user)):
    """Create new user (admin only)"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # Check if user exists
    existing = db.get_user_by_username(user.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    password_hash = hash_password(user.password)
    user_id = db.create_user(user.username, password_hash, user.role, 
                             user.full_name, user.email)
    
    db.log_audit(current_user['id'], "user_created", f"User ID: {user_id}")
    
    return {"id": user_id, "username": user.username, "status": "created"}

@app.get("/users")
def get_users(current_user: dict = Depends(get_current_user)):
    """Get all users (admin only)"""
    if current_user['role'] != 'admin':
        raise HTTPException(status_code=403, detail="Admin access required")
    
    # This is a simplified version - you'd implement proper user listing
    return {"message": "User listing endpoint", "current_user": current_user['username']}

if __name__ == "__main__":
    # Create default users
    try:
        db.create_user("farmer1", hash_password("farmer123"), "farmer", "Farmer User", "farmer@example.com")
        db.create_user("admin", hash_password("admin123"), "admin", "Admin User", "admin@example.com")
        db.create_user("officer1", hash_password("officer123"), "officer", "Forest Officer", "officer@example.com")
        print("✅ Default users created")
    except:
        print("ℹ️ Default users already exist")
    
    print("🚀 Starting RuralGuard AI Backend API...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
