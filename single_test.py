from src.ingest.youtube import fetch_transcript

data = fetch_transcript("gzMvthu63h8")

print("\n=== CLEAN ASR ===\n")
print(data["asr_hi"][:1000])

print("\nEMPTY?", data["asr_hi"] is None or len(data["asr_hi"]) == 0)
