"""
RuralGuard AI - Voice Output
Text-to-speech in Tamil and English - ACTUALLY SPEAKS
"""
import threading
import os
import tempfile

# Try gTTS first (best for Tamil)
VOICE_METHOD = None
try:
    from gtts import gTTS
    VOICE_METHOD = 'gtts'
except ImportError:
    try:
        import pyttsx3
        VOICE_METHOD = 'pyttsx3'
    except ImportError:
        VOICE_METHOD = 'none'

# Audio playback
try:
    from playsound import playsound
    AUDIO_AVAILABLE = True
except ImportError:
    try:
        import pygame
        pygame.mixer.init()
        AUDIO_AVAILABLE = 'pygame'
    except ImportError:
        AUDIO_AVAILABLE = False

class VoiceOutput:
    def __init__(self):
        self.engine = None
        if VOICE_METHOD == 'pyttsx3':
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', 150)
            except Exception as e:
                print(f"Voice engine init error: {e}")
        
        self.messages = {
            'english': {
                'elephant': "Warning! Elephant detected near your farm. Please stay alert and safe.",
                'wild_boar': "Alert! Wild boar detected. Keep your distance.",
                'deer': "Attention! Deer spotted near farm boundary.",
                'bear': "Danger! Bear detected. Take immediate precautions.",
                'tiger': "Critical alert! Tiger detected. Stay indoors immediately.",
                'default': "Warning! Wild animal detected near your farm. Please stay alert."
            },
            'tamil': {
                'elephant': "எச்சரிக்கை! யானை கண்டறியப்பட்டது. தயவுசெய்து பாதுகாப்பாக இருங்கள்.",
                'wild_boar': "எச்சரிக்கை! காட்டுப்பன்றி கண்டறியப்பட்டது. தூரத்தில் இருங்கள்.",
                'deer': "கவனம்! மான் கண்டறியப்பட்டது.",
                'bear': "ஆபத்து! கரடி கண்டறியப்பட்டது. உடனடியாக பாதுகாப்பு நடவடிக்கை எடுங்கள்.",
                'tiger': "மிக முக்கிய எச்சரிக்கை! புலி கண்டறியப்பட்டது. உடனடியாக வீட்டுக்குள் செல்லுங்கள்.",
                'default': "எச்சரிக்கை! காட்டுயிரினம் கண்டறியப்பட்டது. தயவுசெய்து கவனமாக இருங்கள்."
            }
        }
    
    def speak(self, animal_type: str, language: str = 'english'):
        """Speak alert message - ACTUALLY SPEAKS"""
        message = self.messages.get(language, self.messages['english']).get(
            animal_type, 
            self.messages[language]['default']
        )
        
        print(f"🔊 Voice Output ({language}): {message}")
        
        thread = threading.Thread(target=self._speak_async, args=(message, language))
        thread.daemon = True
        thread.start()
    
    def _speak_async(self, message: str, language: str):
        """Speak in background thread"""
        try:
            if VOICE_METHOD == 'gtts':
                # Use gTTS (best for Tamil)
                lang_code = 'ta' if language == 'tamil' else 'en'
                tts = gTTS(text=message, lang=lang_code, slow=False)
                
                # Save to temp file
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                temp_file.close()
                tts.save(temp_file.name)
                
                # Play audio
                if AUDIO_AVAILABLE == True:
                    playsound(temp_file.name)
                elif AUDIO_AVAILABLE == 'pygame':
                    pygame.mixer.music.load(temp_file.name)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.Clock().tick(10)
                
                # Cleanup
                try:
                    os.unlink(temp_file.name)
                except:
                    pass
                    
            elif VOICE_METHOD == 'pyttsx3' and self.engine:
                # Fallback to pyttsx3 (offline)
                self.engine.say(message)
                self.engine.runAndWait()
            else:
                print(f"   [Voice: {message}]")
                
        except Exception as e:
            print(f"Voice output error: {e}")
            print(f"   [Voice fallback: {message}]")
