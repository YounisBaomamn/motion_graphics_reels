import requests

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
headers = {
    "Accept": "audio/mpeg",
    "Content-Type": "application/json",
    "xi-api-key": API_KEY
}
payload = {
    "text": "في أودو عشرين، وإطار OWL 3.. أودو حذفت رسمياً أهم ميزة كان يعتمد عليها المطورين، وهي this.env.",
    "model_id": "eleven_multilingual_v2",
    "voice_settings": {
        "stability": 0.65,
        "similarity_boost": 0.88,
        "style": 0.0,
        "speed": 0.86,
        "use_speaker_boost": True
    }
}

resp = requests.post(url, json=payload, headers=headers)
print("Speed 0.86 check status:", resp.status_code)
if resp.status_code == 200:
    print("Success! Speed parameter is supported.")
else:
    print(resp.text)
