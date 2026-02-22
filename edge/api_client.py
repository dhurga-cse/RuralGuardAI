"""
RuralGuard AI - API Client
Handles backend communication with JWT authentication
"""
import requests
import json
from typing import Dict, Optional

class APIClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.token = None
        self.auto_login()
    
    def auto_login(self):
        """Auto-login with default credentials"""
        try:
            response = requests.post(
                f"{self.base_url}/auth/login",
                json={"username": "farmer1", "password": "farmer123"},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                self.token = data['access_token']
                print("✅ Auto-login successful")
            else:
                print("⚠️ Auto-login failed, will retry on alert")
        except Exception as e:
            print(f"⚠️ Backend not available: {e}")
    
    def get_headers(self) -> Dict:
        """Get headers with JWT token"""
        headers = {'Content-Type': 'application/json'}
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        return headers
    
    def send_alert(self, alert_data: Dict) -> bool:
        """Send alert to backend"""
        try:
            # Retry login if no token
            if not self.token:
                self.auto_login()
            
            response = requests.post(
                f"{self.base_url}/alerts",
                json=alert_data,
                headers=self.get_headers(),
                timeout=5
            )
            
            if response.status_code == 401:
                # Token expired, retry login
                print("🔄 Token expired, re-authenticating...")
                self.auto_login()
                response = requests.post(
                    f"{self.base_url}/alerts",
                    json=alert_data,
                    headers=self.get_headers(),
                    timeout=5
                )
            
            if response.status_code == 200:
                print("✅ Alert sent to backend")
                return True
            else:
                print(f"⚠️ Backend response: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"⚠️ Backend connection failed: {e}")
            return False
    
    def health_check(self) -> bool:
        """Check if backend is available"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=2)
            return response.status_code == 200
        except:
            return False
