import whisper
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import pyttsx3
import tempfile


class VoiceEngine:
    def __init__(self, enabled=True):
        self.enabled = enabled

        if self.enabled:
            print("[Voice] Loading Whisper model...")
            self.model = whisper.load_model("base")

            print("[Voice] Initializing TTS...")
            self.tts = pyttsx3.init()
            self.tts.setProperty('rate', 170)

    def listen(self, duration=5, samplerate=16000):
        if not self.enabled:
            return None

        print("\n🎤 Listening...")

        audio = sd.rec(
            int(duration * samplerate),
            samplerate=samplerate,
            channels=1,
            dtype='int16'
        )
        sd.wait()

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            wav.write(f.name, samplerate, audio)

            result = self.model.transcribe(f.name)

        text = result["text"].strip()

        print(f"🧠 Heard: {text}")
        return text

    def speak(self, text: str):
        if not self.enabled:
            return

        try:
            self.tts.say(text)
            self.tts.runAndWait()
        except Exception as e:
            print(f"[Voice Error]: {e}")