from pathlib import Path
from src.ingest.youtube import fetch_transcript

# You can later replace this with playlist scraping or CSV loading
VIDEOS = [
    "gzMvthu63h8",
]

OUTDIR = Path("data/transcripts")
OUTDIR.mkdir(parents=True, exist_ok=True)


def run(video_ids):
    for vid in video_ids:
        try:
            data = fetch_transcript(vid)

            if not data:
                print("FAIL", vid)
                continue

            # same as your working test_batch.py
            text = data["asr_hi"]

            outpath = OUTDIR / f"{vid}.txt"
            outpath.write_text(text, encoding="utf-8")

            print("saved", vid, "tokens=", len(text.split()))

        except Exception as e:
            print("ERROR", vid, e)


if __name__ == "__main__":
    run(VIDEOS)
