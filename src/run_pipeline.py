import threading
import time
from queue import Queue

from src.core.db import init_db, fetch_pending
from src.core.worker import process_video


NUM_WORKERS = 3


def worker(queue, con):
    while True:
        vid = queue.get()
        if vid is None:
            break

        process_video(con, vid[0])
        queue.task_done()


def main():
    con = init_db()

    pending = fetch_pending(con)

    queue = Queue()

    for v in pending:
        queue.put(v)

    threads = []

    for _ in range(NUM_WORKERS):
        t = threading.Thread(target=worker, args=(queue, con))
        t.start()
        threads.append(t)

    for _ in range(NUM_WORKERS):
        queue.put(None)

    for t in threads:
        t.join()

    print("DONE")


if __name__ == "__main__":
    main()
