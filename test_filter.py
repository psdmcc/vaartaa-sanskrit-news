from src.ingest.youtube import fetch_transcript
from src.analysis.script import detect_script
from src.analysis.register_max import analyse_register
from src.pipeline.filter import is_sanskrit_candidate

video_id = "gzMvthu63h8"

data = fetch_transcript("gzMvthu63h8")

if not data:
    print("INGEST FAILED")
    exit(1)

text = data.get("asr_hi", "")

script = detect_script(text)
register = analyse_register(text)

print("\nSCRIPT:", script)
print("REGISTER:", register["label"])
print("PASS FILTER:", is_sanskrit_candidate(script, register))
