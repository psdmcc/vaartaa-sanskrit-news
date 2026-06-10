import requests

import re


def transcript_quality(text):
    if not text:
        return 0.0

    deva = len(re.findall(r'[\u0900-\u097F]', text))
    total = len(text)

    return deva / total if total else 0

import yt_dlp


def fetch_transcript(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"

    ydl_opts = {
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "quiet": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        captions = info.get("automatic_captions", {})

        if not captions:
            return {
                "video_id": video_id,
                "asr_hi": "",
                "mt_en": None,
                "mt_sa": None,
                "source_meta": {
                    "asr_source": "yt-dlp",
                },
            }

        # Prefer Hindi automatic captions
        hi_tracks = captions.get("hi")

        if not hi_tracks:
            return {
                "video_id": video_id,
                "asr_hi": "",
                "mt_en": None,
                "mt_sa": None,
                "source_meta": {
                    "asr_source": "yt-dlp",
                },
            }

        # Locate json3 caption track
        json3_url = None

        for track in hi_tracks:
            if track.get("ext") == "json3":
                json3_url = track.get("url")
                break

        if not json3_url:
            return {
                "video_id": video_id,
                "asr_hi": "",
                "mt_en": None,
                "mt_sa": None,
                "source_meta": {
                    "asr_source": "yt-dlp",
                },
            }

        response = requests.get(json3_url, timeout=30)
        response.raise_for_status()

        data = response.json()

        transcript_parts = []

        for event in data.get("events", []):
            for seg in event.get("segs", []):
                transcript_parts.append(seg.get("utf8", ""))

        transcript = "".join(transcript_parts)

        # normalize whitespace
        transcript = " ".join(transcript.split())

        return {
            "video_id": video_id,
            "asr_hi": transcript,
            "mt_en": None,
            "mt_sa": None,
            "source_meta": {
                "asr_source": "yt-dlp-json3",
            },
        }

    except Exception as e:
        print(f"[YT FAIL] {video_id}: {e}")
        return None
