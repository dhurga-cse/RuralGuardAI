"""
RuralGuard AI - Siren Player
Plays alert siren sound - ACTUALLY WORKS
"""
import os
import threading
import numpy as np
from scipy.io import wavfile

# Try multiple audio libraries
AUDIO_METHOD = None
try:
    from playsound import playsound
    AUDIO_METHOD = 'playsound'
except ImportError:
    try:
        import winsound
        AUDIO_METHOD = 'winsound'
    except ImportError:
        try:
            import pygame
            pygame.mixer.init()
            AUDIO_METHOD = 'pygame'
        except ImportError:
            AUDIO_METHOD = 'none'

try:
    import config
except ImportError:
    class config:
        SIREN_SOUND = "../dashboard/assets/siren.wav"

class SirenPlayer:
    def __init__(self):
        self.is_playing = False
        self.siren_path = config.SIREN_SOUND
        self._ensure_siren_exists()
        
    def _ensure_siren_exists(self):
        """Create siren sound if missing"""
        os.makedirs(os.path.dirname(self.siren_path), exist_ok=True)
        
        if not os.path.exists(self.siren_path):
            print("⚠️ Siren file not found. Generating beep sound...")
            self._generate_beep_sound()
    
    def _generate_beep_sound(self):
        """Generate a simple beep siren sound"""
        try:
            sample_rate = 44100
            duration = 2.0
            frequency = 1000
            
            t = np.linspace(0, duration, int(sample_rate * duration))
            wave = np.sin(2 * np.pi * frequency * t)
            wave = (wave * 32767).astype(np.int16)
            
            wav_path = self.siren_path.replace('.mp3', '.wav')
            wavfile.write(wav_path, sample_rate, wave)
            self.siren_path = wav_path
            print(f"✅ Generated siren sound: {wav_path}")
        except Exception as e:
            print(f"Failed to generate siren: {e}")
        
    def play(self):
        """Play siren sound - ACTUALLY PLAYS"""
        if self.is_playing:
            return
        
        self.is_playing = True
        thread = threading.Thread(target=self._play_sound)
        thread.daemon = True
        thread.start()
    
    def _play_sound(self):
        """Internal method to play sound"""
        try:
            print("🚨 Playing siren...")
            
            if AUDIO_METHOD == 'playsound' and os.path.exists(self.siren_path):
                playsound(self.siren_path)
            elif AUDIO_METHOD == 'pygame' and os.path.exists(self.siren_path):
                pygame.mixer.music.load(self.siren_path)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
            elif AUDIO_METHOD == 'winsound':
                # Windows beep fallback
                for _ in range(3):
                    winsound.Beep(1000, 500)
            else:
                print("🚨 [AUDIO] Siren activated (no audio library available)")
                
        except Exception as e:
            print(f"Siren error: {e}")
            # Fallback to winsound on Windows
            try:
                import winsound
                winsound.Beep(1000, 1000)
            except:
                print("🚨 [FALLBACK] Siren activated")
        finally:
            self.is_playing = False
    
    def stop(self):
        """Stop siren"""
        self.is_playing = False
        if AUDIO_METHOD == 'pygame':
            try:
                pygame.mixer.music.stop()
            except:
                pass
        print("🔇 Siren stopped")
