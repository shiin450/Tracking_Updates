import json, os
from pathlib import Path
import feedparser, requests

SEEN = Path("seen.json")
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]

feeds = [l.strip() for l in Path("feeds.txt").read_text().splitlines()
         if l.strip() and not l.startswith("#")]
kw_file = Path("keywords.txt")
keywords = [k.strip().lower() for k in kw_file.read_text().splitlines()
            if k.strip()] if kw_file.exists() else []

first_run = not SEEN.exists()
seen = json.loads(SEEN.read_text()) if not first_run else []
seen_set = set(seen)

def send(text):
    requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT, "text": text, "disable_web_page_preview": "false"},
        timeout=20,
    )

for url in feeds:
    try:
        feed = feedparser.parse(url)
        source = feed.feed.get("title", url)
        for e in feed.entries:
            uid = e.get("id") or e.get("link")
            if not uid or uid in seen_set:
                continue
            seen_set.add(uid)
            seen.append(uid)
            if first_run:
                continue  # first run only records items, no flood
            text = f"{e.get('title', '')} {e.get('summary', '')}".lower()
            if keywords and not any(k in text for k in keywords):
                continue
            send(f"📰 {source}\n{e.get('title', '')}\n{e.get('link', '')}")
    except Exception as ex:
        print(f"Failed {url}: {ex}")

SEEN.write_text(json.dumps(seen[-5000:]))
