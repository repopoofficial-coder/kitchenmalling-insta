"""키친몰링(카페24) 상품 카탈로그 수집 — GitHub Actions 에서 실행 (인터넷 필요)

python tools/catalog.py            # catalog/products.json 갱신 (카테고리별 상품명·가격·링크·대표이미지)
python tools/catalog.py 3377 1461  # 해당 상품의 큰 이미지 목록을 catalog/images/<번호>.json 에 저장

게시물 JSON 에서는 {"product": 3377, "i": 0} 처럼 상품번호와 이미지 순번으로 사진을 지정한다.
"""
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://www.kitchenmalling.com"
ROOT = Path(__file__).resolve().parent.parent
CAT = ROOT / "catalog"
UA = {"User-Agent": "Mozilla/5.0 (kitchenmalling-insta catalog bot)"}
CATEGORIES = {73: "식기세트", 25: "플레이트", 65: "커트러리", 78: "컵", 24: "다기", 114: "키친웨어",
              26: "쿡웨어", 83: "리빙웨어", 27: "저장용기", 101: "주방잡화"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", errors="replace")


def absurl(u):
    return "https:" + u if u.startswith("//") else (BASE + u if u.startswith("/") else u)


def parse_list(page_html):
    items = []
    for m in re.finditer(r'<li id="anchorBoxId_(\d+)"(.*?)(?=<li id="anchorBoxId_|\Z)', page_html, re.S):
        no, block = int(m.group(1)), m.group(2)
        img = re.search(r'<img src="([^"]+/web/product/[^"]+)"[^>]*alt="([^"]*)"', block)
        price = re.search(r'df-prl-data-price[^>]*>(\d+)<', block)
        sale = re.search(r'df-prl-data-sale[^>]*>(\d+)<', block)
        if not img:
            continue
        items.append({"no": no, "name": html.unescape(img.group(2)).strip(),
                      "price": int(sale.group(1)) if sale else (int(price.group(1)) if price else None),
                      "url": f"{BASE}/product/detail.html?product_no={no}", "thumb": absurl(img.group(1))})
    return items


def build_catalog():
    products = {}
    for cno, cname in CATEGORIES.items():
        seen_page = set()
        for page in range(1, 40):
            items = parse_list(get(f"{BASE}/product/list.html?cate_no={cno}&page={page}"))
            ids = tuple(i["no"] for i in items)
            if not items or ids in seen_page:
                break
            seen_page.add(ids)
            for it in items:
                p = products.setdefault(it["no"], {**it, "categories": []})
                if cname not in p["categories"]:
                    p["categories"].append(cname)
            time.sleep(0.5)
        print(f"{cname}: 누적 {len(products)}개")
    CAT.mkdir(exist_ok=True)
    out = sorted(products.values(), key=lambda p: -p["no"])  # 최신 상품 먼저
    (CAT / "products.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("총", len(out), "개 상품")


def parse_info(page):
    """상세페이지에서 텍스트 정보: 이름, 가격, 옵션(색상 등), 재고. 상세 설명은 대부분 이미지라 details 이미지로 읽는다"""
    info = {"name": None, "price": None, "options": [], "in_stock": None}
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            j = json.loads(block)
        except ValueError:
            continue
        nodes = j if isinstance(j, list) else j.get("@graph", [j])
        for n in nodes:
            if n.get("@type") in ("Product", "ProductGroup"):
                info["name"] = info["name"] or n.get("name")
                offers = []
                for v in n.get("hasVariant", []) or [n]:
                    o = v.get("offers") or {}
                    offers += o if isinstance(o, list) else [o]
                prices = [o.get("price") for o in offers if o.get("price") is not None]
                if prices:
                    info["price"] = min(prices)
                if offers:
                    info["in_stock"] = any("InStock" in str(o.get("availability", "")) for o in offers)
    opts = []
    for sel in re.findall(r'<select[^>]*id="product_option_id\d+"[^>]*>(.*?)</select>', page, re.S):
        for o in re.findall(r"<option[^>]*>([^<]+)</option>", sel):
            o = html.unescape(o).strip()
            if o and not o.startswith("-") and "선택" not in o and o not in opts:
                opts.append(o)
    info["options"] = opts[:12]
    return info


def detail_pages(no, width=720, max_h=3000, limit=14):
    """상세 이미지(글자 포함)를 읽기 좋은 크기로 이어붙여 catalog/details/<번호>_<n>.jpg 로 저장 — 상품 설명 작성용"""
    import io
    from concurrent.futures import ThreadPoolExecutor
    from PIL import Image
    d = product_images(no)

    def load(u):
        try:
            req = urllib.request.Request(u, headers=UA)
            im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("RGB")
            return im.resize((width, int(im.height * width / im.width)))
        except Exception:  # noqa: BLE001
            return None
    with ThreadPoolExecutor(8) as ex:
        ims = [i for i in ex.map(load, d["detail"][:limit]) if i is not None]
    out_dir = CAT / "details"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob(f"{no}_*.jpg"):
        old.unlink()
    page, h, n = [], 0, 0

    def flush():
        nonlocal page, h, n
        if not page:
            return
        canvas = Image.new("RGB", (width, h), "white")
        y = 0
        for im in page:
            canvas.paste(im, (0, y))
            y += im.height
        n += 1
        canvas.save(out_dir / f"{no}_{n}.jpg", quality=72)
        page, h = [], 0
    for im in ims:
        while im.height > max_h:  # 아주 긴 이미지는 잘라서
            flush()
            page, h = [im.crop((0, 0, width, max_h))], max_h
            flush()
            im = im.crop((0, max_h, width, im.height))
        if h + im.height > max_h:
            flush()
        page.append(im)
        h += im.height
    flush()
    return n


def prune_details(days=45):
    import time as _t
    for f in (CAT / "details").glob("*.jpg"):
        if _t.time() - f.stat().st_mtime > days * 86400:
            f.unlink()


def product_images(no, refresh=False):
    """상품 이미지 {"main": 대표/추가 큰 이미지(글자 없는 상품컷), "detail": 상세페이지 이미지(연출컷, 글자 포함 가능)}"""
    f = CAT / "images" / f"{no}.json"
    if f.exists() and not refresh:
        d = json.loads(f.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {"main": d, "detail": []}
    page = get(f"{BASE}/product/detail.html?product_no={no}")
    main, detail = [], []
    for u in re.findall(r'((?:https?:)?//[^"\'\s]+/web/product/(?:big|extra/big)/[^"\'\s]+\.(?:jpg|jpeg|png))', page):
        u = absurl(u)
        if u not in main:
            main.append(u)
    for u in re.findall(r'(https?://[^"\'\s]*(?:imghost|openhost)\.cafe24\.com/[^"\'\s]+\.(?:jpg|jpeg|png))', page):
        if u not in detail:
            detail.append(u)
    d = {"main": main, "detail": detail, "info": parse_info(page)}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def contact_sheet(no):
    """상품 이미지 전체를 번호 붙인 한 장으로 (catalog/sheets/<번호>.jpg) — 사진 고를 때 확인용"""
    import io
    from PIL import Image, ImageDraw
    d = product_images(no)
    items = [("i", k, u) for k, u in enumerate(d["main"])] + [("d", k, u) for k, u in enumerate(d["detail"][:18])]
    w, cols = 260, 6
    rows = (len(items) + cols - 1) // cols or 1
    sheet = Image.new("RGB", (cols * w, rows * w), "#222")
    dr = ImageDraw.Draw(sheet)
    from concurrent.futures import ThreadPoolExecutor

    def load(u):
        try:
            req = urllib.request.Request(u, headers=UA)
            return Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=20).read())).convert("RGB")
        except Exception:  # noqa: BLE001
            return None
    with ThreadPoolExecutor(8) as ex:
        imgs = list(ex.map(load, [u for _, _, u in items]))
    for n, ((kind, k, u), im) in enumerate(zip(items, imgs)):
        if im is None:
            continue
        r = max(w / im.width, w / im.height)
        im = im.resize((max(w, int(im.width * r)), max(w, int(im.height * r))))
        left, top = (im.width - w) // 2, (im.height - w) // 2
        sheet.paste(im.crop((left, top, left + w, top + w)), ((n % cols) * w, (n // cols) * w))
        x, y = (n % cols) * w, (n // cols) * w
        dr.rectangle([x, y, x + 74, y + 30], fill="#000")
        dr.text((x + 6, y + 6), f"{kind}{k} {im.height}", fill="#ff0")
    (CAT / "sheets").mkdir(parents=True, exist_ok=True)
    sheet.save(CAT / "sheets" / f"{no}.jpg", quality=80)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            d = product_images(int(a), refresh=True)
            print(a, len(d["main"]), len(d["detail"]), d["info"], flush=True)
            contact_sheet(int(a))
            print("  details pages:", detail_pages(int(a)), flush=True)
    else:
        build_catalog()
        if (CAT / "details").exists():
            prune_details()
