# AGENTS.md — tottertop-rest (기우뚱탑 인트로 사이트 · 공통 지침)

Codex · Claude · 그 밖의 코딩 에이전트가 이 레포에서 일할 때 지키는 규칙. **사실만** 적는다 — 코드·스크립트를 직접 열어 확인한 내용이며 추측을 쓰지 않는다. 명령은 그대로 복사해 돌릴 수 있는 꼴로 적는다.

## 이 레포가 무엇인가
- **기우뚱탑(Tottertop, F-026)** iOS 게임의 공개 인트로 사이트. 정적 사이트(빌드 시 생성), **Python 3.8+ 표준 라이브러리만** 사용(서드파티 의존성 없음).
- 공개 주소 `https://tottertop.ipe.rest` — GitHub Pages, 저장소 루트의 `CNAME` 이 이 도메인이다. 리모트는 공개 레포 `blessu76/tottertop-rest`.
- 배포는 `.github/workflows/deploy.yml` 이 `main` push 때 돈다(그린 게이트 → 사이트 취합 → Pages 배포).

## 이름·도메인·운영자 — 정본은 한 곳
- `games.json` 이 **유일한 정본** — 게임 이름(`name`/`name_ko`), `domain`, `platforms`(지금 `["iOS"]`), `app_store_id`, `operator`, `email`, `langs`(12개), `theme_color`, `asset_version`.
- 루트 `CNAME` 은 `games.json` 의 `domain` 과 같아야 한다(빌드·검사가 확인).
- 2026-11-09 스토어 이름 충돌로 「틸트타워」→ 「Tottertop」으로 바뀐 이력이 `_note` 에 있다. 이름을 바꾸려면 `games.json` 한 곳만 고친다.

## 생성물은 손으로 고치지 않는다
- 손으로 쓴 원본: `content/`(`i18n/<lang>.json`, `pages/<lang>/*.md`, `journal/<slug>.<lang>.md`), `games.json`, `assets/site.css`·`assets/site.js`, `scripts/`, `tests/`, `ops/`.
- 빌드가 만드는 것(손대지 않는다): 루트 `index.html`, 언어 폴더(`/ko/` `/ja/` … `/tr/`), `contact/`, `privacy/`, `terms/`, `journal/`(`index.html`·`<slug>/`·`feed.xml`), 폐기 언어 URL 리다이렉트(`/pt` `/zh` `/ar` `/hi/` `/ru/`), `releases/`, `sitemap.xml`, `robots.txt`, `llms.txt`, `404.html`, `assets/ipe-lang.js`.
- 무언가를 바꾸려면 `content/` 원본을 고치고 `python3 scripts/build_site.py` 로 다시 만든다. 생성물만 고치면 `check.sh` 의 「빌드 최신」 단계에서 실패한다.

## 언어 — 12개
- `en`(루트)·`ko`(`/ko/`)는 원문, 나머지 `ja zh-Hant es pt-BR fr de id th vi tr` 는 영어 원문의 AI 번역(페이지마다 「AI 번역」 표시 + 원문 링크).
- 번역 원본: `content/i18n/<lang>.json`, `content/pages/<lang>/{contact,privacy,terms}.md`. en/ko 아닌 페이지는 front matter 에 `translation_of: en|ko` 가 있어야 한다.
- 언어는 **통째로만** 생성된다 — 한 언어 파일이 일부만 있으면 빌드가 오류로 멈춘다. `bash scripts/check.sh --all-langs` 로 모든 언어가 갖춰졌는지까지 확인한다.
- 폐기 언어(`pt·zh·ar·hi·ru`) URL 은 리다이렉트 페이지만 생성되고(noindex) 사이트맵에는 안 들어간다.

## 사이트 문구의 정본
- 사이트 문구·기획·결정 문서의 정본은 `_ipe/foundry/F-026_tiltower/`(및 그 아래 `web/`). 이 레포의 README/주석과 어긋나면 그쪽을 확인한다.
- `content/pages/<lang>/contact.md` 의 스토어 안내 문구는 앱의 실제 App Store 출시 상태를 따른다 — 고치기 전에 앱이 스토어에 올라갔는지 확인한다.

## GA4 — 보류 (Davy 결정 대기)
- **공개 `origin/main` 에는 GA4(Google Analytics 4)가 들어 있지 않다.** `build_site.py` 에도 `gtag`·측정 ID가 없고, 생성된 어떤 페이지에도 삽입되지 않는다(`git grep -n "googletagmanager\|gtag(" origin/main -- ':!AGENTS.md' ':!README.md'` → 0건).
- GA4 삽입 커밋(`build_site.py` 의 `GA_ID`/`gtag_script()`, 공개 도메인에서만 실리는 가드)은 방 그룹 브랜치 `feature/room-c95f_base`(`61e5e1e`·`907a8a9`)에만 있고 **의도적으로 main 에서 뺀 보류 상태**다(Davy 결정 대기). main 에 넣으려면 운영자 결정이 먼저다.
- 나중에 GA4 를 main 에 넣게 되면: 측정 ID는 회사 공용(`ipe.rest` 와 같은 속성)이고 게임마다 새 ID 를 만들지 않는다. 공개 도메인(`tottertop.ipe.rest`, 선택적 `www`)에서만 싣고 localhost·프리뷰에서는 아무것도 보내지 않는다. 이때 처리방침 2절·`llms.txt` 도 함께 고친다.

## 저널 (하루 한 편 · 12개 언어)
- 원고: `content/journal/<slug>.<lang>.md` — 슬러그 하나를 12개 언어판이 공유한다. 각 파일 front matter: `title`(≤60) · `description`(≤200) · `published`(**KST** `2026-12-09T15:30+09:00`) · `copy_review: iris YYYY-MM-DD`(필수 · 카피 검수 게이트) · 선택 `updated` · `excerpt`(≤200, 없으면 description).
- **한 언어라도 빠지거나 `copy_review` 가 없으면 빌드 실패**(킷 `journal.check_post`). 오늘(KST)보다 미래 날짜 글은 검증만 되고 어디에도 생성되지 않는다(날짜 게이트).
- `/journal/`·`/ko/journal/`·`/journal/<slug>/`·`feed.xml`·메인 최신 글 카드·사이트맵·`llms.txt` 는 `build_site.py` 가 모두 생성한다 — 손으로 고치지 않는다.
- 발행은 **자동**이 기본: 큐(`~/.ipe/queue/tottertop/<NN-name>/`, 레포 밖) → `ops/slot_gate.py`(launchd, 15분마다) → `ops/publish_next.py`. 자세한 건 README 「Daily journal publishing」 절.

## 비공개 킷 ipe_web_kit
- 소스를 이 레포에 커밋하지 않는다(이 레포는 공개). `vendor/ipe_web_kit.lock`(tag·commit·manifest_sha256)만 커밋한다.
- 설치: `python3 scripts/kit_lock.py sync --kit <킷 클론>` — 태그 `v0.9.3`(commit `3bedbb9b`)로 고정되어 있다.
- 킷을 올리려면 킷 클론에서 `--update --tag vX.Y.Z` 로 lock 을 다시 쓰고 `scripts/check.sh` → 커밋. **킷 원본(`vendor/<키트>/`)은 읽기만 한다 — 고칠 점이 보이면 고치지 말고 수정 제안(파일·줄·이유)을 남긴다.**
- CI 는 `.github/actions/ipe-web-kit`(읽기 전용 deploy key `IPE_WEB_KIT_DEPLOY_KEY`)로 lock 의 commit 을 받아 설치·검증한다.

## 작업 규칙
- 커밋 전 **반드시** `bash scripts/check.sh` → 마지막 줄 `GREEN`. (`check.sh` 5단계: ⓪ 킷 lock → ① 소스 검증 → ② 단위 테스트 → ③ 빌드 최신 → ④ 사이트맵.)
- **UI 배포 전 필수 절차** — 레이아웃·CSS·문구가 바뀌면 배포 전에 Playwright 로 **320·375·768·1280px** 실제 렌더를 확인한다. 캐시 버스팅(`?v=`)을 붙이고 검수 근거(스크린샷 경로·날짜)를 기록한다.
- `/releases/` 는 언어별 홈으로 보내는 리다이렉트다 — 릴리즈 노트는 앱 안에서만 관리하고 웹에는 두지 않는다(`scripts/build_site.py` 의 리다이렉트 생성부).
- `assets/site.css`·`assets/site.js` 를 바꾸면 `games.json` 의 `asset_version` 을 올린다(캐시 버스팅 `?v=`).
- 테스트: `python3 -m unittest discover -s tests -q`. 테스트용 임시 글·임시 파일은 커밋하지 않는다.
- 페이지 텍스트는 `content/i18n/<lang>.json` 과 `content/pages/<lang>/*.md` 의 자리표시자 `{{GAME}} {{DOMAIN}} {{OPERATOR}} {{EMAIL}} {{EFFECTIVE}}` 를 쓴다 — 문자열을 코드에 하드코딩하지 않는다.
- 비밀값(`.env`·키·토큰)은 읽지도 출력하지도 않는다. 시크릿은 위치만 적는다.
- 커밋 꼬리표(방 작업): `git commit -m "<요약>" --trailer "Room: <방 id>" --trailer "Room-Task: <한 줄>"`.
- `main` push 전 금지 창(blackout): `10:00-11:00`, `13:00-14:30` KST(`ipe_release.json` 의 `push_blackout`). 이때는 저널 자동 push 도 미룬다.

## 처리방침·약관
- 모든 언어가 각자의 처리방침(`/privacy/`)·약관(`/terms/`) 페이지를 갖고, 사이트 푸터에서 링크한다.
- 법무 확인 대기 문구가 남아 있다 — `content/pages/*/privacy.md` §2/§3, `terms.md` §2 의 `[법무 확인 필요: …]` 표시(영어 정본 기준, 12개 언어 파일에 공유 마커). 스토어 제출 전 운영자가 확인해야 한다. **임의로 지우지 않는다.**

## 문서 위치
- 이 레포의 문서는 `README.md`(개요·운영)·`AGENTS.md`(이 파일)·`CLAUDE.md`(`@AGENTS.md` 한 줄) 뿐이다.
- 기획·결정·조사 문서는 `_ipe/foundry/F-026_tiltower/`(및 `web/`)에 둔다 — 이 레포에 넣지 않는다.
