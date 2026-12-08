# 키친몰링 인스타그램 콘텐츠 제작 가이드 (월간 제작 세션용)

이 문서는 매월 콘텐츠를 만드는 Claude 세션이 따르는 규칙이다. 결과물은 `posts/*.json` 이고, push 하면
GitHub Actions(`build-media.yml`)가 홈페이지 사진을 받아 카드뉴스 JPEG 를 만들고 텔레그램으로 알린다.

## 1. 계정과 톤
- 계정 @kitchen.malling · 프로필 "키친몰링 | 요리 초보의 주방" · 쇼핑몰 kitchenmalling.com
- 화자: **요리 초보인 에디터** 1인칭. 직접 써보고 실패도 해본 친구처럼.
- 본문: "~해요/~답니다" + 구어체 괄호 혼잣말 ("(알고싶지않았음)"). 문장 끝 이모지 1개 정도 (😭 👍 🤗 😎 ✨ 🚫).
- 표지 헤드라인: 밈·반전·질문형 ("왜 내 프라이팬만 눌러붙을까?"). 소제목: 짧은 명령/감탄 ("센불 예열은 금물!").
- 구체적인 숫자 (중불 1~2분, 220방 사포, SUS 304, 거주 인원 x2).
- 살림 백서 마무리는 항상 "그럼 오늘도 다같이 즐겁게 요리 해봐요🤗" (템플릿이 자동 삽입).
- **사실만**: 관리법·사용법은 일반적으로 알려진 안전한 방법만. 제품 스펙(소재, 용량, 구성, 인덕션 여부)은 상품명·상세에 있는 것만 쓴다. 불확실하면 쓰지 않는다.

## 2. 월간 일정
| 시리즈 | 주기 | 장수 | 게시물 ID 예 |
|---|---|---|---|
| 요리 초보의 살림 백서 #N (관리법·꿀팁·사용법) | 2~3일 간격 순환 | 7 | `2027-01-05_salim-xxx` |
| 그릇 구매 공식 vol.N (고르는 법) | 월 1회 (살림 백서 자리에 편입) | 7 | `2027-01-12_formula-xxx` |
| 이번 주 에디터 픽 #N | 매주 금요일 | 5 | `2027-01-08_pick-xxx` |
| N월의 유용한 키친몰링 (에디터's pick 3) | 매월 말일 | 6 | `2027-01-31_best3-january` |
- 한 달 약 15~18건. 같은 날 2건 금지. `publish_at` 은 `YYYY-MM-DDT19:00:00+09:00`.
- 게시물 ID(파일명) ≤ 40자, 영문 소문자·숫자·하이픈. 텔레그램 버튼 데이터 길이 제한 때문.
- 시리즈 번호는 `posts/` 의 마지막 번호에 이어서. 이미 다룬 주제(아래 8번 목록 + posts/)는 반복하지 않는다.
- 계절·시기 이슈를 반영 (1월 새해 주방 정리, 2월 설 명절, 5월 가정의 달, 여름 보관, 김장철 등).

## 3. 이미지 규칙
- 표지·문제 제기·마무리: 오리지널 마스코트만 (`pot` 냄냄이 / `board` 도마리 / `pan` 팬팬이, 표정 `happy|cry|shock|cool`). 주제에 맞는 캐릭터 선택.
- 본문 사진·추천템: **키친몰링 홈페이지 상품 사진만** (자사 촬영, 편집 허용).
  - `{"product": 상품번호, "i": 0}` → 대표/추가 상품컷(글자 없음, 정사각)
  - `{"product": 상품번호, "d": 3}` → 상세페이지 연출컷 (글자가 들어간 컷이 많음 → 컨택트시트로 확인 후 사용)
  - `"pos": "center 30%"` 로 자르는 위치 조정
- 사진 고르기: `catalog.yml` 을 상품번호로 실행하면 `catalog/sheets/<번호>.jpg` (i0, i1… d0, d1… 번호가 찍힌 한 장)가 생긴다. 이걸 보고 고른다.
- 방송 캡처, 웹툰, 타사 캐릭터, 인물 사진, 출처 모를 짤 **금지**.
- 마지막 장은 항상 `{"type": "cta", "image": {"src": "../assets/cta_ocean.png"}}` (담당자 직접 촬영).

## 4. 템플릿 (슬라이드 type)
살림 백서 7장: `cover` → `problem` → `point`×3 → `closing` → `cta`
- cover: `label`("요리 초보의 살림 백서 #12"), `mascot`, `expr`, `sub`(2줄), `head`(2줄)
- problem: `title`, `body`, `mascot`, `expr`
- point: `num`, `title`(짧게, 15자 이내), `image`, `body`(3줄)
- closing: `title`, `body`, `say`(말풍선), `mascot`, `expr`
구매 공식 7장: `formula_cover`(`image`,`l1`,`l2`,`l3`,`sub`) → `formula_title`(`title`,`sub`,`question`,`body`) → `formula_q`×3(`num`,`title`,`body`,`image`,`image2`) → `formula_end`(`image`,`title`,`body`) → `cta`
에디터 픽 5장: `pick_cover`(`label`,`name`,`price`,`image`,`expr`) → `point`×2 → `pick_for`(`title`,`items`[3],`image`) → `cta`
월간 6장: `month_cover`(`month`,`image`,`sub`,`tags`[3]) → `month_item`×3(`num`,`price`,`name`,`image`,`image2`,`body`) → `month_close`(`image`,`title`,`body`) → `cta`
- 텍스트 서식: `**굵게**`, `__밑줄__`, 줄바꿈 `\n`. 본문 3줄 이내, 한 줄 30자 안팎.

## 5. 캡션
- 첫 줄 후킹 + 핵심 요약(✔️ 또는 1️⃣2️⃣3️⃣) + 저장 유도(📌) + 사진 속 상품명 + 해시태그 8~10개
- 고정 해시태그: `#키친몰링` + 시리즈 태그(`#요리초보의살림백서` `#그릇구매공식` `#에디터픽` `#월간키친몰링`)
- 가격은 `catalog/products.json` 기준. 쿠폰·할인 약속은 담당자 확인 전 쓰지 않는다.

## 6. 게시물 JSON 공통 필드
```json
{"id": "...", "series": "살림 백서|그릇 구매 공식|주간 에디터 픽|N월의 유용한 키친몰링",
 "category": "관리법|꿀팁|사용법|고르는 법|추천템|월간 베스트3",
 "publish_at": "2027-01-05T19:00:00+09:00", "draft": false,
 "products": [{"name": "...", "url": "https://www.kitchenmalling.com/product/detail.html?product_no=..."}],
 "slides": [...], "caption": "..."}
```

## 7. 작업 순서 (월간 세션)
1. `git pull` → `feedback/*.md`(텔레그램 수정요청) 확인·반영, `state/status.json` 으로 지난달 게시·보류 확인
2. `catalog/products.json` 에서 상품 선정 (최근 번호 = 신상품 우선, 카테고리 고르게)
3. 선정 상품번호로 `catalog.yml` 실행 → `catalog/sheets/` 확인 → 사진 선택
4. `posts/*.json` 작성 → push → `build-media.yml` 완료 대기 → `git pull` 후 `media/` JPEG 를 직접 열어 검수(글자 넘침, 사진 잘림, 오타)
5. 문제 있으면 수정 push. 끝나면 이 문서 8번 목록에 주제 추가

## 8. 다룬 주제 (반복 금지)
기존 계정: 프라이팬 눌어붙음, 칼 관리, 도마 고르기, 나무도마 관리, 조리도구 얼룩 제거, 전자레인지 용기, 스텐 등급(304/316), 다기 고르기, 밀폐용기 냄새, 식기세척기 가능 여부, 그릇 구매 공식 vol.1(얼마나)·vol.2(무슨 그릇), 9월 에디터 pick
자동화 이후: (posts/ 폴더 참고)
