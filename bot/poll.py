"""10분마다 실행: 텔레그램 버튼/메시지를 확인해 승인 시 인스타그램에 게시한다.

명령어 (봇에게 입력)
  /start   채팅 ID 확인
  /next    앞으로 7일 게시 예정 목록
  /send <id>  해당 게시물 미리보기 다시 받기
"""
from datetime import timedelta

from common import (FEEDBACK, POSTS, git_pull, git_sync, publish_post, publish_reel_for, post_files, all_posts, env, ig_publish_carousel, load_post, load_state, now_kst,
                    post_caption, post_images, save_state, tg, tg_send)


def handle_callback(cb, state):
    chat_id = str(cb["message"]["chat"]["id"])
    try:  # 10분마다 확인하므로 버튼 응답 시간이 지나 실패할 수 있음 → 무시
        tg("answerCallbackQuery", callback_query_id=cb["id"])
    except Exception:  # noqa: BLE001
        pass
    if chat_id != str(env("TG_CHAT_ID")):
        return
    action, pid = cb["data"].split(":", 1)
    if not (POSTS / f"{pid}.json").exists():
        tg_send(f"이 버튼은 예전 테스트 메시지라 처리하지 않았어요 ({pid})")
        return
    ps = state["posts"].setdefault(pid, {})
    if action == "ok":
        if ps.get("status") == "published":
            tg_send(f"이미 게시된 게시물이에요 👉 {ps.get('permalink', '')}")
            return
        tg_send(f"⏳ 게시 중... ({pid})")
        ps["attempts"] = 0
        if publish_post(pid, state):
            try:
                tg("editMessageReplyMarkup", chat_id=chat_id, message_id=cb["message"]["message_id"], reply_markup={"inline_keyboard": []})
            except Exception:  # noqa: BLE001
                pass
    elif action == "hold":
        if ps.get("status") == "published":
            tg_send(f"이미 게시된 게시물이라 보류할 수 없어요 👉 {ps.get('permalink', '')}")
            return
        ps["status"] = "held"
        tg_send(f"⏸ 보류했어요 ({pid}). 자동 게시하지 않아요.\n나중에 올리려면 위 메시지의 [🚀 지금 게시]를 누르면 돼요.")
    elif action == "edit":
        ps["status"] = "edit_requested"
        state["awaiting_feedback"] = pid
        tg_send(f"✏️ 어떤 부분을 고칠지 이 채팅에 답장으로 보내주세요 ({pid}).\n다음 제작 때 반영해 수정본을 다시 보내드릴게요.")


def auto_publish_due(state):
    """예정 시각이 지난 게시물을 승인 없이 자동 게시 (보류·초안 제외, 실패 시 10분 간격 최대 3회)"""
    from datetime import datetime, timedelta
    now = now_kst()
    for p in all_posts():
        pid = p["id"]
        ps = state["posts"].get(pid, {})
        if ps.get("status") == "published" and ps.get("reel_status") == "error" and ps.get("reel_attempts", 0) < 3:
            last = ps.get("reel_last_attempt")
            if not last or now - datetime.fromisoformat(last) >= timedelta(minutes=10):
                publish_reel_for(pid, state)
                save_state(state)
                git_sync("state: reel retry")
            continue
        if p.get("draft") or ps.get("status") in ("published", "held", "retired", "skipped"):
            continue
        try:
            at = datetime.fromisoformat(p.get("publish_at", ""))
        except ValueError:
            continue
        if at > now:
            continue
        if now - at > timedelta(hours=36):  # 너무 오래 지난 건 자동으로 올리지 않음
            state["posts"].setdefault(pid, {})["status"] = "skipped"
            tg_send(f"⏭ 예정 시각이 36시간 넘게 지나 자동 게시하지 않았어요 ({pid}).\n올리려면 /send {pid} 후 [🚀 지금 게시]")
            continue
        if ps.get("attempts", 0) >= 3:
            continue
        last = ps.get("last_attempt")
        if last and now - datetime.fromisoformat(last) < timedelta(minutes=10):
            continue
        if not post_files(pid):
            continue  # 이미지가 아직 안 만들어짐
        print("자동 게시:", pid)
        publish_post(pid, state, reason=" (예정 시각 자동 게시)")
        save_state(state)
        git_sync("state: auto publish")


def handle_message(msg, state):
    chat_id = str(msg["chat"]["id"])
    text = (msg.get("text") or "").strip()
    if text.startswith("/start") or chat_id != str(env("TG_CHAT_ID") or ""):
        tg("sendMessage", chat_id=chat_id, text=f"키친몰링 인스타봇입니다 🍳\n이 채팅의 ID: {chat_id}\n(GitHub Secrets 의 TG_CHAT_ID 에 등록하세요)")
        return
    if chat_id != str(env("TG_CHAT_ID")):
        return
    if text.startswith("/next"):
        today = now_kst().date()
        lines = []
        for p in all_posts():
            d = p.get("publish_at", "")[:10]
            if today.isoformat() <= d <= (today + timedelta(days=7)).isoformat():
                st = state["posts"].get(p["id"], {}).get("status", "예정")
                lines.append(f"{d} · {p.get('series', '')} · {p['id']} · {st}")
        tg_send("📅 앞으로 7일\n" + ("\n".join(lines) or "예정된 게시물이 없어요"))
        return
    if text.startswith("/send"):
        from notify import send_preview
        pid = text.split(maxsplit=1)[1] if " " in text else ""
        try:
            post = load_post(pid)
            post.setdefault("id", pid)
            send_preview(post, state)
        except FileNotFoundError:
            tg_send(f"게시물을 찾을 수 없어요: {pid}")
        return
    pid = state.get("awaiting_feedback")
    if pid and text:
        FEEDBACK.mkdir(exist_ok=True)
        with open(FEEDBACK / f"{pid}.md", "a", encoding="utf-8") as f:
            f.write(f"- {now_kst():%Y-%m-%d %H:%M} {text}\n")
        state.pop("awaiting_feedback", None)
        tg_send("📝 수정 요청을 저장했어요. 다음 제작 세션에서 반영할게요!")


def main():
    """POLL_MINUTES 동안 텔레그램을 계속 기다리며(롱폴링) 버튼을 바로 처리한다. 0이면 한 번만 확인."""
    import time
    deadline = time.time() + float(env("POLL_MINUTES") or 0) * 60
    bot_id = env("TG_BOT_TOKEN", required=True).split(":")[0]
    total = 0
    while True:
        git_pull()  # 새 게시물·이미지·상태 반영
        state = load_state()
        if state.get("tg_bot") != bot_id:  # 봇을 새로 만들면 메시지 위치(offset)를 초기화
            state["tg_bot"], state["tg_offset"] = bot_id, 0
        try:
            auto_publish_due(state)
        except Exception as e:  # noqa: BLE001
            print("자동 게시 확인 실패:", e)
        wait = 50 if time.time() < deadline - 60 else 0
        try:
            updates = tg("getUpdates", offset=state.get("tg_offset", 0), timeout=wait,
                         allowed_updates=["message", "callback_query"])
        except Exception as e:  # noqa: BLE001
            print("getUpdates 실패:", e)
            time.sleep(10)
            updates = []
        for u in updates:
            state["tg_offset"] = u["update_id"] + 1
            try:
                if "callback_query" in u:
                    handle_callback(u["callback_query"], state)
                elif "message" in u:
                    handle_message(u["message"], state)
            except Exception as e:  # noqa: BLE001
                print("처리 실패:", e)
                try:
                    tg_send(f"⚠️ 버튼 처리 중 오류가 났어요. 같은 버튼을 한 번 더 눌러주세요.\n{str(e)[:300]}")
                except Exception:  # noqa: BLE001
                    pass
            finally:
                save_state(state)
                git_sync("state: telegram updates")
        total += len(updates)
        if time.time() >= deadline:
            break
    print(f"처리한 업데이트 {total}건")


if __name__ == "__main__":
    main()
