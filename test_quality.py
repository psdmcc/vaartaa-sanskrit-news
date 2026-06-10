from src.ingest.youtube import fetch_transcript

video_id = "gzMvthu63h8"

data = fetch_transcript(video_id)

text = data["asr_hi"]

tokens = text.split()

print()
print("CHARS:", len(text))
print("TOKENS:", len(tokens))
print()

print("FIRST 100 TOKENS:")
print(" ".join(tokens[:100]))
print()

devanagari = sum(
    1 for c in text
    if "\u0900" <= c <= "\u097f"
)

ratio = devanagari / max(len(text), 1)

print("DEVANAGARI RATIO:", round(ratio, 3))
