"""공통 유틸: 설정, 텔레그램/인스타그램 API 호출, 상태 저장.

필요한 GitHub Secrets / 환경변수
  TG_BOT_TOKEN   텔레그램 봇 토큰 (BotFather)
  TG_CHAT_ID     승인받을 텔레그램 채팅 ID (봇에게 메시지 보낸 뒤 /start 로 확인)
  IG_TOKEN       인스타그램 토큰. 신규 앱은 "통합 로그인(Unified login)"의 시스템 사용자 토큰(SUAT, 만료 없음)
  IG_USER_ID     인스타그램 프로페셔널 계정 ID (통합 로그인에서는 필수)
  IG_HOST        (선택) 기본 graph.facebook.com (통합 로그인). 구 Instagram 로그인 토큰이면 graph.instagram.com
  IG_API_VERSION (선택) 예: v23.0. 비우면 버전 없는 기본 경로 사용
  MEDIA_BASE_URL (선택) 이미지 공개 주소 앞부분. 비우면 raw.githubusercontent.com 주소 자동 생성
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
MEDIA = ROOT / "media"
STATE = ROOT / "state"
FEEDBACK = ROOT / "feedback"
KST = timezone(timedelta(hours=9))


def env(name, default=None, required=False):
    v = os.environ.get(name, default)
    if required and not v:
        raise SystemExit(f"환경변수 {name} 가 없습니다. GitHub Secrets 에 등록해 주세요.")
    return v


def now_kst():
    return datetime.now(KST)


# ---------- HTTP ----------
def http(method, url, params=None, data=None, timeout=60):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    body = None
    headers = {}
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        raise RuntimeError(f"{method} {url.split('?')[0]} -> {e.code}: {detail}") from None


# ---------- Telegram ----------
def tg(method, **payload):
    token = env("TG_BOT_TOKEN", required=True)
    res = http("POST", f"https://api.telegram.org/bot{token}/{method}", data=payload)
    if not res.get("ok"):
        raise RuntimeError(f"Telegram {method} 실패: {res}")
    return res["result"]


def tg_media_group(files):
    """이미지 파일을 직접 업로드해서 앨범으로 보낸다 (URL 방식은 텔레그램이 가끔 못 받아감)"""
    import uuid
    token = env("TG_BOT_TOKEN", required=True)
    chat = env("TG_CHAT_ID", required=True)
    for i in range(0, len(files), 10):
        chunk = files[i:i + 10]
        boundary = uuid.uuid4().hex
        media = [{"type": "photo", "media": f"attach://f{k}"} for k in range(len(chunk))]
        parts = []
        for name, val in (("chat_id", str(chat)), ("media", json.dumps(media))):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{val}\r\n'.encode())
        for k, f in enumerate(chunk):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="f{k}"; filename="{k}.jpg"\r\n'
                         f'Content-Type: image/jpeg\r\n\r\n'.encode() + Path(f).read_bytes() + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMediaGroup", data=b"".join(parts),
                                     method="POST", headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    json.loads(r.read().decode())
                break
            except Exception:  # noqa: BLE001
                if attempt == 2:
                    raise
                time.sleep(5)


def tg_send(text, **kw):
    return tg("sendMessage", chat_id=env("TG_CHAT_ID", required=True), text=text, **kw)


# ---------- Instagram (Instagram API with Instagram Login) ----------
def ig_base():
    host = env("IG_HOST") or "graph.facebook.com"
    v = env("IG_API_VERSION", "")
    return f"https://{host}" + (f"/{v}" if v else "")


def ig(method, path, **params):
    params["access_token"] = env("IG_TOKEN", required=True)
    return http(method, f"{ig_base()}/{path.lstrip('/')}", params=params)


def ig_user_id():
    uid = env("IG_USER_ID")
    if uid:
        return uid
    if "graph.instagram.com" in ig_base():
        return ig("GET", "me", fields="user_id,username")["user_id"]
    raise SystemExit("IG_USER_ID 가 없습니다. 인스타그램 계정 ID를 GitHub Secrets 에 등록해 주세요.")


def ig_publish_reel(video_path, caption, share_to_feed=False):
    """릴스 게시 (영상 파일을 Meta 서버로 직접 업로드). share_to_feed=False 면 피드(프로필 격자)에 안 나오고 릴스 탭에만"""
    uid = ig_user_id()
    c = ig("POST", f"{uid}/media", media_type="REELS", upload_type="resumable", caption=caption,
           share_to_feed="true" if share_to_feed else "false")
    data = Path(video_path).read_bytes()
    uri = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{c['id']}"
    req = urllib.request.Request(uri, data=data, method="POST", headers={
        "Authorization": f"OAuth {env('IG_TOKEN', required=True)}", "offset": "0", "file_size": str(len(data))})
    with urllib.request.urlopen(req, timeout=300) as r:
        r.read()
    ig_wait(c["id"], tries=60, delay=10)
    media_id = ig("POST", f"{uid}/media_publish", creation_id=c["id"])["id"]
    link = ig("GET", media_id, fields="permalink").get("permalink", "")
    return media_id, link


def publish_reel_for(pid, state):
    """게시물의 릴스 버전 게시 (실패해도 본 게시물에는 영향 없음, 최대 3회)"""
    ps = state["posts"].setdefault(pid, {})
    video = MEDIA / pid / "reel.mp4"
    if ps.get("reel_status") == "published" or not video.exists() or ps.get("reel_attempts", 0) >= 3:
        return
    try:
        mid, link = ig_publish_reel(video, post_caption(pid))
        ps.update(reel_status="published", reel_media_id=mid, reel_permalink=link, reel_published_at=now_kst().isoformat())
        ps.pop("reel_error", None)
        try:
            tg_send(f"🎬 릴스도 올렸어요 (피드 숨김, 릴스 탭에만)\n{link}")
        except Exception:  # noqa: BLE001
            pass
    except Exception as e:  # noqa: BLE001
        ps["reel_status"] = "error"
        ps["reel_error"] = str(e)[:400]
        ps["reel_attempts"] = ps.get("reel_attempts", 0) + 1
        ps["reel_last_attempt"] = now_kst().isoformat()
        print("릴스 게시 실패:", pid, e)


def ig_wait(container_id, tries=30, delay=5):
    for _ in range(tries):
        st = ig("GET", container_id, fields="status_code").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"컨테이너 {container_id} 상태 {st}")
        time.sleep(delay)
    raise RuntimeError(f"컨테이너 {container_id} 처리 시간 초과")


def ig_publish_carousel(image_urls, caption):
    """이미지 URL 목록(최대 10장)으로 캐러셀 게시 -> (media_id, permalink)"""
    uid = ig_user_id()
    if len(image_urls) == 1:
        c = ig("POST", f"{uid}/media", image_url=image_urls[0], caption=caption)["id"]
    else:
        children = []
        for u in image_urls[:10]:
            for attempt in range(3):  # 인스타가 이미지 주소를 일시적으로 못 읽는 경우 재시도
                try:
                    children.append(ig("POST", f"{uid}/media", image_url=u, is_carousel_item="true")["id"])
                    break
                except RuntimeError:
                    if attempt == 2:
                        raise
                    time.sleep(10)
        for ch in children:
            ig_wait(ch)
        c = ig("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
    ig_wait(c)
    media_id = ig("POST", f"{uid}/media_publish", creation_id=c)["id"]
    link = ig("GET", media_id, fields="permalink").get("permalink", "")
    return media_id, link


# ---------- 게시물/상태 ----------
def media_base_url():
    base = env("MEDIA_BASE_URL")
    if base:
        return base.rstrip("/")
    repo = env("GITHUB_REPOSITORY", required=True)  # Actions 가 자동 제공 (owner/repo)
    branch = env("GITHUB_REF_NAME", "main")
    return f"https://raw.githubusercontent.com/{repo}/{branch}/media"


def load_post(post_id):
    return json.loads((POSTS / f"{post_id}.json").read_text(encoding="utf-8"))


def post_images(post_id):
    files = sorted((MEDIA / post_id).glob("*.jpg"))
    if not files:
        raise RuntimeError(f"media/{post_id} 에 이미지가 없습니다. build.py 를 먼저 실행하세요.")
    base = media_base_url()
    return [f"{base}/{post_id}/{urllib.parse.quote(f.name)}" for f in files]


def post_files(post_id):
    return sorted((MEDIA / post_id).glob("*.jpg"))


def publish_post(pid, state, reason=""):
    """게시물 하나를 인스타그램에 올리고 상태·텔레그램 알림까지 처리. 성공 시 True"""
    ps = state["posts"].setdefault(pid, {})
    if ps.get("status") == "published":
        return True
    try:
        media_id, link = ig_publish_carousel(post_images(pid), post_caption(pid))
    except Exception as e:  # noqa: BLE001
        ps["status"] = "error"
        ps["error"] = str(e)[:500]
        ps["attempts"] = ps.get("attempts", 0) + 1
        ps["last_attempt"] = now_kst().isoformat()
        try:
            left = 3 - ps["attempts"]
            tg_send(f"❌ 게시 실패: {pid}\n{str(e)[:600]}\n" + (f"10분 뒤 자동으로 다시 시도해요 (남은 {left}회)." if left > 0
                    else "자동 재시도를 멈췄어요. [🚀 지금 게시]를 누르거나 Claude 에게 알려주세요."))
        except Exception:  # noqa: BLE001
            pass
        return False
    ps.update(status="published", media_id=media_id, permalink=link, published_at=now_kst().isoformat())
    ps.pop("error", None)
    try:
        tg_send(f"🎉 게시 완료{reason}!\n{link}")
    except Exception:  # noqa: BLE001
        pass
    publish_reel_for(pid, state)
    return True


def post_caption(post_id):
    p = MEDIA / post_id / "caption.txt"
    return p.read_text(encoding="utf-8") if p.exists() else load_post(post_id).get("caption", "")


def all_posts():
    out = []
    for f in sorted(POSTS.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        d.setdefault("id", f.stem)
        out.append(d)
    return out


def load_state():
    """상태는 충돌을 줄이려고 파일을 나눠 저장한다: state/tg.json + state/posts/<ID>.json"""
    s = {"posts": {}, "tg_offset": 0}
    legacy = STATE / "status.json"
    if legacy.exists():
        s.update(json.loads(legacy.read_text(encoding="utf-8")))
    tgf = STATE / "tg.json"
    if tgf.exists():
        s.update(json.loads(tgf.read_text(encoding="utf-8")))
    for f in sorted((STATE / "posts").glob("*.json")):
        s["posts"][f.stem] = json.loads(f.read_text(encoding="utf-8"))
    return s


def save_state(s):
    (STATE / "posts").mkdir(parents=True, exist_ok=True)
    for pid, v in s.get("posts", {}).items():
        f = STATE / "posts" / f"{pid}.json"
        new = json.dumps(v, ensure_ascii=False, indent=2)
        if not f.exists() or f.read_text(encoding="utf-8") != new:
            f.write_text(new, encoding="utf-8")
    tg_part = {k: v for k, v in s.items() if k != "posts"}
    (STATE / "tg.json").write_text(json.dumps(tg_part, ensure_ascii=False, indent=2), encoding="utf-8")
    legacy = STATE / "status.json"
    if legacy.exists():
        legacy.unlink()


def git_sync(message):
    """Actions 안에서 상태 변경을 바로 커밋·푸시 (다른 작업과 동시에 돌아도 rebase 로 합침)"""
    import subprocess
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    run("config", "user.name", "kitchenmalling-bot")
    run("config", "user.email", "bot@users.noreply.github.com")
    run("add", "-A", "state")
    if (ROOT / "feedback").exists():
        run("add", "feedback")
    if run("diff", "--cached", "--quiet").returncode == 0:
        return
    run("commit", "-m", message)
    for _ in range(3):
        run("pull", "--rebase", "-q")
        if run("push", "-q").returncode == 0:
            return
        time.sleep(3)
    print("⚠️ 상태 push 실패")


def git_pull():
    import subprocess
    if os.environ.get("GITHUB_ACTIONS"):
        subprocess.run(["git", "pull", "--rebase", "-q"], cwd=ROOT, capture_output=True)
