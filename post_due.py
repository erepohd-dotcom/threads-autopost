"""posts.csv のうち、予定日時(JST)を過ぎた「未投稿」の投稿を Threads に投稿し、
状態=投稿済 / 投稿URL を書き戻す。1回の実行で最大 MAX_PER_RUN 件。"""
import csv, json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
API = "https://graph.threads.net/v1.0"
CSV_PATH = os.environ.get("POSTS_CSV", "posts.csv")
TOKEN = os.environ["THREADS_ACCESS_TOKEN"].strip().strip("\"'")
DRY_RUN = os.environ.get("DRY_RUN") == "1"
MAX_PER_RUN = int(os.environ.get("MAX_PER_RUN", "1"))
MAX_LATE_HOURS = float(os.environ.get("MAX_LATE_HOURS", "6"))  # これ以上遅れたものは自動では出さない


def call(method, path, params):
    params = {**params, "access_token": TOKEN}
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{API}/{path}?{data.decode()}")
    else:
        req = urllib.request.Request(f"{API}/{path}", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method} {path} -> {e.code}: {e.read().decode()}") from None


def publish(text, topic):
    params = {"media_type": "TEXT", "text": text}
    if topic:
        params["topic_tag"] = topic
    container = call("POST", "me/threads", params)["id"]
    time.sleep(30)  # Meta推奨: 公開前に約30秒待つ
    media_id = call("POST", "me/threads_publish", {"creation_id": container})["id"]
    link = call("GET", media_id, {"fields": "permalink"}).get("permalink", "")
    return media_id, link


def main():
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields, rows = reader.fieldnames, list(reader)

    if DRY_RUN:  # トークンが有効か、どのアカウントかを確認
        print("接続アカウント:", call("GET", "me", {"fields": "username"}).get("username"))

    now = datetime.now(JST)
    due = []
    for r in rows:
        if r["状態"].strip() != "未投稿":
            continue
        at = datetime.strptime(f'{r["予定日"]} {r["時刻"]}', "%Y-%m-%d %H:%M").replace(tzinfo=JST)
        if at <= now:
            if now - at > timedelta(hours=MAX_LATE_HOURS):
                print(f'skip #{r["番号"]}: {at:%m/%d %H:%M} から{MAX_LATE_HOURS}時間以上経過（手動で確認してください）')
                continue
            due.append(r)

    if not due:
        print(f"{now:%Y-%m-%d %H:%M} JST: 投稿対象なし")
        return

    for r in due[:MAX_PER_RUN]:
        text, topic = r["本文"].strip(), r["トピック"].strip()
        if len(text) > 500:
            print(f'#{r["番号"]} は500文字超のためスキップ', file=sys.stderr)
            r["状態"] = "エラー"
            continue
        if DRY_RUN:
            print(f'[DRY RUN] #{r["番号"]} {r["題"]} / topic={topic}\n{text}\n')
            continue
        media_id, link = publish(text, topic)
        r["状態"], r["投稿URL"] = "投稿済", link or media_id
        print(f'posted #{r["番号"]} {r["題"]} -> {r["投稿URL"]}')
        # 1件ごとに保存（途中で落ちても二重投稿しないように）
        with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
