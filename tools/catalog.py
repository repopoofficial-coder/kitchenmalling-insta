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


def product_images(no, refresh=False):
    """상품 상세의 대표/추가 큰 이미지 URL 목록 (글자 없는 상품컷 위주)"""
    f = CAT / "images" / f"{no}.json"
    if f.exists() and not refresh:
        return json.loads(f.read_text(encoding="utf-8"))
    page = get(f"{BASE}/product/detail.html?product_no={no}")
    urls = []
    for u in re.findall(r'((?:https?:)?//[^"\'\s]+/web/product/(?:big|extra/big)/[^"\'\s]+\.(?:jpg|jpeg|png))', page):
        u = absurl(u)
        if u not in urls:
            urls.append(u)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(urls, ensure_ascii=False, indent=1), encoding="utf-8")
    return urls


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            print(a, product_images(int(a), refresh=True))
    else:
        build_catalog()
