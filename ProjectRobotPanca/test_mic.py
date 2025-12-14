import sounddevice as sd
import numpy as np
import whisper
import wavio

DURATION = 3
SAMPLE_RATE = 48000      # WAJIB 48000
DEVICE_ID = 14           # Sesuai hasil cek kamu

print(f"[System] Merekam {DURATION} detik dengan device {DEVICE_ID}...")

try:
    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        device=DEVICE_ID
    )
    sd.wait()
except Exception as e:
    print("Error saat merekam:", e)
    exit()

wavio.write("test_record.wav", audio, SAMPLE_RATE, sampwidth=2)
print("[System] Rekaman selesai.\n[System] File tersimpan: test_record.wav")

print("[System] Memproses dengan Whisper...")

model = whisper.load_model("small")
result = model.transcribe("test_record.wav", language="id")

print("\n===== HASIL MICROPHONE TEST =====")
print(result["text"])
print("=================================\n")
