import sounddevice as sd
from scipy.io.wavfile import write
import whisper

model = whisper.load_model("base")

def dengarkan():
    print("Merekam suara (2 detik)...")
    fs = 44100
    duration = 2
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()
    write("record.wav", fs, recording)

    print("Sedang transcribe...")
    result = model.transcribe("record.wav", language="id")
    return result["text"]
