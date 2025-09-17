import speech_recognition as sr
from pydub import AudioSegment
import os

video = AudioSegment.from_file("Quantum Information Panpsychism Explained ｜ Federico Faggin.mp4", format="mp4")
audio = video.set_channels(1).set_frame_rate(16000).set_sample_width(2)
audio.export("audio.wav", format="wav")

r = sr.Recognizer()
transcript = ""

with sr.AudioFile("audio.wav") as source:
    duration = int(source.DURATION)  
    print(f"Audio duration: {duration} seconds")

    chunk_size = 30
    for i in range(0, duration, chunk_size):
        print(f"Transcribing {i}-{i+chunk_size} sec...")
        audio_data = r.record(source, duration=chunk_size)
        try:
            text = r.recognize_google(audio_data, language="en-US")
            transcript += f"{i//60:02d}:{i%60:02d} - {text}\n"
            
        except sr.UnknownValueError:
            transcript += f"{i//60:02d}:{i%60:02d} - [Unintelligible]\n"
            
        except sr.RequestError as e:
            print(f"API request failed: {e}")
            break


file_name = "Transcription.txt"
with open(file_name, "w", encoding="utf-8") as f:
    f.write(transcript)

print("Transcription completed!")
os.system(f"start {file_name}")