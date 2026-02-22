"""
RuralGuard AI - Vision Detector Module
Uses YOLOv8 for wildlife detection
"""
import cv2
from ultralytics import YOLO
import numpy as np
from typing import List, Dict, Tuple
import config
import torch

class VisionDetector:
    def __init__(self, model_path: str = config.YOLO_MODEL):
        """Initialize YOLO model"""
        # Fix for PyTorch 2.6+ weights_only security
        try:
            from ultralytics.nn.tasks import DetectionModel
            torch.serialization.add_safe_globals([DetectionModel])
        except:
            pass
        self.model = YOLO(model_path)
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        
    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Run detection on frame
        Returns list of detections with class, confidence, bbox
        """
        results = self.model(frame, conf=self.confidence_threshold, verbose=False)
        detections = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                bbox = box.xyxy[0].cpu().numpy()
                class_name = self.model.names[cls_id]
                
                detections.append({
                    'class': class_name,
                    'confidence': conf,
                    'bbox': bbox.tolist(),
                    'class_id': cls_id
                })
        
        return detections
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """Draw bounding boxes on frame"""
        annotated = frame.copy()
        
        for det in detections:
            bbox = det['bbox']
            x1, y1, x2, y2 = map(int, bbox)
            label = f"{det['class']}: {det['confidence']:.2f}"
            
            # Color based on severity
            color = (0, 255, 0)  # green default
            if det['class'] in config.WILDLIFE_CLASSES:
                severity = config.WILDLIFE_CLASSES[det['class']]['severity']
                if severity == 'HIGH':
                    color = (0, 0, 255)  # red
                elif severity == 'MEDIUM':
                    color = (0, 165, 255)  # orange
            
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            cv2.putText(annotated, label, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return annotated
    
    def filter_wildlife(self, detections: List[Dict]) -> List[Dict]:
        """Filter only wildlife detections"""
        wildlife = []
        
        for det in detections:
            class_name = det['class']
            conf = det['confidence']
            
            # Skip ignored classes
            if class_name in config.IGNORE_CLASSES:
                continue
            
            # Check wildlife
            if class_name in config.WILDLIFE_CLASSES:
                threshold = config.WILDLIFE_CLASSES[class_name]['threshold']
                if conf >= threshold:
                    wildlife.append(det)
            
            # Check domestic with higher threshold
            elif class_name in config.DOMESTIC_CLASSES:
                if conf >= config.DOMESTIC_THRESHOLD:
                    wildlife.append(det)
        
        return wildlife
