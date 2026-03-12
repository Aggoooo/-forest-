import os
import requests
from datetime import datetime, timedelta, timezone

token = os.environ["FOREST_REMEMBER_TOKEN"].strip()

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
    "Referer": "https://www.forestapp.cc/",
}

cookies = {
    "remember_token": token,
}

def parse_dt(v):
    if not v:
        return None
    return datetime.fromisoformat(str(v).replace("Z", "+00:00"))

now_local = datetime.now().astimezone()

# 本周周一 00:00:00
this_week_start = (now_local - timedelta(days=now_local.weekday())).replace(
    hour=0, minute=0, second=0, microsecond=0
)

# 上周周一
last_week_start = this_week_start - timedelta(days=7)

# 下周周一（作为本周结束边界）
next_week_start = this_week_start + timedelta(days=7)

# 接口查询起点：取上周开始，转成 UTC
from_date = last_week_start.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

url = f"https://forest-china.upwardsware.com/api/v1/plants?from_date={from_date}"

resp = requests.get(url, headers=headers, cookies=cookies, timeout=30)
resp.raise_for_status()
plants = resp.json()

this_week_minutes = 0
last_week_minutes = 0

print("记录数:", len(plants))
print(f"本周区间: {this_week_start.strftime('%Y-%m-%d %H:%M:%S')} ~ {next_week_start.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"上周区间: {last_week_start.strftime('%Y-%m-%d %H:%M:%S')} ~ {this_week_start.strftime('%Y-%m-%d %H:%M:%S')}")
print("\n两周内明细：")

for p in plants:
    start_dt = parse_dt(p.get("start_time"))
    end_dt = parse_dt(p.get("end_time"))

    if not start_dt or not end_dt:
        continue

    local_start = start_dt.astimezone()
    local_end = end_dt.astimezone()

    minutes = round((end_dt - start_dt).total_seconds() / 60)
    if minutes <= 0:
        continue

    if this_week_start <= local_start < next_week_start:
        this_week_minutes += minutes
        bucket = "本周"
    elif last_week_start <= local_start < this_week_start:
        last_week_minutes += minutes
        bucket = "上周"
    else:
        continue

    print(
        f"[{bucket}] "
        f"{local_start.strftime('%Y-%m-%d %H:%M:%S')} ~ "
        f"{local_end.strftime('%Y-%m-%d %H:%M:%S')} | "
        f"{minutes} 分钟 | tag={p.get('tag')} | mode={p.get('mode')}"
    )

print("\n统计结果：")
print(f"本周专注总时长: {this_week_minutes} 分钟 ({this_week_minutes / 60:.2f} 小时)")
print(f"上周专注总时长: {last_week_minutes} 分钟 ({last_week_minutes / 60:.2f} 小时)")