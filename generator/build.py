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


def build(post_path, force=False):
    post_path = Path(post_path)
    dest = MEDIA / post_path.stem
    if dest.exists() and not force and any(dest.glob("*.jpg")):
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
    return out


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--all" in sys.argv
    targets = args or sorted((ROOT / "posts").glob("*.json"))
    for t in targets:
        files = build(t, force=force or bool(args))
        if files:
            print(f"built {Path(t).stem}: {len(files)} slides")
