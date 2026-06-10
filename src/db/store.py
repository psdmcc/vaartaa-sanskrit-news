import duckdb


def init_db(path="data/corpus.db"):
    con = duckdb.connect(path)

    con.execute("""
        CREATE TABLE IF NOT EXISTS corpus (
            video_id TEXT,
            title TEXT,
            url TEXT,
            transcript TEXT,
            register TEXT,
            classical_score DOUBLE,
            broadcast_score DOUBLE,
            hybrid_score DOUBLE
        )
    """)

    return con


def insert_rows(con, rows):
    con.executemany("""
        INSERT INTO corpus VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, rows)
