import sounddevice as sd

device_id = 14  # ganti dengan id mic kamu
test_rates = [8000, 16000, 22050, 32000, 44100, 48000]

print(f"Menguji sample rate untuk device {device_id}...\n")

for rate in test_rates:
    try:
        sd.check_input_settings(device=device_id, samplerate=rate)
        print(f"[OK]  Sample rate {rate} Hz didukung")
    except Exception as e:
        print(f"[GAGAL] Sample rate {rate} Hz tidak didukung — {e}")
