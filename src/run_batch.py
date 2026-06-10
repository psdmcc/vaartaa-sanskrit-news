from ingest.playlist import get_playlist_video_urls
from ingest.metadata import get_metadata
from ingest.transcripts import get_transcript
from processing.cleaning import clean_text
from processing.features import extract_features

from db.save import save, init_db
from db.status import is_done
from db.log import log_error

PLAYLIST = "YOUR_PLAYLIST_URL"

init_db()

urls = get_playlist_video_urls(PLAYLIST)

for url in urls:

    try:
        meta = get_metadata(url)
        vid = meta["video_id"]

        # SKIP if already processed
        if is_done(vid):
            continue

        transcript = get_transcript(vid)
        cleaned = clean_text(transcript)
        feats = extract_features(cleaned)

        row = {
            **meta,
            "transcript": transcript,
            "cleaned": cleaned,
            **feats,
            "status": "done"
        }

        save(row)

    except Exception as e:
        log_error(vid, e)
        save({
            **meta,
            "transcript": None,
            "cleaned": None,
            "token_count": None,
            "avg_token_length": None,
            "devanagari_ratio": None,
            "compound_proxy": None,
            "status": "error"
        })
