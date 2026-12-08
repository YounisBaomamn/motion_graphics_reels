import requests

url = "https://api.elevenlabs.io/v1/text-to-speech/o2VTdHgIhw3GJ3Kn3rKY/with-timestamps"
headers = {
    "Accept": "application/json",
    "Content-Type": "application/json",
    "xi-api-key": "sk_24897a046b75c04e4722223150d06e7a4a65ae4b8a10a9dc"
}
payload = {
    "text": "سابقاً كنا نشارك البيانات.",
    "previous_text": "في أودو عشرين وإطار OWL 3.",
    "model_id": "eleven_multilingual_v2"
}
r = requests.post(url, headers=headers, json=payload)
print("Status:", r.status_code)
if r.status_code == 200:
    print("previous_text is SUPPORTED!")
else:
    print("Error:", r.text)
