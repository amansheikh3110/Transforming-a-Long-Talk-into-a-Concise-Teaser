import whisper
import os

model = whisper.load_model("small")

input_file = "Quantum Information Panpsychism Explained ｜ Federico Faggin.mp4"

print("Transcribing video...")

result = model.transcribe(input_file)

with open("Transcription.txt", "w", encoding="utf-8") as f:
    f.write(result["text"])

with open("Transcription_detailed.txt", "w", encoding="utf-8") as f:
    for segment in result["segments"]:
        start = round(segment["start"], 2)
        end = round(segment["end"], 2)
        text = segment["text"].strip()
        f.write(f"[{start} - {end}] {text}\n")

print("Transcription completed!")
os.system("start Transcription.txt")
