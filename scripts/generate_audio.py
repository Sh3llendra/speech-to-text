from gtts import gTTS
import os

text = "This is a sample audio file for testing speech to text."
language = 'en'

speech = gTTS(text=text, lang=language, slow=False)
speech.save("sample.mp3")

print("Audio file 'sample.mp3' generated successfully.")
