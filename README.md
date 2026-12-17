# 키친몰링 인스타그램 반자동 업로드

Claude가 만든 카드뉴스를 매일 아침 텔레그램으로 받아보고, **[승인]** 버튼을 누르면 인스타그램에 자동 게시됩니다.

```
posts/*.json ──(제작 세션: generator/build.py)──▶ media/<게시물ID>/01.jpg …
                                                        │
매일 09:00  daily-preview.yml ── 텔레그램 미리보기 + [승인][보류][수정요청] + 네이버 블로그 글 메일(blog/)
상시 대기    poll-approvals.yml ── 예정 시각(publish_at)이 되면 승인 없이 자동 게시 + 텔레그램 버튼 처리
(수동)      check-instagram.yml ── 토큰·계정 연결 확인 (게시 안 함)
```

## 폴더 구성
| 폴더 | 내용 |
|---|---|
| `posts/` | 게시물 1건 = JSON 1개 (슬라이드 문구, 사진, 캡션, 게시 예정일 `publish_at`) |
| `media/` | 게시용 JPEG (인스타그램이 이 공개 주소에서 이미지를 가져감) |
| `generator/` | 이미지 생성기 (템플릿, 마스코트, 렌더러) — Claude 제작 세션에서 사용 |
| `assets/` | 상품 사진, 고정 팔로우 이미지 |
| `bot/` | 텔레그램 승인 봇 + 인스타그램 게시 (표준 라이브러리만 사용) |
| `state/` | 발송·게시 상태 기록 (자동 커밋) |
| `feedback/` | 텔레그램 [수정요청] 메모 → 다음 제작 때 반영 |

## GitHub Secrets (Settings → Secrets and variables → Actions)
| 이름 | 필수 | 설명 |
|---|---|---|
| `TG_BOT_TOKEN` | ✅ | BotFather 가 준 봇 토큰 |
| `TG_CHAT_ID` | ✅ | 봇에게 `/start` 를 보내면 알려주는 채팅 ID |
| `IG_TOKEN` | ✅ | Meta 앱 "Instagram API – 통합 로그인(Unified login)"의 시스템 사용자 액세스 토큰(SUAT, 만료 없음) |
| `MAIL_USER` / `MAIL_PASS` / `MAIL_TO` | 블로그 메일 | 보내는 Gmail 주소 / Gmail 앱 비밀번호 / 받는 주소 |
| `IG_USER_ID` | ✅ | 인스타그램 프로페셔널 계정 ID (17841로 시작하는 숫자) |

## 텔레그램 사용법
- 아무것도 안 누르면 → **예정 시각(기본 19:00)에 자동 게시**, 링크 회신
- 게시할 때 같은 내용의 **릴스(9:16 슬라이드 영상)** 도 함께 올림 — `share_to_feed=false` 라 프로필 피드 격자에는 안 보이고 릴스 탭에만. 영상은 `media/<ID>/reel.mp4`, 배경음악은 `assets/music/` (없으면 무음)
- **🚀 지금 게시** → 바로 게시
- **⏸ 보류** → 자동 게시 취소. 나중에 같은 메시지의 [🚀 지금 게시]로 게시
- **✏️ 수정요청** → 고칠 내용을 답장으로 보내면 `feedback/` 에 저장
- `/next` 앞으로 7일 일정 · `/send <게시물ID>` 미리보기 다시 받기 · `/start` 채팅 ID 확인

## 게시물 JSON 예시
```json
{
  "id": "2027-01-05_stainless-pot",
  "series": "살림 백서",
  "publish_at": "2027-01-05T19:00:00+09:00",
  "draft": false,
  "slides": [{"type": "cover", "...": "..."}, {"type": "cta", "image": {"src": "../assets/cta_ocean.png"}}],
  "caption": "..."
}
```
`draft: true` 인 게시물은 발송되지 않습니다.

## 제작 (Claude 세션)
```bash
pip install -r requirements.txt && playwright install chromium   # 한글 폰트(Noto Sans CJK KR) 필요
python generator/build.py            # 새 게시물만 빌드
python generator/build.py --all      # 전체 다시 빌드
```
