"""
RuralGuard AI - Edge Inference
Main detection script with multiple modes
"""
import cv2
import argparse
import time
from vision_detector import VisionDetector
from alert_engine import AlertEngine
from siren_player import SirenPlayer
from voice_output import VoiceOutput
from evidence_storage import EvidenceStorage
from api_client import APIClient
import config

class EdgeInference:
    def __init__(self, language='english'):
        print("🚀 Initializing RuralGuard AI Edge Detection...")
        self.detector = VisionDetector()
        self.alert_engine = AlertEngine()
        self.siren = SirenPlayer()
        self.voice = VoiceOutput()
        self.evidence = EvidenceStorage()
        self.api_client = APIClient(config.BACKEND_URL)
        self.language = language
        print("✅ Initialization complete")
    
    def process_frame(self, frame):
        """Process single frame"""
        # Run detection
        detections = self.detector.detect(frame)
        
        # Filter wildlife
        wildlife = self.detector.filter_wildlife(detections)
        
        # Draw detections
        annotated = self.detector.draw_detections(frame, detections)
        
        # Check if alert should trigger
        alert_data = self.alert_engine.should_trigger_alert(wildlife)
        
        if alert_data:
            self.handle_alert(frame, alert_data)
        
        # Display cooldown status
        cooldown = self.alert_engine.get_cooldown_remaining()
        if cooldown > 0:
            cv2.putText(annotated, f"Cooldown: {cooldown:.1f}s", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        return annotated, alert_data
    
    def handle_alert(self, frame, alert_data):
        """Handle triggered alert"""
        print("\n" + "="*60)
        print("🚨 WILDLIFE INTRUSION ALERT!")
        print(f"   Animal: {alert_data['animal_type']}")
        print(f"   Confidence: {alert_data['confidence']:.2%}")
        print(f"   Severity: {alert_data['severity']}")
        print(f"   Time: {alert_data['timestamp']}")
        print("="*60 + "\n")
        
        # Trigger siren
        self.siren.play()
        
        # Trigger voice
        self.voice.speak(alert_data['animal_type'], self.language)
        
        # Save evidence
        evidence_path = self.evidence.save_evidence(frame, alert_data)
        alert_data['evidence_image_path'] = evidence_path
        
        # Send to backend
        self.send_to_backend(alert_data)
    
    def send_to_backend(self, alert_data):
        """Send alert to backend API"""
        self.api_client.send_alert(alert_data)
    
    def run_webcam(self):
        """Run detection on webcam"""
        print("📹 Starting webcam detection...")
        cap = cv2.VideoCapture(config.CAMERA_ID)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
        
        if not cap.isOpened():
            print("❌ Cannot open webcam")
            return
        
        print("✅ Webcam active. Press 'q' to quit, 'r' to reset cooldown")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            annotated, alert = self.process_frame(frame)
            
            # Display
            cv2.imshow('RuralGuard AI - Wildlife Detection', annotated)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                self.alert_engine.reset_cooldown()
                print("🔄 Cooldown reset")
        
        cap.release()
        cv2.destroyAllWindows()
    
    def run_video(self, video_path):
        """Run detection on video file"""
        print(f"🎥 Processing video: {video_path}")
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"❌ Cannot open video: {video_path}")
            return
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            annotated, alert = self.process_frame(frame)
            
            cv2.imshow('RuralGuard AI - Video Detection', annotated)
            
            if cv2.waitKey(30) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def run_image(self, image_path):
        """Run detection on image"""
        print(f"🖼️ Processing image: {image_path}")
        frame = cv2.imread(image_path)
        
        if frame is None:
            print(f"❌ Cannot load image: {image_path}")
            return
        
        annotated, alert = self.process_frame(frame)
        
        cv2.imshow('RuralGuard AI - Image Detection', annotated)
        print("Press any key to close...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()

def main():
    parser = argparse.ArgumentParser(description='RuralGuard AI Edge Detection')
    parser.add_argument('--mode', choices=['webcam', 'video', 'image'], 
                       default='webcam', help='Detection mode')
    parser.add_argument('--file', help='Video or image file path')
    parser.add_argument('--language', choices=['english', 'tamil'], 
                       default='english', help='Alert language')
    
    args = parser.parse_args()
    
    edge = EdgeInference(language=args.language)
    
    if args.mode == 'webcam':
        edge.run_webcam()
    elif args.mode == 'video':
        if not args.file:
            print("❌ --file required for video mode")
            return
        edge.run_video(args.file)
    elif args.mode == 'image':
        if not args.file:
            print("❌ --file required for image mode")
            return
        edge.run_image(args.file)

if __name__ == "__main__":
    main()
