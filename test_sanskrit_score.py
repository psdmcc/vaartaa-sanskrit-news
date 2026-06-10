from src.ingest.youtube import fetch_transcript

data = fetch_transcript("gzMvthu63h8")

text = data["asr_hi"]

targets = [
    "अस्ति",
    "भारत",
    "विश्व",
    "स्य",
    "म्",
    "च",
    "त्व",
]

for target in targets:
    print(f"{target}: {text.count(target)}")

total = sum(text.count(t) for t in targets)

print()
print("TOTAL SANSKRIT MARKERS:", total)
