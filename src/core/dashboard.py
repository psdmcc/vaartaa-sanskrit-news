import time
import os

from src.core.metrics import get_stats


def clear():
    os.system("clear")


def render():
    stats = get_stats()

    clear()

    print("=" * 60)
    print("📊 SANSKRIT VAARTA CORPUS — LIVE DASHBOARD")
    print("=" * 60)

    # -------------------
    # STATUS COUNTS
    # -------------------
    print("\n📌 STATUS SUMMARY:")
    for status, count in stats["status_counts"]:
        print(f"  {status:<10} {count}")

    # -------------------
    # RECENT SUCCESS
    # -------------------
    print("\n✅ RECENT DONE:")
    for vid, in stats["recent_done"]:
        print(f"  + {vid}")

    # -------------------
    # FAILURES
    # -------------------
    print("\n❌ FAILURES (sample):")
    for vid, err, retries in stats["failed_samples"]:
        print(f"  - {vid} | {err} | retries={retries}")

    # -------------------
    # CLUSTERS
    # -------------------
    print("\n🧠 CLUSTERS:")
    if stats["cluster_stats"]:
        for cid, count in stats["cluster_stats"]:
            print(f"  cluster {cid}: {count}")
    else:
        print("  (not ready yet)")

    print("\n" + "=" * 60)


def run(interval=2):
    while True:
        render()
        time.sleep(interval)


if __name__ == "__main__":
    run()
