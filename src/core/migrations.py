from src.core.db import get_conn


def create_schema():
    con = get_conn()

    # CLUSTERS TABLE
    con.execute("""
        CREATE TABLE IF NOT EXISTS clusters (
            cluster_id INTEGER PRIMARY KEY,
            label TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ADD COLUMN SAFELY (SQLite-friendly)
    try:
        con.execute("""
            ALTER TABLE videos ADD COLUMN cluster_id INTEGER
        """)
    except Exception:
        # already exists → ignore
        pass

    con.commit()
    print("[MIGRATION] schema ready")


if __name__ == "__main__":
    create_schema()
