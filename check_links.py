import json, os
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
STATE = Path("links_seen.json")
headers = {"User-Agent": "Mozilla/5.0 (compatible; link-watch/1.0)"}

pages = [l.strip() for l in Path("links.txt").read_text().splitlines()
         if l.strip() and not l.startswith("#")]
first_run = not STATE.exists()
state = json.loads(STATE.read_text()) if not first_run else {}

def send(text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  data={"chat_id": CHAT, "text": text}, timeout=20)

for page in pages:
    try:
        r = requests.get(page, headers=headers, timeout=60)
        r.raise_for_status()
    except Exception as ex:
        print(f"Failed {page}: {ex}")
        continue
    soup = BeautifulSoup(r.text, "html.parser")
    links = {}
    for a in soup.find_all("a", href=True):
        href = urljoin(page, a["href"]).split("#")[0]
        if href.startswith("http"):
            links[href] = " ".join(a.get_text().split())[:100]
    known = set(state.get(page, []))
    new = [u for u in links if u not in known]
    if new and page in state and not first_run:
        for u in new[:10]:
            send(f"🔗 New link on {page}\n{links[u]}\n{u}")
        if len(new) > 10:
            send(f"...and {len(new) - 10} more new links on {page}")
    state[page] = sorted(known | set(links))

STATE.write_text(json.dumps(state, indent=1))
