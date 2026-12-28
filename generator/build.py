"""게시용 이미지 빌드: posts/*.json -> media/<id>/NN.jpg (+ caption.txt)

인스타그램 API는 JPEG(8MB 이하)만 받으므로 PNG 렌더 결과를 JPEG로 변환해 media/ 에 저장한다.
media/ 폴더는 저장소에 커밋되어 공개 URL(raw.githubusercontent.com)로 인스타그램이 읽어간다.

사용법:
  python generator/build.py              # 아직 빌드 안 된 게시물 전부
  python generator/build.py --all        # 전부 다시 빌드
  python generator/build.py posts/2027-01-05_stainless-pot.json
"""
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from render import render  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "media"


def source_hash(post_path):
    """게시물 JSON + 템플릿/생성기 코드가 바뀌면 다시 빌드"""
    import hashlib
    h = hashlib.sha1(Path(post_path).read_bytes())
    for f in sorted((ROOT / "generator").rglob("*")):
        if f.is_file() and f.suffix in (".py", ".html", ".css"):
            h.update(f.read_bytes())
    return h.hexdigest()


def already_published(post_path):
    """이미 인스타에 올라간 게시물은 템플릿이 바뀌어도 다시 만들지 않는다"""
    import json
    s = ROOT / "state" / "posts" / (Path(post_path).stem + ".json")
    try:
        return json.loads(s.read_text(encoding="utf-8")).get("status") == "published"
    except Exception:  # noqa: BLE001
        return False


def build(post_path, force=False):
    post_path = Path(post_path)
    dest = MEDIA / post_path.stem
    stamp = dest / ".source_hash"
    if not force and any(dest.glob("*.jpg")) and already_published(post_path):
        return []
    sh = source_hash(post_path)
    if not force and stamp.exists() and stamp.read_text().strip() == sh and any(dest.glob("*.jpg")):
        return []
    with tempfile.TemporaryDirectory() as tmp:
        pngs = render(post_path, tmp)
        dest.mkdir(parents=True, exist_ok=True)
        for old in dest.glob("*.jpg"):
            old.unlink()
        out = []
        for p in pngs:
            j = dest / (p.stem + ".jpg")
            Image.open(p).convert("RGB").save(j, "JPEG", quality=92, optimize=True)
            out.append(j)
        (dest / "caption.txt").write_text((Path(tmp) / post_path.stem / "caption.txt").read_text(encoding="utf-8"), encoding="utf-8")
    try:  # 릴스용 영상 (피드에는 숨기고 릴스 탭에만 게시)
        from reel import make_reel
        make_reel(dest)
    except Exception as e:  # noqa: BLE001
        print("릴스 영상 생성 실패:", post_path.stem, e)
    stamp.write_text(sh)
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--all" in sys.argv
    targets = args or sorted((ROOT / "posts").glob("*.json"))
    built = []
    failed = []
    for t in targets:
        try:
            files = build(t, force=force or bool(args))
        except Exception as e:  # noqa: BLE001  한 게시물이 실패해도 나머지는 계속
            import traceback
            traceback.print_exc()
            failed.append(Path(t).stem)
            continue
        if files:
            built.append(Path(t).stem)
            print(f"built {Path(t).stem}: {len(files)} slides")
    (ROOT / ".built.txt").write_text("\n".join(built))
    if failed:
        print("실패:", ", ".join(failed))
        sys.exit(1)
