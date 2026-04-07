import os
import sys
import time
import random
import requests
import pandas as pd
from PIL import Image
from io import BytesIO
import praw

# ================= INPUT HANDLING =================

SUBREDDITS_FILE = sys.argv[1]
OUTPUT_FOLDER = sys.argv[2]

if len(sys.argv) > 3:
    CONFIG_FILE = sys.argv[3]
else:
    CONFIG_FILE = None

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ================= REDDIT =================

reddit = praw.Reddit(
    client_id="TXGtGbNzrnt_rKPUn4RFXw",
    client_secret="WVXN_ugcEcG0grEGEy9TMFsQDRYWag",
    user_agent="script:v1"
)

# ================= IMGUR =================

IMGUR_CLIENT_ID = None

if CONFIG_FILE and os.path.exists(CONFIG_FILE):
    df = pd.read_excel(CONFIG_FILE)
    if "client_id" in df.columns:
        IMGUR_CLIENT_ID = df.iloc[0]["client_id"]

# ================= FUNCTIONS =================

def download_image(url):
    try:
        r = requests.get(url, timeout=10)
        return BytesIO(r.content)
    except:
        return None

def upload_imgur(path):
    if not IMGUR_CLIENT_ID:
        return None

    headers = {"Authorization": f"Client-ID {IMGUR_CLIENT_ID}"}

    with open(path, "rb") as f:
        res = requests.post(
            "https://api.imgur.com/3/upload",
            headers=headers,
            files={"image": f}
        )

    if res.status_code == 200:
        return res.json()["data"]["link"]
    return None

# ================= MAIN =================

results = []

with open(SUBREDDITS_FILE) as f:
    subs = [x.strip() for x in f if x.strip()]

for sub in subs:
    print("Processing:", sub)

    for post in reddit.subreddit(sub).top(limit=5):
        if not post.url.endswith((".jpg", ".png")):
            continue

        img = download_image(post.url)
        if not img:
            continue

        filename = f"{sub}_{int(time.time())}.jpg"
        path = os.path.join(OUTPUT_FOLDER, filename)

        Image.open(img).save(path)

        imgur_url = upload_imgur(path)

        results.append({
            "subreddit": sub,
            "title": post.title,
            "local": path,
            "imgur": imgur_url
        })

# save excel
pd.DataFrame(results).to_excel(os.path.join(OUTPUT_FOLDER, "data.xlsx"))

print("DONE")
