import sqlite3
import pandas as pd

conn = sqlite3.connect("data/corpus.db")

df = pd.read_sql_query("SELECT * FROM videos WHERE status='done'", conn)

df["register"] = df.apply(lambda r: (
    "classical" if (r["devanagari_ratio"] or 0) > 0.8 else
    "broadcast" if (r["devanagari_ratio"] or 0) > 0.5 else
    "hybrid"
), axis=1)

print(df.groupby("register")["views"].mean())
