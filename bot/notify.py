"""매일 아침 실행: 오늘 게시 예정인 게시물을 텔레그램으로 보내 승인을 요청한다.

python bot/notify.py            # 오늘(KST) 예정 게시물
python bot/notify.py <post_id>  # 특정 게시물 강제 발송 (테스트용)
"""
import sys

from common import all_posts, load_state, now_kst, post_caption, post_images, save_state, tg, tg_send, env

SERIES_EMOJI = {"살림 백서": "🧽", "그릇 구매 공식": "🍽", "주간 에디터 픽": "⭐", "N월의 유용한 키친몰링": "🏆"}


def buttons(pid):
    return {"inline_keyboard": [[
        {"text": "✅ 승인(바로 게시)", "callback_data": f"ok:{pid}"},
        {"text": "⏸ 보류", "callback_data": f"hold:{pid}"},
        {"text": "✏️ 수정요청", "callback_data": f"edit:{pid}"},
    ]]}


def send_preview(post, state):
    pid = post["id"]
    assert len(f"hold:{pid}".encode()) <= 64, f"게시물 ID가 너무 깁니다: {pid}"
    urls = post_images(pid)
    chat = env("TG_CHAT_ID", required=True)
    for i in range(0, len(urls), 10):
        tg("sendMediaGroup", chat_id=chat, media=[{"type": "photo", "media": u} for u in urls[i:i + 10]])
    head = f"{SERIES_EMOJI.get(post.get('series'), '📌')} [{post.get('series', '')}] {post.get('category', '')}\n" \
           f"🗓 예정: {post.get('publish_at', '')[:16].replace('T', ' ')}\n🆔 {pid}\n\n"
    cap = post_caption(pid)
    msg = tg_send((head + "📝 캡션\n" + cap)[:4000], reply_markup=buttons(pid))
    state["posts"][pid] = {**state["posts"].get(pid, {}), "status": "sent", "sent_at": now_kst().isoformat(),
                           "message_id": msg["message_id"]}


def main():
    state = load_state()
    if len(sys.argv) > 1:
        targets = [p for p in all_posts() if p["id"] == sys.argv[1]]
    else:
        today = now_kst().date().isoformat()
        targets = [p for p in all_posts()
                   if p.get("publish_at", "")[:10] == today and not p.get("draft")
                   and state["posts"].get(p["id"], {}).get("status") not in ("sent", "published")]
    if not targets:
        print("오늘 보낼 게시물 없음")
        return
    for p in targets:
        send_preview(p, state)
        print("sent", p["id"])
    save_state(state)


if __name__ == "__main__":
    main()
