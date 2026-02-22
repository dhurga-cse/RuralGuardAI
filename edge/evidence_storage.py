"""
RuralGuard AI - Evidence Storage
Saves detection screenshots with metadata
"""
import cv2
import os
import json
from datetime import datetime
from typing import Dict
import config

class EvidenceStorage:
    def __init__(self, evidence_dir: str = config.EVIDENCE_DIR):
        self.evidence_dir = evidence_dir
        os.makedirs(evidence_dir, exist_ok=True)
    
    def save_evidence(self, frame, alert_data: Dict) -> str:
        """Save evidence image and metadata"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        animal = alert_data['animal_type']
        
        # Save image
        image_filename = f"{timestamp}_{animal}.jpg"
        image_path = os.path.join(self.evidence_dir, image_filename)
        cv2.imwrite(image_path, frame)
        
        # Save metadata
        meta_filename = f"{timestamp}_{animal}.json"
        meta_path = os.path.join(self.evidence_dir, meta_filename)
        with open(meta_path, 'w') as f:
            json.dump(alert_data, f, indent=2)
        
        print(f"💾 Evidence saved: {image_filename}")
        return image_path
    
    def cleanup_old_evidence(self):
        """Remove old evidence files if exceeding limit"""
        files = sorted([f for f in os.listdir(self.evidence_dir) if f.endswith('.jpg')])
        
        if len(files) > config.MAX_EVIDENCE_FILES:
            files_to_delete = files[:-config.MAX_EVIDENCE_FILES]
            for f in files_to_delete:
                os.remove(os.path.join(self.evidence_dir, f))
                # Also remove corresponding json
                json_file = f.replace('.jpg', '.json')
                json_path = os.path.join(self.evidence_dir, json_file)
                if os.path.exists(json_path):
                    os.remove(json_path)
