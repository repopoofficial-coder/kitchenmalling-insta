"""인스타그램 연결 확인 (게시하지 않음): 토큰으로 계정 정보를 읽어 텔레그램에 알려준다."""
from common import env, ig, ig_user_id, tg_send

try:
    me = ig("GET", "me", fields="id,name")
    print("token owner:", me)
except Exception as e:  # noqa: BLE001
    me = {"error": str(e)[:300]}
try:
    acc = ig("GET", ig_user_id(), fields="id,username,media_count")
    msg = f"✅ 인스타그램 연결 확인!\n계정: @{acc.get('username')} (ID {acc.get('id')}, 게시물 {acc.get('media_count')}개)"
except BaseException as e:  # noqa: BLE001
    msg = f"❌ 인스타그램 계정 확인 실패\n{str(e)[:600]}\n토큰 주인: {me}"
print(msg)
if env("TG_CHAT_ID"):
    tg_send(msg)
