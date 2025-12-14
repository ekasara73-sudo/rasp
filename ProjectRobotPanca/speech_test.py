import whisper
import sounddevice as sd
import numpy as np

model = whisper.load_model("small")   # bisa small/tiny/base untuk Raspberry Pi

def record_audio(duration=5, fs=16000):
    print("Merekam suara...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    print("Rekaman selesai.")
    return np.squeeze(audio)

audio_data = record_audio()

# Simpan ke file WAV
import scipy.io.wavfile as wav
wav.write("record.wav", 16000, audio_data)

print("Sedang transcribe...")
result = model.transcribe("record.wav", language="id")

print("Hasil transkripsi:")
print(result["text"])
