"""키친몰링 카드뉴스 렌더러: 게시물 JSON -> 1080x1350 PNG 슬라이드.

사용법: python render.py posts/2027-01-05_stainless-pot.json out/
"""
import json
import re
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup
from playwright.sync_api import sync_playwright

from mascots import mascot

HERE = Path(__file__).parent
CHROME = "/usr/bin/google-chrome"


def rich(text):
    """**굵게** + 줄바꿈 지원."""
    from markupsafe import escape
    t = str(escape(text or ""))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"__(.+?)__", r"<u>\1</u>", t)
    return Markup(t.replace("\n", "<br>"))


CACHE = HERE.parent / "assets" / "cache"


def fetch_remote(img):
    """{"product": 번호, "i": 순번} 또는 {"url": 주소} -> 내려받은 로컬 파일 경로 (캐시)"""
    import hashlib
    import urllib.request
    sys.path.insert(0, str(HERE.parent / "tools"))
    if "product" in img:
        from catalog import product_images
        d = product_images(int(img["product"]))
        d.setdefault("detail", [])
        kind, idx = ("detail", img["d"]) if "d" in img else ("main", img.get("i", 0))
        urls = d[kind]
        if not urls:
            d = product_images(int(img["product"]), refresh=True)
            d.setdefault("detail", [])
            urls = d[kind]
        if not urls:
            raise RuntimeError(f"상품 {img['product']} {kind} 이미지가 없습니다")
        url = urls[int(idx) % len(urls)]
    else:
        url = img["url"]
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / (hashlib.md5(url.encode()).hexdigest() + Path(url.split("?")[0]).suffix.lower())
    if not f.exists():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                f.write_bytes(r.read())
        except Exception:
            if "product" not in img or img.get("_retried"):
                raise
            # 쇼핑몰에서 이미지 주소가 바뀐 경우: 상품 페이지를 다시 읽고 한 번 더
            product_images(int(img["product"]), refresh=True)
            return fetch_remote({**img, "_retried": True})
    return f


def image_tag(img, base):
    """img: {"mascot": "pot", "expr": "happy"} | {"src": "path.jpg"} | {"placeholder": "설명"}"""
    if not img:
        return Markup("")
    if "mascot" in img:
        return Markup(mascot(img["mascot"], img.get("expr", "happy"), img.get("size", 400)))
    if "product" in img or "url" in img:
        img = {**img, "src": str(fetch_remote(img))}
        base = Path("/")
    if "src" in img:
        import base64, mimetypes
        f = (base / img["src"]).resolve()
        mime = mimetypes.guess_type(f.name)[0] or "image/jpeg"
        src = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()
        pos = img.get("pos", "center")
        return Markup(f'<img src="{src}" style="width:100%;height:100%;object-fit:cover;object-position:{pos}">')
    return Markup(f'<div class="ph"><span>📷</span>{rich(img.get("placeholder", "사진 자리"))}</div>')


def render(post_path, out_dir):
    post_path = Path(post_path)
    post = json.loads(post_path.read_text(encoding="utf-8"))
    env = Environment(loader=FileSystemLoader(HERE / "templates"))
    env.filters["rich"] = rich
    env.globals["mascot"] = lambda n, e="happy", s=400: Markup(mascot(n, e, s))
    env.globals["image"] = lambda img: image_tag(img, post_path.parent)
    env.globals["svgfile"] = lambda rel: Markup((HERE.parent / rel).read_text(encoding="utf-8"))
    base_css = (HERE / "templates" / "base.css").read_text(encoding="utf-8")

    out_dir = Path(out_dir) / post_path.stem
    out_dir.mkdir(parents=True, exist_ok=True)
    files = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME)
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        for i, slide in enumerate(post["slides"], 1):
            tpl = env.get_template(f'{slide["type"]}.html')
            html = tpl.render(s=slide, post=post, css=Markup(base_css))
            page.set_content(html, wait_until="load")
            f = out_dir / f"{i:02d}.png"
            page.screenshot(path=str(f), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
            files.append(f)
        browser.close()
    (out_dir / "caption.txt").write_text(post.get("caption", ""), encoding="utf-8")
    return files


if __name__ == "__main__":
    for f in render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "out"):
        print(f)
