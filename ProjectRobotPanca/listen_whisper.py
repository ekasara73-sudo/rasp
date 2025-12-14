import sounddevice as sd
import numpy as np
import wavio
import whisper
import time

SAMPLE_RATE = 48000     # sample rate yang sudah terbukti didukung
DURATION = 3            # lama rekaman
DEVICE_ID = 14          # dari hasil cek_audio_device.py (external mic)

print("[System] Memuat model Whisper...")
model = whisper.load_model("small")

print("\n=== Sistem siap ===")
print("Ucapkan sesuatu, lalu tunggu hasilnya...\n")

while True:
    print("[System] Merekam 3 detik...")
    audio = sd.rec(int(DURATION * SAMPLE_RATE),
                   samplerate=SAMPLE_RATE,
                   channels=1,
                   device=DEVICE_ID)
    sd.wait()

    wavio.write("test_record.wav", audio, SAMPLE_RATE, sampwidth=2)
    print("[System] Rekaman selesai. Memproses...\n")

    result = model.transcribe("test_record.wav", language="id")

    text = result["text"].strip()

    print("Kamu:", text if text != "" else "(tidak terdeteksi suara)")
    print()
    time.sleep(1)
