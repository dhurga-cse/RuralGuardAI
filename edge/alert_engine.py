"""
RuralGuard AI - Alert Engine
Manages alert triggering logic with cooldown and severity
"""
import time
from typing import Dict, List, Optional
from datetime import datetime
import config

class AlertEngine:
    def __init__(self):
        self.last_alert_time = 0
        self.alert_count = 0
        self.alert_history = []
        
    def should_trigger_alert(self, detections: List[Dict]) -> Optional[Dict]:
        """
        Determine if alert should be triggered
        Returns alert data if yes, None otherwise
        """
        if not detections:
            return None
        
        # Check cooldown
        current_time = time.time()
        if current_time - self.last_alert_time < config.COOLDOWN_SECONDS:
            return None
        
        # Get highest severity detection
        alert_detection = self._get_highest_severity(detections)
        if not alert_detection:
            return None
        
        # Create alert data
        alert_data = self._create_alert_data(alert_detection)
        
        # Update state
        self.last_alert_time = current_time
        self.alert_count += 1
        self.alert_history.append(alert_data)
        
        return alert_data
    
    def _get_highest_severity(self, detections: List[Dict]) -> Optional[Dict]:
        """Get detection with highest severity"""
        severity_order = {'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
        best_detection = None
        best_severity_level = 0
        
        for det in detections:
            class_name = det['class']
            if class_name in config.WILDLIFE_CLASSES:
                severity = config.WILDLIFE_CLASSES[class_name]['severity']
                level = severity_order.get(severity, 0)
                
                if level > best_severity_level:
                    best_severity_level = level
                    best_detection = det
                    best_detection['severity'] = severity
        
        return best_detection
    
    def _create_alert_data(self, detection: Dict) -> Dict:
        """Create structured alert data"""
        return {
            'timestamp': datetime.now().isoformat(),
            'animal_type': detection['class'],
            'confidence': detection['confidence'],
            'severity': detection.get('severity', 'MEDIUM'),
            'bbox': detection['bbox'],
            'location': 'Farm Boundary Camera 1',  # Demo location
            'triggered_actions': ['siren', 'voice', 'light', 'notification'],
            'language_used': config.DEFAULT_LANGUAGE
        }
    
    def get_cooldown_remaining(self) -> float:
        """Get remaining cooldown time"""
        elapsed = time.time() - self.last_alert_time
        remaining = max(0, config.COOLDOWN_SECONDS - elapsed)
        return remaining
    
    def reset_cooldown(self):
        """Manually reset cooldown"""
        self.last_alert_time = 0
