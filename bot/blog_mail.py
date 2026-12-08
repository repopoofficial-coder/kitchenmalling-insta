"""네이버 블로그용 글 + 사진을 메일로 보낸다 (네이버는 공식 글쓰기 API가 없어 담당자가 붙여넣고 발행).

blog/<게시물ID>.md 형식
  ---
  title: 블로그 제목 (검색 키워드 앞쪽에)
  tags: 태그1, 태그2, ...
  ---
  본문 문단... (빈 줄로 문단 구분, "## 소제목", "**굵게**")
  ![사진 설명](card:01)              ← 카드뉴스 1번 장 (media/<ID>/01.jpg)
  ![사진 설명](product:3672:i1)      ← 홈페이지 상품 사진 (i=상품컷, d=상세컷)
  ![사진 설명](asset:products/x.jpg) ← assets/ 안 파일
  [상품명](https://www.kitchenmalling.com/...)  ← 링크

python bot/blog_mail.py            # 오늘(KST) 예정 게시물의 블로그 메일
python bot/blog_mail.py <ID>       # 특정 게시물 (테스트)

Secrets: MAIL_USER(보내는 Gmail 주소), MAIL_PASS(Gmail 앱 비밀번호), MAIL_TO(받는 주소, 쉼표로 여러 개)
         MAIL_SMTP_HOST(기본 smtp.gmail.com), MAIL_SMTP_PORT(기본 465)
"""
import html
import io
import re
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

from PIL import Image

from common import MEDIA, ROOT, all_posts, env, load_state, now_kst, save_state, tg_send

sys.path.insert(0, str(ROOT / "generator"))
BLOG = ROOT / "blog"
IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\((https?://[^)]+)\)")


def parse(md):
    meta, body = {}, md
    m = re.match(r"---\n(.*?)\n---\n", md, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = md[m.end():]
    return meta, body.strip()


def resolve(ref, post_id):
    kind, _, rest = ref.partition(":")
    if kind == "card":
        return MEDIA / post_id / f"{int(rest):02d}.jpg"
    if kind == "asset":
        return ROOT / "assets" / rest
    if kind == "product":
        from render import fetch_remote
        no, _, sel = rest.partition(":")
        spec = {"product": int(no)}
        if sel.startswith("d"):
            spec["d"] = int(sel[1:])
        else:
            spec["i"] = int(sel[1:] or 0) if sel else 0
        return fetch_remote(spec)
    raise ValueError(f"알 수 없는 사진 지정: {ref}")


def to_jpeg(path, max_w=1200):
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, int(im.height * max_w / im.width)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return buf.getvalue()


def inline(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    return t


def build_message(post_id):
    md = (BLOG / f"{post_id}.md").read_text(encoding="utf-8")
    meta, body = parse(md)
    title, tags = meta.get("title", post_id), meta.get("tags", "")
    photos, parts_html, parts_txt = [], [], []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        im = IMG_RE.fullmatch(block)
        if im:
            n = len(photos) + 1
            photos.append((n, im.group(1), to_jpeg(resolve(im.group(2), post_id))))
            parts_html.append(f'<div style="margin:18px 0;padding:10px;background:#F4F1EC;border-radius:8px">'
                              f'<b style="color:#c0392b">📷 [사진 {n}]</b> {html.escape(im.group(1))}<br>'
                              f'<img src="cid:p{n}" style="max-width:420px;margin-top:8px;border-radius:6px"></div>')
            parts_txt.append(f"[사진 {n}] {im.group(1)}")
        elif block.startswith("## "):
            parts_html.append(f'<h3 style="margin:26px 0 8px">{inline(block[3:])}</h3>')
            parts_txt.append(block[3:])
        else:
            parts_html.append(f'<p style="line-height:1.8;margin:0 0 14px">{inline(block).replace(chr(10), "<br>")}</p>')
            parts_txt.append(LINK_RE.sub(r"\1 (\2)", block).replace("**", ""))
    tag_txt = " ".join("#" + t.strip().lstrip("#") for t in tags.split(",") if t.strip())
    guide = ("<ol style='color:#555'><li>네이버 블로그 글쓰기 → 제목 칸에 아래 <b>제목</b> 붙여넣기</li>"
             "<li>본문은 문단을 복사해 붙여넣고, <b>📷 [사진 N]</b> 자리에 <b>첨부파일 사진N.jpg</b>를 순서대로 넣기</li>"
             "<li>맨 아래 <b>태그</b>를 태그 칸에 붙여넣고 발행</li></ol>")
    html_body = (f"<div style='font-family:sans-serif;max-width:720px;color:#222'>{guide}<hr>"
                 f"<p style='color:#888;margin:0'>제목</p><h2 style='margin:4px 0 18px'>{html.escape(title)}</h2>"
                 f"<hr>{''.join(parts_html)}<hr><p style='color:#888;margin:0'>태그</p><p>{html.escape(tag_txt)}</p></div>")
    text_body = f"제목: {title}\n\n" + "\n\n".join(parts_txt) + f"\n\n태그: {tag_txt}\n"
    msg = EmailMessage()
    msg["Subject"] = f"[키친몰링 블로그] {post_id[:10]} {title}"
    msg["From"] = env("MAIL_USER", required=True)
    msg["To"] = env("MAIL_TO", required=True)
    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")
    html_part = msg.get_payload()[1]
    for n, _, data in photos:
        html_part.add_related(data, "image", "jpeg", cid=f"<p{n}>")
    for n, _, data in photos:
        msg.add_attachment(data, maintype="image", subtype="jpeg", filename=f"사진{n:02d}.jpg")
    return msg, title, len(photos)


def send(msg):
    host = env("MAIL_SMTP_HOST") or "smtp.gmail.com"
    port = int(env("MAIL_SMTP_PORT") or 465)
    with smtplib.SMTP_SSL(host, port, timeout=60) as s:
        s.login(env("MAIL_USER", required=True), env("MAIL_PASS", required=True))
        s.send_message(msg)


def main():
    if not env("MAIL_USER") or not env("MAIL_PASS"):
        print("메일 설정(MAIL_USER/MAIL_PASS/MAIL_TO)이 없어 블로그 메일을 건너뜁니다")
        return
    state = load_state()
    if len(sys.argv) > 1:
        ids = sys.argv[1:]
    else:
        today = now_kst().date().isoformat()
        ids = [p["id"] for p in all_posts() if p.get("publish_at", "")[:10] == today and not p.get("draft")
               and (BLOG / f"{p['id']}.md").exists()
               and not state["posts"].get(p["id"], {}).get("blog_mailed")]
    for pid in ids:
        msg, title, n = build_message(pid)
        send(msg)
        if len(sys.argv) == 1:  # 정기 발송만 기록 (수동 테스트는 기록 안 함)
            state["posts"].setdefault(pid, {})["blog_mailed"] = now_kst().isoformat()
        print("mailed", pid, n, "photos")
        if env("TG_CHAT_ID"):
            tg_send(f"📝 네이버 블로그 글을 메일로 보냈어요 ({env('MAIL_TO')})\n「{title}」 사진 {n}장")
    save_state(state)


if __name__ == "__main__":
    main()
