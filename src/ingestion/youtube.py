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

        subs = info.get("automatic_captions") or info.get("subtitles") or {}

        for lang in subs.keys():

            if lang not in subs:
                continue

            track = None

            for item in subs[lang]:
                if item.get("ext") in ["json3", "vtt", "srv1", "srv3"]:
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

                text = "".join(seg.get("utf8", "") for seg in segs).strip()

                if text:
                    pieces.append(text)

            transcript = " ".join(pieces).strip()

            if transcript and looks_like_real_text(transcript):
                return transcript

        return None

    except Exception as e:
        print(f"[CAPTION ERROR] {video_id}: {e}")
        return None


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
        # whisper fallback
        # -------------------------
        if not text or not text.strip():

            print(f"[WHISPER] fallback | video={video_id}")

            audio_dir = download_audio(video_id)
            text = transcribe_audio(audio_dir)

            if not has_devanagari(text):
                print(f"[WHISPER DROP] {video_id}")
                raise RuntimeError("WHISPER_NON_DEVANAGARI")

            meta = {"language_mode": None, "source_mode": "whisper"}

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
