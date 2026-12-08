import json, requests
from datetime import datetime, timezone
from pathlib import Path
from feedgen.feed import FeedGenerator

API = "https://redshell.gg/api/events"
PAGE = "https://redshell.gg/events"
STATE = Path("seen.json")

seen = json.loads(STATE.read_text()) if STATE.exists() else {}
now = datetime.now(timezone.utc)

events = requests.get(API, headers={"User-Agent": "redshell-feed-bot"}, timeout=30).json()["events"]
for ev in events:
    if ev["id"] not in seen:
        seen[ev["id"]] = {**ev, "first_seen": now.isoformat()}

STATE.write_text(json.dumps(seen, indent=2))

fg = FeedGenerator()
fg.title("Redshell: New Events")
fg.link(href=PAGE, rel="alternate")
fg.description("Unofficial feed that adds an item whenever a new Redshell event is posted")

for ev in sorted(seen.values(), key=lambda e: e["first_seen"]):
    start = datetime.fromtimestamp(ev["startsAt"] / 1000, tz=timezone.utc)
    fe = fg.add_entry()
    fe.id(ev["id"])
    fe.guid(ev["id"], permalink=False)
    fe.title(f'New event: {ev["title"]}')
    fe.link(href=ev.get("link") or PAGE)
    fe.published(datetime.fromisoformat(ev["first_seen"]))
    fe.description(f'Starts {start:%a %b %d, %Y %H:%M UTC}\n\n{ev.get("description") or ""}'.strip())

fg.rss_file("feed.xml", pretty=True)