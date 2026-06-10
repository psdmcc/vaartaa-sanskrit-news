import os
from datetime import datetime

os.makedirs("data/logs", exist_ok=True)

def log_error(video_id, error):
    with open("data/logs/errors.txt", "a") as f:
        f.write(f"{datetime.now()} | {video_id} | {str(error)}\n")
