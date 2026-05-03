import speech_recognition as sr
import requests
import os
import config

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

def listen_stt():
    """Listens from current mic input and converts speech to text using local SpeechRecognition offline engine or remote"""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Adjusting for ambient noise...")
        r.adjust_for_ambient_noise(source, duration=1)
        print("Listening...")
        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=15)
            # You can adapt the STT here. By default, using local Sphinx or Whisper if configured.
            # Here we default to Sphinx which is part of SpeechRecognition, meaning fully local.
            print("Processing audio...")
            recognize_sphinx = getattr(r, "recognize_sphinx", None)
            if not callable(recognize_sphinx):
                print("Local Sphinx recognizer is unavailable in this SpeechRecognition build.")
                return ""

            try:
                text = recognize_sphinx(audio)
            except Exception as stt_error:
                print(f"Sphinx STT failed: {stt_error}. Install pocketsphinx for offline STT.")
                return ""
            print(f"Heard: {text}")
            return text
        except sr.WaitTimeoutError:
            print("Timeout while listening.")
            return ""
        except sr.UnknownValueError:
            print("Could not understand audio")
            return ""
        except Exception as e:
            print(f"Error during STT: {str(e)}")
            return ""
            
def speak_tts(text):
    """Sends text to Voicebox API or other local Voice generator API."""
    if not text: return
    
    # Store audio temporary files strictly within our workspace
    temp_audio_path = os.path.join(config.TEMP_DIR, "output.wav")
    
    try:
        # Example POST request for Voicebox or similar local TTS Engine
        # Set up a generic request; customize the payload as required by Voicebox
        response = requests.post(config.VOICEBOX_URL, json={"text": text, "voice": "en-us"}, timeout=10)
        
        if response.status_code == 200:
            # Assuming Voicebox returns raw WAV data
            with open(temp_audio_path, 'wb') as f:
                f.write(response.content)
            
            # Play using a local library. Note: in Windows we can use os.system for a simple wav play, 
            # or `pydub`/`playsound` if installed
            import winsound
            winsound.PlaySound(temp_audio_path, winsound.SND_FILENAME)
        else:
            print(f"TTS API Error: {response.status_code}")
    except Exception as e:
            print(f"TTS Failure: {str(e)}")

    # Local fallback: use Windows offline TTS if Voicebox is unavailable
    try:
        if pyttsx3 is not None:
            engine = pyttsx3.init()
            engine.setProperty('rate', 185)
            engine.say(text)
            engine.runAndWait()
            return
    except Exception as fallback_error:
        print(f"Fallback TTS Failure: {fallback_error}")

    print(f"Speech output fallback (text only): {text}")

    # Cleanup temp
    if os.path.exists(temp_audio_path):
        os.remove(temp_audio_path)
