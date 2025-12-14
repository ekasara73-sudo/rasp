import requests
import json

API_URL = "https://anakti.my.id/chatbot.php"

def kirim_ke_chatbot(pesan):
    try:
        payload = {"message": pesan}
        response = requests.post(API_URL, json=payload, timeout=15)
        data = response.json()

        # Ambil jawaban
        reply = data["choices"][0]["message"]["content"]
        return reply

    except Exception as e:
        return f"[ERROR] Tidak bisa menghubungi server: {str(e)}"
