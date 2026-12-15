# AGENTS.md — tottertop-rest (기우뚱탑 인트로 사이트 · 공통 지침)

Codex · Claude · 그 밖의 코딩 에이전트가 이 레포에서 일할 때 지키는 규칙. **사실만** 적는다 — 코드·스크립트를 직접 열어 확인한 내용이며 추측을 쓰지 않는다. 명령은 그대로 복사해 돌릴 수 있는 꼴로 적는다.

## 이 레포가 무엇인가
- **기우뚱탑(Tottertop, F-026)** iOS 게임의 공개 인트로 사이트. 정적 사이트(빌드 시 생성), **Python 3.8+ 표준 라이브러리만** 사용(서드파티 의존성 없음).
- 공개 주소 `https://tottertop.ipe.rest` — GitHub Pages, 저장소 루트의 `CNAME` 이 이 도메인이다. 리모트는 공개 레포 `blessu76/tottertop-rest`.
- 배포는 `.github/workflows/deploy.yml` 이 `main` push 때 돈다(그린 게이트 → 사이트 취합 → Pages 배포).

## 명령 (Commands)

저장소 루트에서 실행한다. 새 클론에 킷이 없을 때만 권한이 있는 로컬 킷 클론의 경로를 입력해 설치한다. 킷이 제공된 워크트리에서는 설치를 건너뛴다.

```sh
if [ ! -d vendor/ipe_web_kit ]; then
  printf '로컬 킷 클론 경로를 입력하세요. '
  read -r kit_dir && python3 scripts/kit_lock.py sync --kit "$kit_dir"
fi
```

원본 검증과 단위 테스트는 사이트를 다시 쓰지 않고 실행할 수 있다.

```sh
python3 scripts/kit_lock.py check
python3 scripts/build_site.py --check --require-all
python3 -m unittest discover -s tests -q
```

사이트 원본을 바꾼 경우에만 첫 줄로 생성물을 갱신한다. 미리보기 서버는 `http://127.0.0.1:8000/ko/`에서 확인한 뒤 `Ctrl+C`로 종료한다.

```sh
python3 scripts/build_site.py
python3 -m http.server 8000 --bind 127.0.0.1
```

커밋 전에는 아래 검사를 실행한다. Pages 배포는 `.github/workflows/deploy.yml`의 `check` 작업이 통과하면 `deploy` 작업이 수행한다.

```sh
bash scripts/check.sh --all-langs
git diff --check
git diff --cached --check
```

## 코드 지도 (Code map)

- **홈과 공통 화면** — `scripts/build_site.py`의 `build_home()`은 홈 본문, `render()`는 공통 HTML과 탐색 링크를 만든다. 화면에 표시할 문구는 `content/i18n/`의 언어별 JSON에 둔다.
- **일반 페이지** — `content/pages/`에서 원고를 수정한다. 새 페이지 종류를 추가할 때는 `PAGE_SLUGS`, `load_pages()`, `build_page()`와 푸터 링크를 함께 확인한다.
- **저널** — `content/journal/`의 원고를 `load_journal()`이 묶는다. 발행 대상은 `make_ctx()`에서 결정하고 목록·본문·피드는 각각 `build_journal_list()`, `build_post()`, `build_feed()`가 만든다.
- **테마와 검증** — `assets/site.css`와 `assets/site.js`에서 표시와 전환 동작을 수정한다. 첫 화면의 테마 복원은 `theme_script()`에 있다. 화면과 생성 결과의 회귀 테스트는 `tests/test_build_site.py`에 추가한다.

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

## 하지 말 것 (Don't)

- 생성된 HTML이나 `assets/ipe-lang.js`를 직접 고치거나 `vendor/ipe_web_kit/`을 수정·커밋하지 않는다. 킷 문제는 파일과 줄, 원인, 수정 제안으로 보고한다.
- 공개 문서나 검사 로그에 비밀값, 추적 ID, 개인 경로를 추가하지 않는다. GA4는 운영자가 결정할 때까지 보류한다. 법무 확인 표시는 임의로 삭제하지 않는다.
- 검사 목적으로 실제 저널 발행이나 배포를 실행하지 않는다. 원격 브랜치에 강제 push하지 않는다.

## 완료 기준 (Definition of done)

- [ ] 전체 언어 검사 마지막 줄이 `GREEN`이고 두 `git diff` 공백 검사가 오류 없이 끝났다.
- [ ] `git status --short`로 변경 파일을 확인했다. 사이트 원본 변경 시 생성물을 다시 만들고, 문서만 변경한 경우 생성물 차이가 없는지 확인했다.
- [ ] UI 변경 시 Playwright로 320·375·768·1280px에서 가로 넘침, 터치 영역(최소 44×44px), 버튼 라벨과 상태 표시가 크고 선명한지 확인하고 스크린샷 경로와 날짜를 기록했다.
- [ ] 변경된 명령과 운영 규칙은 README.md와 AGENTS.md에 함께 반영했다. 보고에는 변경 파일, 실행한 검사와 결과, 확인하지 못한 항목을 적었다.

## 문서 위치
- 이 레포의 문서는 `README.md`(개요·운영)·`AGENTS.md`(이 파일)·`CLAUDE.md`(`@AGENTS.md` 한 줄) 뿐이다.
- 기획·결정·조사 문서는 `_ipe/foundry/F-026_tiltower/`(및 `web/`)에 둔다 — 이 레포에 넣지 않는다.
