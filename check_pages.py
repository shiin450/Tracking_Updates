import hashlib, json, os
from pathlib import Path
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
STATE = Path("page_hashes.json")

pages = [l.strip() for l in Path("pages.txt").read_text().splitlines()
         if l.strip() and not l.startswith("#")]
first_run = not STATE.exists()
state = json.loads(STATE.read_text()) if not first_run else {}
headers = {"User-Agent": "Mozilla/5.0 (compatible; page-watch/1.0)"}

def send(text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  data={"chat_id": CHAT, "text": text}, timeout=20)

for url in pages:
    try:
        r = requests.get(url, headers=headers, timeout=60)
        r.raise_for_status()
        digest = hashlib.sha256(r.content).hexdigest()
    except Exception as ex:
        print(f"Failed {url}: {ex}")
        continue
    old = state.get(url)
    if old != digest:
        state[url] = digest
        if old is not None and not first_run:
            send(f"🔔 Page changed:\n{url}")

STATE.write_text(json.dumps(state, indent=1))
