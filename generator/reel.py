"""카드뉴스 슬라이드 → 릴스 영상(9:16, 1080x1920 MP4)

- 각 장 3초, 장 사이 0.5초 크로스페이드, 위아래는 같은 장을 흐리게 깔아 채움
- assets/music/*.mp3 (또는 .m4a)가 있으면 그중 하나를 배경음악으로 넣고, 없으면 무음 트랙
  (인스타그램 앱의 음악 라이브러리 곡은 API로 넣을 수 없어서, 앱에서 나중에 추가/교체한다)

python generator/reel.py media/<게시물ID>   → media/<게시물ID>/reel.mp4
"""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
SEC, FADE = 3.0, 0.5


def frame(slide_path, out):
    im = Image.open(slide_path).convert("RGB")
    s = max(W / im.width, H / im.height)
    bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    fg = im.resize((W, int(im.height * W / im.width)))
    bg.paste(fg, (0, (H - fg.height) // 2))
    bg.save(out, quality=92)


def pick_music(seed):
    tracks = sorted([*(ROOT / "assets" / "music").glob("*.mp3"), *(ROOT / "assets" / "music").glob("*.m4a")])
    if not tracks:
        return None
    return tracks[int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(tracks)]


def make_reel(media_dir, max_slides=10):
    media_dir = Path(media_dir)
    slides = sorted(media_dir.glob("[0-9][0-9].jpg"))[:max_slides]
    if not slides:
        return None
    out = media_dir / "reel.mp4"
    n = len(slides)
    total = n * SEC - (n - 1) * FADE
    with tempfile.TemporaryDirectory() as tmp:
        frames = []
        for k, s in enumerate(slides):
            f = Path(tmp) / f"f{k:02d}.jpg"
            frame(s, f)
            frames.append(f)
        args = ["ffmpeg", "-y", "-loglevel", "error"]
        for f in frames:
            args += ["-loop", "1", "-t", str(SEC), "-framerate", "30", "-i", str(f)]
        music = pick_music(media_dir.name)
        if music:
            args += ["-stream_loop", "-1", "-i", str(music)]
        else:
            args += ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
        chains, last = [], "[0:v]"
        for k in range(1, n):
            lbl = f"[x{k}]"
            chains.append(f"{last}[{k}:v]xfade=transition=fade:duration={FADE}:offset={k * (SEC - FADE)}{lbl}")
            last = lbl
        vf = ";".join(chains) + (";" if chains else "") + f"{last}format=yuv420p[v]"
        af = f"[{n}:a]atrim=0:{total},afade=t=out:st={max(total - 1.5, 0)}:d=1.5[a]"
        args += ["-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", "30",
                 "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-t", str(total), str(out)]
        subprocess.run(args, check=True)
    return out


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(make_reel(d))
