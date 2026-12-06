# 기우뚱탑 App Store 출시 반영 — 검증 근거 (g06)

Base: origin/main = 83e52cfc45add4871bedd3ac939de0726a237a4a (2026-11-29 저널 발행 커밋)
Worktree: /Users/davy.kim/.claude/worktrees/tottertop-rest/room-c95f-bb931e
Branch: feature/room-c95f/bb931e (이 브랜치에서 커밋, push 안 함)
삭제 파일: 0 (전부 M)

## 전문
- 방장(Matt) 확인: KR·US·범용 Apple 링크 모두 HTTP 200 (제 셸은 네트워크 차단이라 직접 확인 불가).
- 방장 지시 반영: ① Apple 글리프 &#63743; 제거(텍스트 CTA) ② 한국어 문구 자연스럽게 ③ 11-10 기존 저널 본문 변경 제외(홈 별도 섹션+공유 주소) ④ 범용 URL 리다이렉트 단정 주석 금지.

## App Store 링크 (games.json app_store_id = 6833187967, 단일 소스)
- ko → https://apps.apple.com/kr/app/id6833187967
- 그 외 11개 언어 → https://apps.apple.com/app/id6833187967 (스토어프런트 해석은 Apple 에 위임, 출처 주석에 단정 없음)
- 홈 구조: hero 에 store CTA + 배지(→#app-store) / 별도 출시 섹션 `<section class="section release" id="app-store">` (제목·본문·store CTA). → 12개 언어 홈 첫 화면에서 출시가 읽힘.
- 공유 주소: https://tottertop.ipe.rest/#app-store (및 /ko/#app-store … 언어별)
- VideoGame JSON-LD 에 installUrl 추가.

## 바뀐 파일 (게이트 GREEN)
- 소스: games.json(app_store_id·pages_updated=2026-12-07·asset_version=20261207a), scripts/build_site.py, assets/site.css(.btn.store·.badge a), tests/test_build_site.py(AppStoreReleaseTests)
- 콘텐츠: content/i18n/*.json 12개 — status_badge·hero_note·fact4·fact5·home_desc·store_cta·release_h·release_p
- 생성물: index.html·404.html·*/index.html·sitemap.xml·llms.txt 재생성(402파일)
- 건드리지 않음: content/journal/**(11-10 글 포함 소스 무변경), content/pages/**(privacy/terms), ops/**, GA4.

## 돌린 검증
- python3 scripts/kit_lock.py check → OK (v0.9.3)
- python3 scripts/build_site.py --check → sources OK (12 langs, 402 files)
- python3 -m unittest discover -s tests → OK (106 tests)
- bash scripts/check.sh → GREEN (sitemap: OK — 264 URL)
- 12개 언어 홈: hero+release 섹션 store CTA 2개, #app-store 앵커 1개, 배지 링크, glyph 없음, 'Coming soon'/Android 문구 없음
- 11-10 저널 게시물: 본문 무변경 — 바뀐 것은 공용 푸터 배지·asset 버전 2줄뿐(git diff로 확인)

## 로컬 렌더(320/375/768/1280) 재현 (내 샌드박스는 소켓 bind 차단 → 서버 직접 못 띄움)
  cd /Users/davy.kim/.claude/worktrees/tottertop-rest/room-c95f-bb931e
  python3 -m http.server 8199 --bind 127.0.0.1   # http://127.0.0.1:8199/  ·  /ko/  /ja/ …
  npx playwright screenshot --viewport-size=375,812 http://127.0.0.1:8199/ home-375.png
  폭 320/375 → @media(max-width:420px) / 768 → max-width:760px / 1280 → 2단 hero. CTA·버튼 고정폭 없음(줄바꿈).

## 남은 것 / Iris 검수 대상(브랜드 문구 경로)
- 배지 status_badge / release_h / release_p / hero_note / fact4 / fact5 / store_cta — content/i18n/<lang>.json (12개 언어)
