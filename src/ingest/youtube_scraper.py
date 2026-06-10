from yt_dlp import YoutubeDL
import pandas as pd
import os

PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLxx0m3vtiqMYZTRHdh8dlpAlcnV4VuEkI"


def fetch_videos(limit=10):
    ydl = YoutubeDL({"extract_flat": True, "skip_download": True})
    info = ydl.extract_info(PLAYLIST_URL, download=False)

    return info["entries"][:limit]


def main():
    rows = []

    for v in fetch_videos():
        rows.append({
            "video_id": v.get("id"),
            "title": v.get("title"),
            "url": f"https://www.youtube.com/watch?v={v.get('id')}"
        })

    os.makedirs("data", exist_ok=True)

    df = pd.DataFrame(rows)
    df.to_csv("data/test_scrape.csv", index=False)

    print("DONE → data/test_scrape.csv created")


if __name__ == "__main__":
    main()
