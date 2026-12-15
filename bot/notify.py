"""매일 아침 실행: 오늘 게시 예정인 게시물을 텔레그램으로 미리 보여준다. 예정 시각이 되면 승인 없이 자동 게시된다.

python bot/notify.py            # 오늘(KST) 예정 게시물
python bot/notify.py <post_id>  # 특정 게시물 강제 발송 (테스트용)
"""
import sys

from common import all_posts, load_state, now_kst, post_caption, post_files, save_state, tg_media_group, tg_send, env

SERIES_EMOJI = {"살림 백서": "🧽", "그릇 구매 공식": "🍽", "주간 에디터 픽": "⭐", "N월의 유용한 키친몰링": "🏆"}


def buttons(pid):
    return {"inline_keyboard": [[
        {"text": "🚀 지금 게시", "callback_data": f"ok:{pid}"},
        {"text": "⏸ 보류(자동게시 취소)", "callback_data": f"hold:{pid}"},
        {"text": "✏️ 수정요청", "callback_data": f"edit:{pid}"},
    ]]}


def send_preview(post, state):
    pid = post["id"]
    assert len(f"hold:{pid}".encode()) <= 64, f"게시물 ID가 너무 깁니다: {pid}"
    files = post_files(pid)
    if not files:
        raise RuntimeError(f"media/{pid} 에 이미지가 없습니다")
    tg_media_group(files)
    head = f"{SERIES_EMOJI.get(post.get('series'), '📌')} [{post.get('series', '')}] {post.get('category', '')}\n" \
           f"⏰ {post.get('publish_at', '')[11:16]}에 자동 게시돼요 (막으려면 [보류])\n🆔 {pid}\n\n"
    cap = post_caption(pid)
    msg = tg_send((head + "📝 캡션\n" + cap)[:4000], reply_markup=buttons(pid))
    prev = state["posts"].get(pid, {}).get("status")
    state["posts"][pid] = {**state["posts"].get(pid, {}), "status": prev if prev in ("published", "held") else "sent", "sent_at": now_kst().isoformat(),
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
    failed = []
    for p in targets:
        try:
            send_preview(p, state)
            print("sent", p["id"])
        except Exception as e:  # noqa: BLE001  미리보기가 실패해도 자동 게시는 예정대로 진행됨
            failed.append(p["id"])
            print("미리보기 실패:", p["id"], e)
            try:
                tg_send(f"⚠️ 미리보기 이미지를 못 보냈어요 ({p['id']}). 게시는 예정 시각에 자동으로 진행돼요.")
            except Exception:  # noqa: BLE001
                pass
    save_state(state)


if __name__ == "__main__":
    main()
