import requests
import yt_dlp

url = "https://www.youtube.com/watch?v=gzMvthu63h8"

with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
    info = ydl.extract_info(url, download=False)

caption_url = info["automatic_captions"]["hi"][0]["url"]

print("Caption URL:")
print(caption_url)

print("\nDownloading...\n")

data = requests.get(caption_url, timeout=30).json()

print(type(data))
print(data.keys())

print("\nFIRST EVENT:\n")

print(data["events"][0])
