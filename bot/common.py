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
            children.append(ig("POST", f"{uid}/media", image_url=u, is_carousel_item="true")["id"])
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
