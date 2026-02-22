# RuralGuard AI - Testing & Evaluation Guide

## Test Plan Overview

This document provides comprehensive testing scenarios, evaluation metrics, and Amazon Q optimization prompts for the RuralGuard AI system.

---

## 1. Unit Testing

### Edge Detection Tests

**Test: YOLOv8 Model Loading**
```python
def test_model_loading():
    detector = VisionDetector()
    assert detector.model is not None
    assert detector.confidence_threshold == 0.65
```

**Test: Wildlife Filtering**
```python
def test_wildlife_filtering():
    detector = VisionDetector()
    detections = [
        {'class': 'elephant', 'confidence': 0.85},
        {'class': 'person', 'confidence': 0.90},
        {'class': 'wild_boar', 'confidence': 0.70}
    ]
    wildlife = detector.filter_wildlife(detections)
    assert len(wildlife) == 2
    assert 'person' not in [d['class'] for d in wildlife]
```

**Test: Alert Engine Cooldown**
```python
def test_cooldown_logic():
    engine = AlertEngine()
    detection = {'class': 'elephant', 'confidence': 0.85}
    
    # First alert should trigger
    alert1 = engine.should_trigger_alert([detection])
    assert alert1 is not None
    
    # Second alert within cooldown should not trigger
    alert2 = engine.should_trigger_alert([detection])
    assert alert2 is None
```

### Backend API Tests

**Test: User Authentication**
```python
def test_login():
    response = client.post("/auth/login", json={
        "username": "farmer1",
        "password": "farmer123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
```

**Test: Alert Creation**
```python
def test_create_alert():
    token = get_auth_token()
    response = client.post("/alerts", 
        headers={"Authorization": f"Bearer {token}"},
        json={
            "timestamp": "2024-01-15T10:30:00",
            "animal_type": "elephant",
            "confidence": 0.87,
            "severity": "HIGH",
            "location": "Farm Boundary"
        }
    )
    assert response.status_code == 200
    assert response.json()["status"] == "created"
```

**Test: Analytics Endpoint**
```python
def test_analytics():
    token = get_admin_token()
    response = client.get("/alerts/stats/analytics",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "by_animal" in data
```

---

## 2. Integration Testing

### End-to-End Alert Flow

**Scenario: Elephant Detection to Dashboard**

1. **Setup**
   - Start backend API
   - Start dashboard
   - Start edge detection

2. **Action**
   - Play elephant video to webcam
   - Wait for detection

3. **Expected Results**
   - ✅ YOLOv8 detects elephant with >0.65 confidence
   - ✅ Alert engine triggers alert
   - ✅ Siren plays
   - ✅ Voice output speaks Tamil/English message
   - ✅ Evidence screenshot saved
   - ✅ Alert sent to backend API
   - ✅ Alert stored in database
   - ✅ Dashboard updates with new alert

4. **Verification**
   ```bash
   # Check evidence file
   ls evidence/ | grep elephant
   
   # Check database
   sqlite3 ruralguard.db "SELECT * FROM alerts ORDER BY id DESC LIMIT 1;"
   
   # Check API
   curl -H "Authorization: Bearer <token>" http://localhost:8000/alerts
   ```

### Multilingual Flow

**Scenario: Language Switching**

1. Login to dashboard (English)
2. Click "தமிழ்" button
3. Verify all UI elements switch to Tamil
4. Trigger alert
5. Verify voice output is in Tamil
6. Switch back to English
7. Verify UI switches back

---

## 3. Performance Testing

### Detection Latency

**Test: Frame Processing Speed**
```python
import time

def test_detection_latency():
    detector = VisionDetector()
    frame = cv2.imread('test_image.jpg')
    
    start = time.time()
    detections = detector.detect(frame)
    latency = time.time() - start
    
    assert latency < 0.5  # Should process in <500ms
    print(f"Detection latency: {latency*1000:.2f}ms")
```

**Expected Performance:**
- YOLOv8n on CPU: 100-300ms per frame
- YOLOv8n on GPU: 10-50ms per frame
- Alert trigger latency: <2 seconds total

### API Response Time

**Test: Backend Performance**
```python
def test_api_response_time():
    start = time.time()
    response = client.get("/alerts")
    latency = time.time() - start
    
    assert latency < 0.2  # Should respond in <200ms
    print(f"API latency: {latency*1000:.2f}ms")
```

### Load Testing

**Scenario: Multiple Concurrent Alerts**
```python
import concurrent.futures

def send_alert():
    return client.post("/alerts", json=alert_data)

with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(send_alert) for _ in range(100)]
    results = [f.result() for f in futures]

success_rate = sum(1 for r in results if r.status_code == 200) / len(results)
assert success_rate > 0.95  # 95% success rate
```

---

## 4. Accuracy Testing

### Detection Accuracy Metrics

**Test Dataset:**
- 50 elephant images
- 50 wild boar images
- 50 deer images
- 50 human images (should not trigger)
- 50 domestic animal images (should not trigger)

**Metrics:**
```python
def calculate_metrics(predictions, ground_truth):
    tp = sum(1 for p, g in zip(predictions, ground_truth) if p == g and p == 1)
    fp = sum(1 for p, g in zip(predictions, ground_truth) if p == 1 and g == 0)
    fn = sum(1 for p, g in zip(predictions, ground_truth) if p == 0 and g == 1)
    tn = sum(1 for p, g in zip(predictions, ground_truth) if p == g and p == 0)
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    return {
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'accuracy': (tp + tn) / (tp + fp + fn + tn)
    }
```

**Target Metrics:**
- Precision: >85%
- Recall: >80%
- F1-Score: >82%
- False Positive Rate: <10%

### False Alarm Testing

**Scenario 1: Human Detection**
- Show human face to webcam
- Expected: No alert triggered

**Scenario 2: Domestic Animals**
- Show dog/cat image
- Expected: No alert (unless confidence >0.90)

**Scenario 3: Low Confidence**
- Show blurry wildlife image
- Expected: No alert if confidence <0.65

---

## 5. User Acceptance Testing

### Farmer Dashboard Tests

**Test Case 1: View Recent Alerts**
1. Login as farmer1
2. Navigate to dashboard
3. Verify alerts table displays recent detections
4. Verify stats cards show correct counts

**Test Case 2: Language Switch**
1. Click Tamil button
2. Verify all text switches to Tamil
3. Click English button
4. Verify all text switches back

**Test Case 3: Real-time Updates**
1. Keep dashboard open
2. Trigger alert from edge
3. Verify dashboard updates within 10 seconds

### Admin Dashboard Tests

**Test Case 1: View Analytics**
1. Login as admin
2. Navigate to analytics section
3. Verify all charts render correctly:
   - Animal distribution pie chart
   - Severity pie chart
   - Alerts by day bar chart
   - Alerts by hour bar chart
   - Trend line chart

**Test Case 2: Export CSV**
1. Click "Export CSV" button
2. Verify CSV file downloads
3. Verify CSV contains all alert data

**Test Case 3: User Management**
1. Navigate to users section
2. Verify user list displays
3. Test add user functionality

---

## 6. Security Testing

### Authentication Tests

**Test: Invalid Credentials**
```python
def test_invalid_login():
    response = client.post("/auth/login", json={
        "username": "invalid",
        "password": "wrong"
    })
    assert response.status_code == 401
```

**Test: Expired Token**
```python
def test_expired_token():
    expired_token = create_expired_token()
    response = client.get("/alerts",
        headers={"Authorization": f"Bearer {expired_token}"}
    )
    assert response.status_code == 401
```

**Test: Role-Based Access**
```python
def test_farmer_cannot_access_admin():
    farmer_token = get_farmer_token()
    response = client.get("/alerts/stats/analytics",
        headers={"Authorization": f"Bearer {farmer_token}"}
    )
    assert response.status_code == 403
```

---

## 7. Amazon Q Evaluation Prompts

### Prompt Pack 1: Detection Scenarios

```
1. "Generate alert JSON for elephant detection with 0.87 confidence at 10:30 AM"

2. "Simulate 10 random wildlife alerts with varying severities and timestamps"

3. "Create test data for 5 elephants, 3 wild boars, and 2 deer detections"

4. "Generate evidence screenshot metadata for a high-severity tiger alert"

5. "Create cooldown scenario: 3 elephant detections within 1 minute"
```

### Prompt Pack 2: Analytics & Reporting

```
6. "Generate pie chart data showing 40% elephant, 35% boar, 25% deer distribution"

7. "Create bar chart data for alerts by hour showing peak at 2 AM and 8 PM"

8. "Generate 7-day trend data with increasing intrusion pattern"

9. "Create CSV export with 50 sample alerts including all fields"

10. "Generate analytics summary report for last 30 days"
```

### Prompt Pack 3: Multilingual Testing

```
11. "Switch entire dashboard UI to Tamil and show all translated labels"

12. "Generate Tamil voice output script for elephant detection"

13. "Create bilingual alert notification: English + Tamil side by side"

14. "Test language persistence: login in Tamil, navigate, verify consistency"

15. "Generate translation coverage report: missing keys in Tamil"
```

### Prompt Pack 4: Edge Cases

```
16. "Test detection with very low light image (night scenario)"

17. "Simulate webcam connection failure and recovery"

18. "Test backend API unavailable: queue alerts locally"

19. "Generate alert during active cooldown period"

20. "Test multiple animals in single frame: elephant + deer"
```

### Prompt Pack 5: Performance Testing

```
21. "Benchmark YOLOv8 inference time on 100 test images"

22. "Load test: send 1000 alerts to backend in 1 minute"

23. "Measure end-to-end latency: detection to dashboard update"

24. "Test evidence storage: save 500 screenshots, measure disk usage"

25. "Profile database query performance with 10,000 alerts"
```

---

## 8. Automated Evaluation Harness

### Test Runner Script

```python
# test_runner.py
import json
import time
from edge_inference import EdgeInference
from backend_api.main import app
from fastapi.testclient import TestClient

class EvaluationHarness:
    def __init__(self):
        self.edge = EdgeInference()
        self.client = TestClient(app)
        self.results = []
    
    def run_detection_test(self, image_path, expected_animal):
        """Test single image detection"""
        frame = cv2.imread(image_path)
        detections = self.edge.detector.detect(frame)
        wildlife = self.edge.detector.filter_wildlife(detections)
        
        detected = any(d['class'] == expected_animal for d in wildlife)
        
        self.results.append({
            'test': 'detection',
            'image': image_path,
            'expected': expected_animal,
            'detected': detected,
            'pass': detected
        })
    
    def run_alert_flow_test(self):
        """Test complete alert flow"""
        start_time = time.time()
        
        # Simulate detection
        alert_data = {
            'timestamp': datetime.now().isoformat(),
            'animal_type': 'elephant',
            'confidence': 0.87,
            'severity': 'HIGH',
            'location': 'Test Location'
        }
        
        # Send to backend
        response = self.client.post('/alerts', json=alert_data)
        
        latency = time.time() - start_time
        
        self.results.append({
            'test': 'alert_flow',
            'latency': latency,
            'status_code': response.status_code,
            'pass': response.status_code == 200 and latency < 2.0
        })
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("Running RuralGuard AI Evaluation Harness...")
        
        # Detection tests
        test_images = [
            ('test_data/elephant1.jpg', 'elephant'),
            ('test_data/boar1.jpg', 'wild_boar'),
            ('test_data/deer1.jpg', 'deer'),
            ('test_data/human1.jpg', None),  # Should not detect
        ]
        
        for image, expected in test_images:
            self.run_detection_test(image, expected)
        
        # Alert flow test
        self.run_alert_flow_test()
        
        # Generate report
        self.generate_report()
    
    def generate_report(self):
        """Generate evaluation report"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r['pass'])
        
        print("\n" + "="*60)
        print("EVALUATION REPORT")
        print("="*60)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {passed/total*100:.1f}%")
        print("="*60)
        
        # Save to JSON
        with open('evaluation_report.json', 'w') as f:
            json.dump(self.results, f, indent=2)

if __name__ == "__main__":
    harness = EvaluationHarness()
    harness.run_all_tests()
```

---

## 9. Demo Test Scenarios

### Scenario 1: Live Webcam Demo (2 minutes)

**Setup:**
```bash
# Terminal 1
cd backend_api && python main.py

# Terminal 2
cd dashboard && python -m http.server 8080

# Terminal 3
cd edge && python edge_inference.py --mode webcam --language tamil
```

**Demo Steps:**
1. Open dashboard: http://localhost:8080
2. Login as farmer1
3. Show elephant video on phone to webcam
4. Observe:
   - Siren sound plays
   - Tamil voice: "எச்சரிக்கை! யானை கண்டறியப்பட்டது"
   - Dashboard shows new alert
   - Evidence screenshot saved

### Scenario 2: Admin Analytics Demo (1 minute)

1. Login as admin
2. Navigate to analytics
3. Show charts with sample data
4. Export CSV
5. Switch to Tamil
6. Show translated interface

### Scenario 3: False Alarm Prevention (30 seconds)

1. Show human face to webcam
2. Demonstrate no alert triggered
3. Show dog image
4. Demonstrate no alert (or high threshold)

---

## 10. Evaluation Checklist

### Functional Requirements
- [ ] Webcam detection works
- [ ] Video file detection works
- [ ] Image detection works
- [ ] Alert triggers correctly
- [ ] Siren plays
- [ ] Voice output works (Tamil + English)
- [ ] Evidence saved
- [ ] Backend API receives alerts
- [ ] Database stores alerts
- [ ] Dashboard displays alerts
- [ ] Login authentication works
- [ ] Role-based access works
- [ ] Language switching works
- [ ] Analytics charts render
- [ ] CSV export works

### Non-Functional Requirements
- [ ] Detection latency <2 seconds
- [ ] API response time <200ms
- [ ] False positive rate <10%
- [ ] Detection accuracy >85%
- [ ] UI responsive on mobile
- [ ] System stable for 1 hour continuous operation
- [ ] Handles 100 concurrent users
- [ ] Evidence storage efficient

### User Experience
- [ ] UI intuitive and easy to navigate
- [ ] Tamil translations accurate
- [ ] Voice output clear and understandable
- [ ] Alerts not overwhelming (cooldown works)
- [ ] Charts easy to interpret
- [ ] Error messages helpful

---

## Success Criteria Summary

| Metric | Target | Actual |
|--------|--------|--------|
| Detection Accuracy | >85% | ___ |
| False Positive Rate | <10% | ___ |
| Alert Latency | <2s | ___ |
| API Response Time | <200ms | ___ |
| System Uptime | >99% | ___ |
| User Satisfaction | >4/5 | ___ |

---

**Testing Version**: 1.0  
**Last Updated**: 2024  
**Status**: Ready for Evaluation
