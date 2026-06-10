import json
import subprocess
import time

from src.core.db import get_conn


def get_playlist_ids(url):
    result = subprocess.run(
        ["yt-dlp", "--flat-playlist", "-J", url],
        capture_output=True,
        text=True
    )

    data = json.loads(result.stdout)
    return [e["id"] for e in data["entries"]]


def save_video_id(video_id):
    con = get_conn()
    con.execute("""
        INSERT OR IGNORE INTO videos (video_id, status)
        VALUES (?, 'pending')
    """, (video_id,))


def run():
    url = "https://www.youtube.com/playlist?list=PLxx0m3vtiqMYZTRHdh8dlpAlcnV4VuEkI"

    ids = get_playlist_ids(url)
    print(f"Found {len(ids)} videos")

    for vid in ids:
        save_video_id(vid)
        print("[ADDED]", vid)

        time.sleep(0.2)


if __name__ == "__main__":
    run()
