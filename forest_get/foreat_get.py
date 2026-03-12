import os
import requests
from datetime import datetime, timedelta, timezone

token = os.environ["FOREST_REMEMBER_TOKEN"].strip()

from_dt = datetime.now(timezone.utc) - timedelta(days=7)
from_date = from_dt.isoformat(timespec="milliseconds").replace("+00:00", "Z")

url = f"https://forest-china.upwardsware.com/api/v1/plants?from_date={from_date}"

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://www.forestapp.cc/",
}

cookies = {
    "remember_token": token,
}

resp = requests.get(url, headers=headers, cookies=cookies, timeout=30)
resp.raise_for_status()
plants = resp.json()

yesterday = (datetime.now() - timedelta(days=1)).date()
total_minutes = 0

def parse_dt(v):
    if not v:
        return None
    return datetime.fromisoformat(str(v).replace("Z", "+00:00"))

print("昨日明细：")
for p in plants:
    start_dt = parse_dt(p.get("start_time"))
    end_dt = parse_dt(p.get("end_time"))
    if not start_dt or not end_dt:
        continue

    local_start = start_dt.astimezone()
    local_end = end_dt.astimezone()

    if local_start.date() != yesterday:
        continue

    minutes = round((end_dt - start_dt).total_seconds() / 60)
    total_minutes += minutes

    print(
        f"- {local_start.strftime('%H:%M:%S')} ~ {local_end.strftime('%H:%M:%S')} "
        f"| {minutes} 分钟 | tag={p.get('tag')} | mode={p.get('mode')}"
    )

print(f"\n昨日总时长: {total_minutes} 分钟")