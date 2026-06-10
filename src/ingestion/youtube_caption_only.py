import os
import shutil
import traceback
import requests
import yt_dlp

from src.core.db import get_conn

# ============================================================
# Helpers
# ============================================================


def has_devanagari(s: str) -> bool:
    return any("\u0900" <= c <= "\u097f" for c in s)


def looks_like_real_text(text: str) -> bool:
    letters = sum(c.isalnum() for c in text)
    return letters >= 100


# ============================================================
# Caption extraction (SAFE VERSION)
# ============================================================

import requests
import yt_dlp


def safe_get(url):
    try:
        return requests.get(
            url,
            timeout=(3, 5),  # (connect, read) HARD LIMITS
            headers={"User-Agent": "Mozilla/5.0"},
            allow_redirects=True,
        )
    except requests.exceptions.RequestException:
        return None


def fetch_captions(video_id):

    import time

    url = f"https://www.youtube.com/watch?v={video_id}"

    ydl_opts = {
        "cookiesfrombrowser": ("brave",),
        "skip_download": True,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 10,
        "retries": 1,
    }

    # -------------------------
    # STEP 1: yt-dlp extract
    # -------------------------
    start = time.time()

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False, process=False)
    except Exception as e:
        print(f"[CAPTION ERROR] {video_id}: {e}")
        return None

    if time.time() - start > 10:
        print(f"[SKIP] yt-dlp timeout: {video_id}")
        return None

    # -------------------------
    # STEP 2: subtitles
    # -------------------------
    subs = info.get("automatic_captions") or info.get("subtitles") or {}

    pieces = []

    start_time = time.time()

    # -------------------------
    # STEP 3: loop captions
    # -------------------------
    for lang, items in subs.items():
        if not items:
            continue

        for item in items:

            cap_url = item.get("url")
            if not cap_url:
                continue

            # safety timeout per video
            if time.time() - start_time > 20:
                print(f"[SKIP] caption timeout: {video_id}")
                return None

            r = safe_get(cap_url)
            if r is None or r.status_code != 200:
                continue

            ext = item.get("ext")

            try:
                if ext == "json3":
                    data = r.json()

                    for event in data.get("events", []):
                        segs = event.get("segs") or []
                        text = "".join(s.get("utf8", "") for s in segs).strip()

                        if text:
                            pieces.append(text)

                else:
                    if r.text:
                        pieces.append(r.text.strip())

            except Exception:
                continue

    # -------------------------
    # STEP 4: return result
    # -------------------------
    return " ".join(pieces).strip() if pieces else None


# ============================================================
# Audio download
# ============================================================


def download_audio(video_id):
    import tempfile

    tmpdir = tempfile.mkdtemp()

    url = f"https://www.youtube.com/watch?v={video_id}"

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(tmpdir, "audio.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    files = os.listdir(tmpdir)

    for f in files:
        if f.startswith("audio."):
            src = os.path.join(tmpdir, f)
            dst = os.path.join(tmpdir, "audio.mp3")

            if src != dst:
                shutil.move(src, dst)

            break

    return tmpdir


# ============================================================
# Whisper transcription
# ============================================================


def transcribe_audio(audio_dir):
    from faster_whisper import WhisperModel

    model = WhisperModel("base")

    audio_file = os.path.join(audio_dir, "audio.mp3")

    if not os.path.exists(audio_file):
        raise RuntimeError(f"missing audio: {audio_file}")

    segments, _ = model.transcribe(audio_file, beam_size=5)

    parts = []
    for seg in segments:
        if seg.text:
            parts.append(seg.text.strip())

    text = " ".join(parts).strip()

    if not text:
        raise RuntimeError("NO_TRANSCRIPT")

    return text


# ============================================================
# Process one video
# ============================================================


def process_video(video_id):
    try:
        print(f"[START] {video_id}")

        text = fetch_captions(video_id)

        if not text:
            print(f"[SKIP] {video_id} no captions")
            return

        # save to DB here....

    except Exception as e:
        print(f"[FAIL] {video_id}: {e}")
        return

    con = get_conn()
    audio_dir = None

    try:
        print(f"[START] {video_id}")

        # -------------------------
        # captions first
        # -------------------------
        result = fetch_captions(video_id)

        if isinstance(result, tuple):
            text, meta = result
        else:
            text = result
            print(f"[DEBUG] text length={len(text) if text else 0}")
        meta = {"language_mode": None, "source_mode": "caption_or_whisper_unknown"}

        # -------------------------
        # no captions found
        # -------------------------
        if not text:
            print(f"'NO CAPTIONS] {video_id}")

            con.execute(
                """
            UPDATE videos
            SET status = 'failed',
                last_error = 'NO_CAPTIONS'
            WHERE video_id = ?
            """,
                [video_id],
            )

        con.close()
        return

        # -------------------------
        # save to DB
        # -------------------------
        con.execute(
            """
            UPDATE videos
            SET transcript = ?,
                status = 'done',
                last_error = NULL
            WHERE video_id = ?
            """,
            (text, video_id),
        )

        con.commit()

        print(f"[DONE] {video_id}")

    except Exception as e:
        err = str(e)
        print(f"[FAIL] {video_id}: {err}")
        traceback.print_exc()

        con.execute(
            """
            UPDATE videos
            SET status='failed',
                retries=retries+1,
                last_error=?
            WHERE video_id=?
            """,
            (err[:250], video_id),
        )

        con.commit()

    finally:
        if audio_dir:
            shutil.rmtree(audio_dir, ignore_errors=True)
        con.close()


# ============================================================
# Batch runner
# ============================================================


def run_batch(limit=10):

    con = get_conn()

    rows = con.execute(
        """
        SELECT video_id
        FROM videos
        WHERE status='pending'
        LIMIT ?
        """,
        (limit,),
    ).fetchall()

    con.close()

    for (video_id,) in rows:
        process_video(video_id)


# ============================================================
# CLI
# ============================================================

if __name__ == "__main__":
    run_batch(50)
