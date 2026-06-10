from src.core.db import init_db, save_embedding
from src.analysis.embeddings import embed_text


def run():
    con = init_db()

    rows = con.execute("""
        SELECT video_id, text
        FROM transcripts
    """).fetchall()

    for vid, text in rows:

        if not text:
            continue

        vec = embed_text(text)

        if vec is None:
            continue

        save_embedding(con, vid, vec)

        print(f"[EMBEDDED] {vid}")


if __name__ == "__main__":
    run()
