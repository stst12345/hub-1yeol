# 모두의 도구함 (`hub.1yeol.com` 후보, 표시 이름은 중립 브랜드) — 쓰레드 `@o_fast82` 프로필 링크용 올인원 허브

쓰레드 `@o_fast82` 프로필 방문자가 한 화면에서 **돈 되는 금융 정보(`krfinanceman.com`)**와
**무료 웹서비스 28종 · 도움이 되는 블로그 7곳**으로 바로 이동하도록 만든 초경량 정적 허브 예요.

> 2026-12-29 추가: `딱말해 — 해지·거절 문장 조립기`(say.1yeol.com, `생활·업무 도구`, NEW) 카드 1개 추가 → 카드 34→35개.
> 2026-12-27 추가: `사주 1열 — 2027 신년운세`(saju.1yeol.com, `커뮤니티·테스트`, NEW) 카드 1개 추가 → 카드 33→34개.
> 2026-12-26 추가: `병원비노트`(med.1yeol.com, `돈·금융·복지`, NEW) · `맞춤법·단어 퀴즈`(spell.1yeol.com, `커뮤니티·테스트`, NEW) 카드 2개 추가 → 카드 31→33개.

> 2026-12-26 수정: 화면에 보이는 `1yeol` 문구를 모두 제거(중립 브랜드 `모두의 도구함` / EN `Tool Hub`, 카드 하단은 도메인 대신 `바로가기`·`블로그 보기`)하고,
> `운영 블로그` → `도움이 되는 블로그`(EN `Helpful Blogs`)로 변경. 카드가 실제로 이동하는 `*.1yeol.com` href URL은 그대로 유지.

- 완전 정적 HTML/CSS/JS — D1 · 서버 · API 키 · 외부 폰트 · 외부 라이브러리 **0개**
- 모바일 퍼스트(390px 기준) → 데스크톱 1120px 중앙 그리드(4열)
- 라이트/다크 자동(`prefers-color-scheme`) + 헤더 토글(수동 선택은 `localStorage`)
- KR ↔ EN 인라인 i18n + `/en/` 정적 페이지(hreflang) — 해외 방문자는 `/`에서도 브라우저 언어로 자동 EN
- 광고: 링크 버튼 사이 광고 **0개**. 하단 푸터 주석에만 AdSense 슬롯 가이드(`pub-3132562341790872`)

> ✅ **배포 완료 (2026-12-26)** — **https://hub.1yeol.com** (KR) · https://hub.1yeol.com/en/ (EN)
> GitHub `stst12345/hub-1yeol` (public · main) → Cloudflare Pages `hub-1yeol` (Git 연결, 빌드 명령 없음, 루트 `/`) → 커스텀 도메인 `hub.1yeol.com` active.
> 라이브 검증 28/28 PASS (`work/hub-1yeol-deploy/live-result.json`), 서치콘솔 사이트맵 제출 성공(2 URL)·`/` 색인 생성 요청 접수(2026-12-26).

## 폴더 구조

```
work/hub-1yeol/
├─ index.html        한국어 기본 페이지 (정적 링크 35개 + 상단 금융 추천 카드 2개)
├─ en/index.html     English 기본 페이지 (같은 styles.css · app.js 공유)
├─ styles.css        디자인·반응형·다크 테마
├─ app.js            언어 토글 · 테마 · 카테고리 필터 · 검색 (의존성 0)
├─ og-image.png      OG/Twitter 카드 이미지 1200×630
├─ robots.txt        sitemap 위치
├─ sitemap.xml       / 와 /en/ (hreflang alternate 포함)
└─ tools/
   ├─ build.py       ★ 단일 소스: 사이트 목록·문구 → index.html / en/index.html / sitemap.xml 생성
   ├─ og.html        OG 이미지 원본(1200×630 HTML) → og-image.png
   ├─ verify.py      Playwright 검증 + 스크린샷 (첨부 파일 생성)
   ├─ verify-result.json  검증 결과 (63 checks)
   ├─ link-check.json     DOM의 모든 외부 링크 curl 200 결과 (37/37)
   └─ screens/       검증용 추가 캡처(모바일 상단·EN·다크·필터 등)
```

첨부 미리보기(요청 경로):
- `attachments/2026-12-26/hub-preview-mobile-v2.png` — 390×844 모바일 전체 페이지(DPR 2)
- `attachments/2026-12-26/hub-preview-desktop-v2.png` — 1280×800 데스크톱 전체 페이지
(같은 폴더의 v1 파일 `hub-preview-mobile.png`·`hub-preview-desktop.png`은 2026-12-26 13:35 이전 수정 전 캡처)

## 화면 구성

1. **헤더(고정)** — `모두의 도구함`/`Tool Hub` 로고 · `KR | EN` 토글 · 다크 모드 버튼
2. **Hero (1순위 전환)**
   - 프로필 배너: `Threads @o_fast82`, `무료 도구 & 돈 되는 금융 정보`, `Threads @o_fast82 팔로우 ↗`
   - **금융 추천 카드 2개** (2026-12-26 `krfinanceman.com/feed/` RSS 최신 글 확인 후 반영)
     - ① 최신(2026-12-25): `2027년 1월부터 대출 또 막히나? DSR 소득산정·전세대출 보증 축소 총정리`
     - ② 핵심(2026-12-21): `실손보험 또 인상? 적자 구조 누가 만들었나?`
   - **`금융 정보 전체 보기 → krfinanceman.com`** 풀폭 CTA 버튼
   - 시즌 보조 링크: `연말정산 간소화 자료 제출 모르면 손해!` (2026-01-05 글, 12월 시즌용)
3. **디렉터리** — 제목 · 결과 수 · 검색 · 카테고리 탭 · 카테고리별 카드 그리드
   - 탭: `전체 35` / `돈·금융·복지 10` / `커뮤니티·테스트 9` / `생활·업무 도구 9` / `도움이 되는 블로그 7`
   - `돈·금융·복지`: tax(**추천**), cheongyak, salary, rent, car, apt, welfare, biz, lotto, med(**NEW**)
   - `커뮤니티·테스트`: sajang(**NEW**), pick, rank, room, type, play, grade, spell(**NEW**), saju(**NEW**)
   - `생활·업무 도구`: unit, focus, kw, pill, trend, text, qr, file, say(**NEW**)
   - `도움이 되는 블로그`: krfinanceman(**추천**), 01, 02, mukgomukgo, likelihood.tistory.com, v, b
   - 검색: 한/영 모두 매칭(예: `로또` → lotto, `lotto` → lotto, `세금 환급` → tax). 검색 중엔 자동으로 `전체` 탭으로 전환
4. **푸터** — 태그라인 · Threads/krfinanceman 링크 · 제휴 고지 · © 2026 모두의 도구함 · AdSense 슬롯 안내 주석

## 로컬 미리보기

```bash
cd work/hub-1yeol
python3 -m http.server 8787
# http://127.0.0.1:8787/      (한국어)
# http://127.0.0.1:8787/en/   (English)
```

## 고치기 (단일 소스 = `tools/build.py`)

```bash
python3 tools/build.py     # index.html · en/index.html · sitemap.xml 재생성
```

- 사이트 추가/수정: `SITES` 목록(이름·설명 ko/en·url·카테고리·아이콘·배지·검색 키워드)
- 상단 금융 추천 글: `FEATURED` (RSS 최신 글을 확인해 제목·URL·날짜 갱신), `SEASON_LINK`
- 화면 문구: `UI['ko']` / `UI['en']` (app.js의 `META`에도 제목·설명이 있으니 함께 수정)
- 카테고리: `CATS`
- 별도 HTML 직접 수정은 다음 빌드 때 덮어쓰이므로 `build.py`를 고칠 것.

## 배포 절차 (도메인 결정 후)

1. **도메인 확정 시 바꿀 곳** — `tools/build.py`의 `BASE = "https://hub.1yeol.com"` → 확정 도메인,
   `robots.txt`의 Sitemap URL, `tools/og.html` 하단 `hub.1yeol.com` 텍스트 → `python3 tools/build.py`
   → `python3 tools/verify.py`로 og-image.png 재생성. (index.html·en/index.html·sitemap.xml의 canonical/OG URL도 자동 반영)
2. **Cloudflare Pages 연결** (기존 관례대로)
   - (A) GitHub 저장소 새로 만들어 push → Pages 프로젝트가 그 저장소 빌드(빌드 명령 없음, 출력 디렉터리 `/`)를 바라보게 하고 커스텀 도메인 연결
   - (B) 또는 `wrangler pages deploy work/hub-1yeol --project-name=hub-1yeol` 로 직접 업로드 후 커스텀 도메인(`hub.1yeol.com` CNAME) 연결
   - 두 경우 모두 배포 폴더에 `tools/`는 올라가도 무해(정적 파일)하나, 원하면 `.assetsignore`/업로드 제외 가능
3. 배포 후: `curl -I` 로 `/`·`/en/`·`og-image.png`·`sitemap.xml` 200 확인 → 서치콘솔에 `sitemap.xml` 제출
4. `1yeol.com` 루트로 확정되면 루트 `index.html`로 올리고 기존 루트 페이지가 있는지 먼저 확인할 것.

### AdSense (새 슬롯 발급 전)

- `<meta name="google-adsense-account" content="ca-pub-3132562341790872">` 만 넣어 두었고, **광고 스크립트·슬롯은 로드하지 않음**(버튼 사이 광고 0개 원칙).
- 푸터 하단에만 붙일 경우 `index.html`(및 `en/index.html`)의 `<!-- [AdSense 자리 안내] ... -->` 주석을 풀고 `SLOT_ID`를 새 슬롯 ID로 교체.
  이 주석은 `tools/build.py`의 `page()` 끝부분에도 있으니 빌드로 다시 생성할 때도 유지됨.
- 슬롯 ID 원문·스니펫은 `knowledge/adsense-slots.md` 참고.

## 2026-12-26 검증 결과 (문구 수정 v2)

- **링크 200**: DOM에 들어 있는 외부 링크 37개 고유 URL 전부 `curl -L` **HTTP 200** (`tools/link-check.json`, 2026-12-26 카드 2개 추가 후 재수집)
  — 무료 웹서비스 26곳 + 블로그 7곳(중복 제외) + krfinanceman 글 3편 + Threads 프로필(→ threads.com 200)
- **Playwright 자동 검증 63/63 통과** (`tools/verify.py`, 결과 `tools/verify-result.json`)
  - 화면에 보이는 `1yeol` 텍스트 0건(모바일·데스크톱·EN·`/en/` 모두 `document.body.innerText` 기준), `운영 블로그` 문구 0건
  - 카드가 실제로 이동하는 `*.1yeol.com` 링크 31개(기존 29 + med·spell)
  - 모바일 390×844: 카드 33개·그룹 4개 렌더, 가로 스크롤 없음
  - 필터: `커뮤니티·테스트` → 8개/그룹 1개, `돈·금융·복지` → 10개, aria-selected 동기화
  - 검색: `로또` → 1개(lotto), `세금 환급` → 1개(tax), `lotto`(영문) → 1개, 없는 검색어 → 빈 결과 + 초기화 버튼 → 33개 복귀
  - KR→EN: html lang·title·h1·탭·카드명·카운트·placeholder·localStorage 반영, 새로고침 후 유지, KR 복귀
  - 테마 토글: `light` ↔ `dark`(배경 rgb 변경 확인)
  - **콘솔 에러 0 · 페이지(JS) 에러 0** (모바일/데스크톱/`/en/` 모두)
  - 데스크톱 1280×800: 카드 33개, 그리드 4열, 가로 스크롤 없음
  - `/en/`: 기본 EN, CSS/JS 로드 정상, 콘솔 에러 0
- OG 이미지 1200×630 생성, 파비콘은 인라인 SVG 데이터 URI(요청 0회)

### 검증 재실행 메모

이 환경의 Chromium은 `/workspace/.libs`의 라이브러리가 필요하다:

```bash
LD_LIBRARY_PATH=/workspace/.libs/usr/lib/x86_64-linux-gnu python3 tools/verify.py
```

## 남은 일 / 결정 대기

- [x] 배포 도메인 확정: `hub.1yeol.com` → GitHub push·Cloudflare Pages 연결·커스텀 도메인·서치콘솔 제출 완료 (2026-12-26)
- [ ] (선택) AdSense 새 슬롯 발급 시 푸터 주석 풀어 슬롯 삽입
- [ ] (선택) 쓰레드 바이오 링크에 이 URL 연결
