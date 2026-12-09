"""長期トークン(60日有効)を延長して新しいトークンを表示する。"""
import json, os, urllib.request, urllib.parse
t = os.environ["THREADS_ACCESS_TOKEN"]
u = "https://graph.threads.net/refresh_access_token?" + urllib.parse.urlencode(
    {"grant_type": "th_refresh_token", "access_token": t})
print(json.load(urllib.request.urlopen(u))["expires_in"], "秒有効なトークンを再発行しました")
