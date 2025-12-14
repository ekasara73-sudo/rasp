import sounddevice as sd
import numpy as np
import whisper
import time
import wavio
import requests
import os
import sys

# ========== CONFIG ==========
HOTWORD = "halo lisa"      # hotword yang dicari (lowercase)
RECORD_SECONDS = 3         # durasi rekam untuk deteksi hotword (detik)
STT_SECONDS = 4            # durasi rekam untuk perintah setelah hotword
API_URL = "https://anakti.my.id/api/chatbot.php"
# DEVICE_ID = 14           # kamu bisa set None agar pilih default, atau set index yang valid
DEVICE_ID = None
# ===========================

def choose_device(device_id=None):
    devices = sd.query_devices()
    if device_id is not None:
        try:
            info = sd.query_devices(device_id)
            print(f"[System] Menggunakan device {device_id}: {info['name']}")
            return device_id, info
        except Exception as e:
            print(f"[Warn] Device id {device_id} tidak valid: {e}")

    # ambil default input device
    default_input = sd.default.device[0]  # (input, output)
    try:
        info = sd.query_devices(default_input)
        print(f"[System] Menggunakan default device {default_input}: {info['name']}")
        return default_input, info
    except Exception as e:
        print("[Error] Tidak bisa ambil default device:", e)
        # tampilkan daftar device singkat
        print("Daftar device:")
        for i, d in enumerate(devices):
            print(i, d['name'])
        sys.exit(1)

def safe_record(seconds, samplerate, device, filename):
    try:
        print(f"[System] Merekam {seconds} detik dengan device {device} @ {samplerate} Hz...")
        audio = sd.rec(int(seconds * samplerate), samplerate=int(samplerate), channels=1, dtype='int16', device=device)
        sd.wait()
        audio = np.squeeze(audio)
        wavio.write(filename, audio, samplerate, sampwidth=2)
        print("[System] Rekaman selesai. File:", filename)
        return True
    except Exception as e:
        print("[Error] Gagal rekam:", e)
        return False

def transcribe_file(model, filename):
    try:
        print("[System] Memproses suara...")
        result = model.transcribe(filename, language="id")
        text = result.get("text", "").lower().strip()
        print(f"[DEBUG] Whisper menangkap: '{text}'")
        return text
    except Exception as e:
        print("[Error] Transcribe gagal:", e)
        return ""

def kirim_ke_chatbot(prompt):
    try:
        r = requests.post(API_URL, json={"message": prompt}, timeout=15)
        j = r.json()
        # adaptasi: beberapa implementasi mengembalikan langsung .response, beberapa seperti OpenAI style
        if isinstance(j, dict):
            # jika format yang kamu punya: {"choices":[{"message":{"content":"..."}}]}
            if "choices" in j and isinstance(j["choices"], list):
                try:
                    return j["choices"][0]["message"]["content"]
                except:
                    pass
            if "response" in j:
                return j["response"]
            # fallback: stringify
            return str(j)
        return str(j)
    except Exception as e:
        print("[Error] Gagal kirim ke chatbot:", e)
        return "Maaf, terjadi gangguan saat menghubungi server."

def main():
    # pilih device
    dev_id, dev_info = choose_device(DEVICE_ID)
    default_sr = dev_info.get('default_samplerate', 48000)
    default_sr = int(default_sr)
    print(f"[System] device default_samplerate = {default_sr}")

    # load model whisper
    print("[System] Memuat model Whisper (small)...")
    model = whisper.load_model("small")
    print("[System] Sistem siap. Ucapkan:", repr(HOTWORD))

    while True:
        # rekam potongan untuk hotword
        ok = safe_record(RECORD_SECONDS, default_sr, dev_id, "hotword.wav")
        if not ok:
            time.sleep(1)
            continue

        text = transcribe_file(model, "hotword.wav")
        if HOTWORD in text:
            print("\n[System] ✔ Hotword terdeteksi!")
            print("[Lisa] Ya, ada apa?\n")

            ok = safe_record(STT_SECONDS, default_sr, dev_id, "command.wav")
            if not ok:
                print("[System] Gagal rekam perintah.")
                continue

            cmd = transcribe_file(model, "command.wav")
            if cmd == "":
                print("[System] Tidak menangkap perintah dengan jelas.")
                continue

            print(f"Kamu: {cmd}\n")
            print("[Lisa] Menghubungi server...")
            jawaban = kirim_ke_chatbot(cmd)
            print(f"[Lisa] {jawaban}\n")

            # optional: TTS dengan gTTS (jika ingin suara keluar)
            try:
                from gtts import gTTS
                import simpleaudio as sa
                tts = gTTS(text=jawaban, lang='id')
                tts.save("reply.mp3")
                # convert mp3 to wav via ffmpeg if simpleaudio needs wav; but simpleaudio can play wav only.
                # we will load mp3 via pydub if available; fallback: skip playback
                try:
                    # try using pydub to convert mp3->wav
                    from pydub import AudioSegment
                    AudioSegment.from_file("reply.mp3").export("reply.wav", format="wav")
                    wave_obj = sa.WaveObject.from_wave_file("reply.wav")
                    play = wave_obj.play()
                    play.wait_done()
                    os.remove("reply.wav")
                except Exception:
                    # try simple playback using system default (ffplay) if available
                    os.system("start /min reply.mp3")  # Windows: default assoc
                os.remove("reply.mp3")
            except Exception:
                pass

        else:
            print("[System] Tidak ada hotword, mendengarkan lagi...\n")

        time.sleep(0.3)


if __name__ == "__main__":
    main()
