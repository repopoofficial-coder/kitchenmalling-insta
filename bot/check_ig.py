"""인스타그램 연결 확인 (게시하지 않음).
IG_USER_ID 가 없으면 토큰으로 접근 가능한 인스타 계정을 찾아 ID를 알려준다."""
from common import env, ig, tg_send


def tryget(path, **kw):
    try:
        return ig("GET", path, **kw)
    except Exception as e:  # noqa: BLE001
        return {"_error": str(e)[:200]}


found = {}
me = tryget("me", fields="id,name")
print("me:", me)
for p in tryget("me/accounts", fields="name,instagram_business_account{id,username}").get("data", []):
    a = p.get("instagram_business_account")
    if a:
        found[a["id"]] = a.get("username")
for b in tryget("me/businesses", fields="id,name").get("data", []):
    for edge in ("owned_instagram_accounts", "instagram_accounts", "instagram_business_accounts"):
        for a in tryget(f"{b['id']}/{edge}", fields="id,username").get("data", []):
            found[a["id"]] = a.get("username")
for edge in ("me/instagram_accounts", "me/assigned_instagram_accounts"):
    for a in tryget(edge, fields="id,username").get("data", []):
        found[a["id"]] = a.get("username")

uid = env("IG_USER_ID")
if uid:
    acc = tryget(uid, fields="id,username,media_count")
    if "_error" in acc:
        msg = f"❌ IG_USER_ID({uid})로 계정을 읽지 못했어요\n{acc['_error']}"
    else:
        msg = f"✅ 인스타그램 연결 확인!\n계정: @{acc.get('username')} (ID {acc.get('id')}, 게시물 {acc.get('media_count')}개)"
elif found:
    msg = "🔎 토큰으로 찾은 인스타 계정:\n" + "\n".join(f"@{u}  →  IG_USER_ID: {i}" for i, u in found.items()) + \
          "\n\n이 숫자를 GitHub Secret IG_USER_ID 로 등록해 주세요."
else:
    msg = f"⚠️ 토큰은 있지만 인스타 계정을 찾지 못했어요. 토큰 주인: {me}"
print(msg)
if env("TG_CHAT_ID"):
    tg_send(msg)
