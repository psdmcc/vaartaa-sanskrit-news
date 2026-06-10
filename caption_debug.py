# Caption extraction
# ============================================================

def fetch_captions(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        subs = (
            info.get("automatic_captions")
            or info.get("subtitles")
            or {}
        )

        # Sanskrit first
        # then Hindi
        # then English
        for lang in ["sa", "hi", "en"]:

            if lang not in subs:
                continue

            track = None

            for item in subs[lang]:
                if item.get("ext") == "json3":
                    track = item
                    break

            if not track:
                continue

            r = requests.get(track["url"], timeout=30)

            if r.status_code != 200:
                continue

            try:
                data = r.json()
            except Exception:
                continue

            pieces = []

            for event in data.get("events", []):

                segs = event.get("segs")

                if not segs:
                    continue

                text = "".join(
                    seg.get("utf8", "")
                    for seg in segs
                )

                text = text.strip()

                if text:
                    pieces.append(text)

            transcript = " ".join(pieces).strip()

            if transcript:
                print(f"[CAPTIONS] {video_id}")
                return transcript

        return None

    except Exception as e:
        print(f"[CAPTION ERROR] {video_id}: {e}")
        return None
