from src.ingest.youtube import fetch_transcript
from src.processing.asr import normalize_asr
from src.analysis.script import detect_script
from src.analysis.sanskrit import classify_sanskrit
from src.analysis.register_max import analyse_register
from src.pipeline.filter import filter_sanskrit_corpus

data = fetch_transcript("gzMvthu63h8")

text = normalize_asr(data["asr_hi"])

print("\n=== TEXT ===\n", text[:300])

print("\nSCRIPT:", detect_script(text))

print("\nSANSKRIT:", classify_sanskrit(text))

print("\nREGISTER:", analyse_register(text))

print("\nFILTER DECISION:")
print(filter_sanskrit_corpus(text))
