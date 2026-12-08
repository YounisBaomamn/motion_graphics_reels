import wave
from pathlib import Path

p1 = Path(r"C:\Users\Younis\.gemini\antigravity\scratch\voice_profiles\younis\younis_sample_1.wav")
p2 = Path(r"C:\Users\Younis\.gemini\antigravity\scratch\voice_profiles\younis\younis_sample_2.wav")

with wave.open(str(p1), 'rb') as w1:
    print('Sample 1:', w1.getnchannels(), 'channels', w1.getframerate(), 'Hz', w1.getnframes()/w1.getframerate(), 's')

with wave.open(str(p2), 'rb') as w2:
    print('Sample 2:', w2.getnchannels(), 'channels', w2.getframerate(), 'Hz', w2.getnframes()/w2.getframerate(), 's')
