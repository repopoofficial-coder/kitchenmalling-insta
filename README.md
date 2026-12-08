# 키친몰링 인스타그램 반자동 업로드

Claude가 만든 카드뉴스를 매일 아침 텔레그램으로 받아보고, **[승인]** 버튼을 누르면 인스타그램에 자동 게시됩니다.

```
posts/*.json ──(제작 세션: generator/build.py)──▶ media/<게시물ID>/01.jpg …
                                                        │
매일 09:00  daily-preview.yml ── 텔레그램 미리보기 + [승인][보류][수정요청]
10분마다    poll-approvals.yml ── 버튼 확인 → 승인 시 인스타그램 캐러셀 게시 → 링크 회신
매월 1일    refresh-token.yml ── 인스타그램 토큰 갱신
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
| `IG_TOKEN` | ✅ | 인스타그램 장기 액세스 토큰 (Instagram 로그인 API) |
| `IG_USER_ID` | 선택 | 인스타그램 계정 ID (없으면 자동 조회) |
| `GH_PAT` | 권장 | Secrets 쓰기 권한 GitHub 토큰 — 있으면 인스타 토큰을 매월 자동 교체 |

## 텔레그램 사용법
- **✅ 승인** → 바로 인스타그램에 게시, 링크 회신 (승인 후 최대 10여 분 소요)
- **⏸ 보류** → 오늘은 건너뜀. 나중에 같은 메시지의 [승인]을 누르면 게시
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
