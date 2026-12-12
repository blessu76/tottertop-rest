# tottertop-rest — 기우뚱탑(Tottertop) 인트로 사이트

공개 주소: **https://tottertop.ipe.rest** · GitHub Pages · 정적 사이트 · **Python 3.8+ 표준 라이브러리만**(서드파티 의존성 없음) · 12개 언어.
게임: **기우뚱탑 / Tottertop** (F-026) · iOS · 운영 Davy Kim (ipe Studio).

에이전트·사람 공통 작업 지침은 **[AGENTS.md](AGENTS.md)** (CLAUDE.md 는 이 파일을 가리킨다).

## 이름·도메인·운영자 — 정본은 한 곳
게임 이름·도메인·운영자·언어·테마색·앱스토어 ID는 **`games.json` 한 곳**에 있다(빌드·`CNAME` 검사·`llms.txt`·JSON-LD·사이트맵이 모두 이 파일을 읽는다).
루트 `CNAME` 은 `games.json` 의 `domain` 과 같아야 한다. 이름 변경 이력: 2026-11-09 스토어 이름 충돌로 「틸트타워」→「Tottertop」.

## 빌드와 그린 게이트
```
python3 scripts/build_site.py     # 생성 페이지·sitemap.xml·robots.txt·llms.txt 를 저장소 루트에 쓴다
bash scripts/check.sh             # 커밋 전 그린 게이트 — 마지막 줄이 GREEN 이어야 한다
bash scripts/check.sh --all-langs # 모든 페이지가 12개 언어를 갖췄는지까지 확인
```
`check.sh` 5단계: ⓪ 킷 lock 검사 ① 소스 검증(`build_site.py --check`) ② 단위 테스트(`python3 -m unittest discover -s tests`) ③ 빌드 최신(임시 폴더에 다시 빌드해 diff) ④ 사이트맵 검사.

- 손으로 쓰는 원본: `content/`(`i18n/<lang>.json`, `pages/<lang>/*.md`, `journal/<slug>.<lang>.md`), `games.json`, `assets/site.css`·`assets/site.js`.
- 빌드가 만드는 것(손으로 고치지 않는다): 루트 `index.html`, 언어 폴더(`/ko/` `/ja/` … `/tr/`), `contact/`·`privacy/`·`terms/`, `journal/`(`index.html`·`<slug>/`·`feed.xml`), 폐기 언어 리다이렉트(`/pt` `/zh` `/ar` `/hi/` `/ru/`), `releases/`, `sitemap.xml`, `robots.txt`, `llms.txt`, `404.html`, `assets/ipe-lang.js`.
- `assets/site.css`·`assets/site.js` 를 바꾸면 `games.json` 의 `asset_version` 을 올린다(캐시 버스팅 `?v=`).

## 언어 (12개)
`en`(루트)·`ko`(`/ko/`)는 원문, 나머지 `ja zh-Hant es pt-BR fr de id th vi tr` 는 영어 원문의 AI 번역(페이지마다 「AI 번역」 표시 + 원문 링크).
언어는 **통째로만** 생성된다 — 한 언어가 일부만 있으면 빌드 오류. 번역 원본은 `content/i18n/<lang>.json` 과 `content/pages/<lang>/{contact,privacy,terms}.md`(en/ko 아닌 페이지는 `translation_of: en|ko` 필요).

## GA4 — 이 main 에는 없음 (보류)
**공개 `origin/main` 에는 Google Analytics 4 가 들어 있지 않다.** `build_site.py` 에 `gtag`·측정 ID가 없고 생성물 어디에도 삽입되지 않는다.
GA4 삽입 커밋(공개 도메인에서만 싣는 가드)은 방 그룹 브랜치 `feature/room-c95f_base`(`61e5e1e`·`907a8a9`)에만 있고 **의도적으로 main 에서 뺀 보류 상태**(Davy 결정 대기)다. main 에 넣으려면 운영자 결정이 먼저다.

## 비공개 킷 ipe_web_kit
킷 소스는 이 레포(공개)에 커밋하지 않는다 — `vendor/ipe_web_kit.lock`(tag·commit·manifest_sha256)만 커밋한다. 현재 `v0.9.3`(commit `3bedbb9b`).
```
python3 scripts/kit_lock.py sync --kit <킷 클론>   # lock 의 태그를 vendor/ipe_web_kit/ 로 복사·검증
```
CI(`.github/actions/ipe-web-kit`)는 읽기 전용 deploy key(`IPE_WEB_KIT_DEPLOY_KEY`)로 lock 의 commit 을 받아 같은 명령으로 설치한다. **킷 원본은 읽기만 한다** — 고칠 점은 수정 제안으로 남긴다.

## 배포 (CI)
`.github/workflows/deploy.yml` — `main` push 시 그린 게이트(`check.sh`)를 돌리고, 통과하면 저장소 루트에서 소스(`content/`·`scripts/`·`tests/`·`ops/`·`vendor/`·`games.json`·`*.md`)를 뺀 나머지를 GitHub Pages 로 올린다.
`main` push 금지 창: `10:00-11:00`, `13:00-14:30` KST(`ipe_release.json` 의 `push_blackout`).

**UI 배포 전 필수 절차** — 레이아웃·CSS·문구가 바뀌면 배포 전에 Playwright 로 **320·375·768·1280px** 실제 렌더를 확인하고, 캐시 버스팅(`?v=`)을 붙인 뒤 검수 근거(스크린샷 경로·날짜)를 기록한다.

**`/releases/` 정책** — `/releases/` 는 언어별 홈으로 보내는 리다이렉트다(`scripts/build_site.py`). 릴리즈 노트는 앱 안에서만 관리하고 웹에는 두지 않는다.

## 처리방침·약관
모든 언어가 각자의 처리방침(`/privacy/`)·약관(`/terms/`) 페이지를 갖고 푸터에서 링크한다.
법무 확인 대기 문구(`[법무 확인 필요: …]`)가 처리방침 §2/§3·약관 §2 에 남아 있다 — 스토어 제출 전 운영자 확인 필요. 임의로 지우지 않는다.

## Daily journal publishing (ops/)
12개 언어로 하루 한 편씩, `copy_review` 검수를 거쳐, KST 12:00-17:59 사이 어제와 다른 시(時)에 자동 발행된다. 발행물은 사이트에 그대로 실린다(레포에 커밋됨).
- **큐**(레포 밖): `~/.ipe/queue/tottertop/<NN-name>/{en,ko,ja,…}.md` — front matter `slug`·`lang`·`title`·`description`·`excerpt`, `published:` 는 없다. 각 언어판에 `copy_review: iris YYYY-MM-DD` 가 있어야 한다. 이름 순으로 나가고 발행되면 `.published/` 로 옮긴다.
- `ops/publish_next.py` — 큐의 첫 글을 발행: 오늘 날짜를 슬러그에, 실제 발행 분(KST)을 `published` 에 찍고 → 빌드 → `scripts/check.sh` GREEN → 커밋 → push → 라이브 200 확인. 자체 클론(`~/.ipe/tottertop-publish/repo`, 매번 origin/main 으로 hard-reset)에서 돈다.
- `ops/slot_gate.py` — 슬롯 상태 `~/.ipe/queue/tottertop/slot.json`(`date`·`time`·`prev_date`·`prev_time`·`published`) 관리: 새 날이면 슬롯을 뽑고, 때가 되면 한 번 발행한다. 금지 push 창(10:00-11:00 / 13:00-14:30)에서는 미룬다. 큐가 2편 이하면 경고.
- `ops/rest.ipe.tottertop-publish.plist` — launchd, 12:00-18:45 KST 15분마다. 설치: `~/Library/LaunchAgents/` 로 복사 후 `launchctl bootstrap gui/$(id -u) <plist>`. 중지: `launchctl bootout gui/$(id -u)/rest.ipe.tottertop-publish`.
- 하드 실패는 `~/.ipe/tottertop-publish/FAILED` 를 남기고 사람이 지울 때까지 게이트를 멈춘다. 로그: `~/.ipe/logs/tottertop-publish.log`.
- 발행 없이 확인: `python3 ops/slot_gate.py --status`, `python3 ops/publish_next.py --dry-run`, (healthy 검사) `python3 ops/check_ops.py`.

## 문서 위치
- 이 레포 문서: `README.md`(이 파일)·`AGENTS.md`·`CLAUDE.md`. 기획·결정·조사 문서는 `_ipe/foundry/F-026_tiltower/`(및 `web/`)에 둔다.
