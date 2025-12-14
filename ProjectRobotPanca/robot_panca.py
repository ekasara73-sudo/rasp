import speech_recognition as sr
import whisper
import time

HOTWORD = "robot panca"

class PancaRobot:
    def __init__(self):
        print("[System] Memuat model Whisper (small)...")
        self.model = whisper.load_model("small")  # bisa diganti tiny untuk cepat
        self.r = sr.Recognizer()

    def listen_and_transcribe(self):
        with sr.Microphone() as source:
            print("[System] Merekam...")
            audio = self.r.record(source, duration=2)
            print("[System] Rekaman selesai.")

        with open("record.wav", "wb") as f:
            f.write(audio.get_wav_data())

        print("[System] Memproses suara...")
        result = self.model.transcribe("record.wav", language="id")
        text = result["text"].lower().strip()

        return text

    def check_hotword(self, text):
        return HOTWORD in text

    def run_command(self, text):
        if "maju" in text:
            print("[Robot] Bergerak maju.")
        elif "mundur" in text:
            print("[Robot] Mundur.")
        elif "kiri" in text:
            print("[Robot] Belok kiri.")
        elif "kanan" in text:
            print("[Robot] Belok kanan.")
        elif "stop" in text:
            print("[Robot] Berhenti.")
        else:
            print("[Robot] Perintah tidak dikenal.")
