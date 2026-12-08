import requests

API_KEY = "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
VOICE_ID = "o2VTdHgIhw3GJ3Kn3rKY"

url = f"https://api.elevenlabs.io/v1/voices/{VOICE_ID}"
headers = {"xi-api-key": API_KEY}
resp = requests.get(url, headers=headers)
print("Voice check status:", resp.status_code)
if resp.status_code == 200:
    data = resp.json()
    print("Voice Name:", data.get("name"))
    print("Category:", data.get("category"))
else:
    print("Error:", resp.text)
