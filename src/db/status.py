import sqlite3

conn = sqlite3.connect("data/corpus.db")
cur = conn.cursor()

def is_done(video_id):
    cur.execute("SELECT status FROM videos WHERE video_id=?", (video_id,))
    row = cur.fetchone()
    return row is not None and row[0] == "done"
