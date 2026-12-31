# Changelog

## 0.12.0 (2026-12-31)

- **막히면 쉬운 말로 부탁한다.** 지금까지는 골이 멈출 때 개발자용 글만 남겼다. 이제 사람이 정하거나 할 일은 PROGRESS.md의 새 절 `## 부탁`(en `## Requests`)에 무엇을·왜·어떤 답을 고를 수 있는지 적고, `BLOCKED:`는 한 줄만 남긴다. 사람에게 물을 것이 없으면 `BLOCKED:` 한 줄만 적는다.
- **답에는 누르기만 해도 뜻이 통하는 것만 둔다.** 주소나 이름처럼 글로 적어 줘야 하는 것은 `방법`에 대화에 적어 달라고 쓴다. 보드가 답을 버튼으로 보여 주므로, 빈칸이 든 답은 눌러도 전할 내용이 없다.
- **답하면 정리하고 이어 간다.** 답이 버튼으로 오든 대화로 오든 골이 먼저 풀렸는지 확인하고, 풀린 부탁은 지우지 않고 `[x]`와 받은 답을 남긴다. 답이 완료 기준을 빼거나 바꾸는 것이면 그 기준을 골 문서들(`/goal` 줄 포함)에서 함께 고치고, 뺀 작업에는 `(빼기로 함)`이라고 적고, 결정 기록에 남긴다. 전에는 기준을 고칠 길이 없어 골을 끝낼 수 없었다.
- **`[!]`는 사람의 답을 기다릴 때만 쓴다.** 증인이 거절한 작업은 `[ ]`로 되돌려 골이 스스로 고친다.
- **증인 판정이 UNKNOWN이어도 골을 끝낼 수 있다.** 브라우저가 필요한 항목이 하나만 있어도 판정이 늘 UNKNOWN이라 완료 기준(ACCEPT)을 채울 길이 없었다. 이제 골이 직접 돌린 결과를 보이거나 사람에게 부탁해 남은 항목을 모두 닫으면 ACCEPT로 본다.
- 위에 적은 것은 새로 만드는 골부터 적용된다. 이미 만든 골은 그 폴더에 적힌 규칙대로 돌고, 옛 조건 문장도 그대로 검사를 통과한다. 옛 규칙으로 멈춘 골은 playmaker 0.4 보드에 "확인이 필요한 기록"으로 나온다.
- Paseo에는 훅이 없다던 설명을 바로잡았다. Paseo에서 도는 Claude Code에서도 마지막 `/goal` 줄이 저절로 실행된다.

## 0.11.2 (2026-12-27)

- **작업 폴더의 파이썬 파일을 실행하던 문제 수정.** 첫 실행 설정(`setup.sh`)과 글자 수·`acceptance.json` 확인 명령, 증인 스크립트 실행이 파이썬을 `-I -X utf8`로 띄워 작업 폴더의 `json.py` 같은 파일을 부르지 않는다. 한글 윈도우에서 글자 수를 잴 때 인코딩 오류가 나는 것도 막는다.
- **윈도우 Git Bash에서 일치 점검(`check_consistency.py`)이 결과를 찍다가 멈추던 문제 수정.** 한글 윈도우에서는 `✓`·`—`·이모지에서, 영어 윈도우에서는 한글에서 멈췄다(클로드의 Bash 도구는 윈도우 파이썬의 출력 방식을 정해 주지 않는다). 이제 입출력과 파일을 늘 UTF-8로 읽고 쓴다.
- **윈도우에서 증인(`verify_witness.py`)이 그대로 남은 기록도 바뀌었다고 거절하던 문제 수정.** 기록에 적힌 폴더 주소의 윈도우 표기(`C:\…`, `C:/…`, `/c/…`)를 알아보지 못했다. 시간을 넘긴 검사 명령은 띄운 자식까지 끄고, 남은 자식을 기다리지 않는다.

## 0.11.1 (2026-12-13)

- Codex 전용 매니페스트에서 빈 훅 목록을 지정해 Claude Code의 `modules` 훅을 읽을 때 발생하던 경고를 제거했다. Claude Code 훅은 그대로 유지한다.

## 0.11.0 (2026-12-04)

- **독립 증인 단계 (VERIFY.md)**: 골 세션이 스스로 채점하면 실호출 실패·CI 실패·원본 훼손을 놓친다(2026-12 증인 실험: 읽기 리뷰어 치명 0/3). 이제 Step 5가 `VERIFY.md`(증인 지시서)와 `verify_witness.py`를 함께 만든다. 증인은 새 맥락에서 깨끗한 `git clone` + 격리 HOME으로 acceptance.json `check_command`와 CI 게이트를 돌리고, VALIDATION.md `## 보호 산출물`의 sha256을 실행 전후로 대조하고(런타임 훼손 포함), `## API 스모크`의 GET을 1회 실호출한다(429는 간격 재시도 뒤에도 429면 unknown, 그 밖의 4xx·5xx는 fail). seed에서도 통과하는 검사는 `non_discriminating`으로 표시한다. 결과는 `witness-report.json`, 종료 코드 0 ACCEPT / 1 REJECT / 2 UNKNOWN. 증인은 코드를 고치지 않고 브라우저(헤드리스 포함)를 실행하지 않으며 10분 상한을 둔다. REJECT는 PLAN.md `[!]` → RECOVERY 실패 루프로 돌아가고 재검증 3회 뒤 BLOCKED.
- **교차 일관성 점검**: `scripts/check_consistency.py <PRD 폴더>`가 PRD 완료 기준 ↔ VALIDATION 완료 기준 매핑 ↔ acceptance.json id의 누락·고아·중복·불일치를 읽기 전용으로 보고한다(불일치 시 종료 코드 1). Step 7에서 실행한다.
- **차분 실행 (`## 차분 실행`)**: brownfield 골에서 기존 기능을 같은 고정 입력으로 seed와 결과물에서 돌려, 요청이 바꾸라고 하지 않은 기존 기록(계획 원문·장부·해시)이 바뀌면 REJECT한다. 시각·UUID·클론 경로 정규화, JSON 키 추가·JSONL 행 삽입 허용, seed를 두 번 돌려 실행마다 바뀌는 값은 비교에서 뺀다. 해시는 그 해시가 가리키는 파일의 변경이 정상 범위일 때만 바뀌어도 된다.
- **준비 단계·환경 분류**: `## 준비`에서 CI처럼 의존성·미리 빌드된 바이너리를 받는다. 명령·모듈·네이티브 애드온 없음, seed에서도 같은 실패는 결함이 아닌 unknown. CI 워크플로의 검사 명령은 자동 포함.
- acceptance.json은 PRD 완료 기준에서만 뽑고, PRD가 미룬 기능은 사람 확인 항목에 적는다.
- 효과 측정(블라인드 증인 9개 결과물): 치명 결함 K1·K2·K3 모두 원인과 함께 REJECT, 결함 없는 결과물 거짓 REJECT 0.
- 테스트 `tests/test_witness_consistency.py`(unittest 24개, 로컬 http.server) 추가.

## 0.10.0 (2026-11-23)

- **Codex에서도 같은 스킬로 동작**: 검토 문서 5종·acceptance.json·PLAN/PROGRESS 형식은 두 하네스가 같다. Claude Code는 Step 9 승인 뒤 응답 마지막 줄 `/goal`을 훅이 실행하는 기존 동작 그대로이고, Codex는 승인 뒤 `create_goal`로 골을 시작한다(`skills/goaljaby/references/codex.md`).
- 질문 도구 4단계(async, Plan, 번호 블록, `codex exec`는 묻지 않음) 안내, SKILL 설명의 "Claude Code 전용" 표현 제거, 명령 파일은 SKILL.md를 읽고 따르는 얇은 형태로 정리.

## 0.9.0 (2026-11-22)

- **판정 가능한 골 조건**: `/goal` 본문을 절차서(최대 4,000자)에서 한 문단 조건(목표 600자)으로 바꿨다 — 끝난 상태 + 검증 출력·종료 코드를 대화에 보이는 규칙 + 제약 + `BLOCKED` 출구. 판정 모델은 조건과 대화만 보기 때문이다. 4,000자 컴팩트는 비상용으로 내렸고, 조건 모양 검사(S1 BLOCKED·S2 출력/종료 코드·S3 한 문단)를 P1~P5에 더했다.
- **막히면 멈춤**: RECOVERY의 "사람을 기다린다"를 `BLOCKED` 종료(PROGRESS.md 기록 후 멈춤)로 바꿨다. git 체크포인트(작업 통과 시 커밋·해시 기록), 되돌리기 기준 = 마지막 통과 커밋, 컴팩션 뒤 재개 규칙 추가.
- **완료 계약 `acceptance.json`** 신설. 상태 정본 정리: 작업 = PLAN 마커, 완료 기준 = acceptance.json. VALIDATION 매핑 표 상태 열 삭제, 필수 검증은 명령·기대 결과·마지막 실행 결과·시각 표.
- 사람 없이 도는 골에서 "수동 재현"은 필수 검증이 아니다 — 명령으로 바꾸거나 `사람 확인 항목`(`[!]`, 완료를 막지 않음)으로 옮긴다. 문서 집필 유형에도 검사 명령을 둔다.
- PROGRESS에 `재개 순서`(고정)·`결정 기록`·`체크포인트 커밋` 추가, `[>]`는 한 번에 하나. 템플릿의 `PRD.md` 고정 이름을 `{PRD_FILE}`(실제 파일, 예: `01_PRD.md`)로 바꿨다.

## 0.8.1 (2026-11-04)

- 문서 정합: 남아 있던 "다음 턴에서 시작" 표현 8곳을 훅 자동 실행 설명으로 바꾸고, 승인 뒤 사용자에게 복사·붙여넣기를 요청하지 않는다는 문장을 Step 2·Step 9에 명시했다. 동작 변경 없음.

## 0.8.0 (2026-11-03)

- **승인 뒤 /goal 자동 실행**: 응답 마지막 줄의 `/goal {본문}`을 훅(`hooks/register.ts`, `turn.complete`)이 턴 종료 시 `/goal` 명령으로 실행한다. 지금까지는 "다음 턴 입력으로 처리된다"고 문서에 썼지만 실제로는 사람이 그 줄을 다시 입력해야 했다(세션 기록 95건 전부 수동 재입력). 헤드리스 `claude -p`에서도 동작(`Goal set:` 기록 확인).
- 제외: `/goal clear` 같은 관리 명령, 서브에이전트 턴, 중단·오류로 끝난 턴. 실패하면 토스트로 goal-command.md의 줄을 보내라고 안내한다. Step 9 승인 게이트는 그대로다.
- 테스트 `goaljaby.test.ts`(`claude plugin test`), 5건.


## 0.7.3 (2026-10-21)

- **비유·은어 금지**: 쉬운 말 규칙에 "팔·하네스·원장·파일럿·시드·런" 같은 비유·업계 속어를 평범한 말로 바꾸는 규칙과, 과제를 코드명(T1)으로만 부르지 않는 규칙을 추가했다. 목표 예시 추가. Step 7 4-2 점검 대상에 포함.

## 0.7.2 (2026-10-21)

- **마일스톤 목적 줄**: 새 PLAN.md의 각 마일스톤 첫 줄에 `- 목적:`(en `- Purpose:`)을 쓴다. 왜 하는지, 끝나면 무엇이 남는지 쉬운 말 한 문장. 쉬운 말 규칙을 목표·범위·완료 조건에도 적용한다.
- 진행 보드 playmaker 0.1.2가 이 줄을 목표·범위·완료 조건과 함께 마일스톤 설명으로 보여 준다. Step 7 4-1에 목적 줄 존재 검사 추가.

## 0.7.1 (2026-10-21)

- **쉬운 말 규칙**: 작업 행·마일스톤 이름·문서 본문을 PRD를 안 읽은 사람도 한 줄만 보고 알아듣게 쓴다. PRD 내부 약칭·코드명(예: "C팔", "원장", "하네스")은 풀어 쓰고, 한 줄에 주된 일 하나, "기록한다" 대신 무엇을 어디에 남기는지 쓴다. 작업 문장 40자·마일스톤 이름 20자 안팎. 진행 보드(playmaker) 카드가 읽기 어렵다는 피드백 반영.
- Step 7에 4-2 쉬운 말 점검 추가(고쳐 쓰기만, 폐기 사유 아님).

## 0.7.0 (2026-10-15)

- **작업 단위 진행 기록**: 새 PLAN.md의 각 마일스톤에 `- [ ] M{N}-T{K}: 작업` 체크리스트(2~6행)를 만든다. `/goal` 본문 F-1~F-6에 "작업을 시작하면 `[>]`, 끝나면 `[x]`, 사람 판단이 필요하면 `[!]`로 바꾼다(마커만)" 한 줄을 넣는다. 세부 작업 상태의 정본은 PLAN.md, PROGRESS.md는 실행 로그.
- Step 7에 `TASK_STATUS_RULE` 검사 추가(PLAN.md 언급 + 마커 3종). P1~P5 보호절은 그대로.
- **Fix**: 컴팩트 약어 치환이 `PROGRESS.md`를 `PR.md`로 바꿔 P5 정규식과 충돌하던 잠복 버그 — P5 문장과 작업 상태 규칙 문장의 파일명은 약어 치환에서 제외.
- 하위호환: 기존 골 폴더·이어가기 분기·사람이 쓴 PLAN은 다시 쓰지 않는다. 체크리스트가 없는 PLAN도 그대로 실행된다.
- 진행 보드: 별도 플러그인 playmaker가 이 체크리스트를 읽어 대기·진행·완료 보드로 보여 준다.

## 0.6.5 (2026-10-14)
- **gptaku-core 라우팅 조정.** 실제 대화에서 잘못 지목된 사례에 맞춰 `routing.json`의 키워드·제외어를 고쳤다. gptaku-core 0.1.1과 함께 적용된다.

## 0.6.4 (2026-10-13)
- **gptaku-core 라우팅 적용.** `gptaku-core`를 의존성으로 선언하고 `routing.json`을 추가해, 이 플러그인 스킬에 맞는 요청이 오면 직접 처리하거나 기본 도구를 쓰기 전에 이 스킬을 먼저 쓰게 했다. 기존 사용자는 업데이트 후 `/reload-plugins`를 실행하거나 플러그인을 다시 설치해야 gptaku-core가 함께 설치된다. 끄기: `GPTAKU_ROUTER=off`.

## 0.6.3 (2026-09-04)

- README(en/ko) 정합화: "한국어 우선/Korean-first" 서술을 실제 `output_lang` 정책(요청 언어 자동 감지, ko/en 1급)으로 교정 — SKILL.md·plugin.json과 모순되던 7곳 수정
- README에 승계 기능 문단 추가: 디자인 레퍼런스(v0.6.0) + kkirikkiri 게이트 규율(v0.6.2) — 코드에는 있었으나 미기재
- (kkirikkiri E2E 감사 확정 발견 반영)


## 0.6.2 (2026-08-30)

- **kkirikkiri 멀티에이전트 게이트 승계**: kkirikkiri(v0.23.0+) 설치 시 Step 5에서 RECOVERY.md에 게이트 규율 1항목 주입 — 골 세션이 팀·워크플로를 쓸 때 wf-lint 통과·경계 블록·read-only 검증자를 따르게 함. 미설치 환경은 조용히 건너뜀(무동작)


## 0.6.1 — 2026-08-24

- **Fix: first-run setup could wipe `settings.json`** — if the file was corrupted or contained comments (JSONC), the shared update-notifier installer re-wrote it as an empty object plus the hook, silently destroying all user settings. It now refuses to write when parsing fails and writes atomically (tmp + rename). Marketplace-wide propagation of the fix found in the ddiring v0.1.1 external review; reproduction-verified.

## 0.6.0 — 2026-07-09

### Added — 디자인 레퍼런스 승계 (show-me-the-prd v0.10+ 연동)

- Step 1: PRD 디렉토리에 `references/` + `sources.json`이 있으면 스타일 키워드와 keep 이미지 목록을 감지 (없으면 완전 무동작 — 재수집하지 않음).
- Step 5: UI 관련 작업 유형일 때 PLAN.md 참조 문서에 `PRD/references/` 추가 + VALIDATION.md에 "산출물이 레퍼런스 스타일 방향과 부합하는가(구현 전 이미지를 Read로 확인)" 검증 항목 + 저작권 가드(산출물 재게시 금지) 승계.
- goal-command.md 본문에는 넣지 않음 — 4,000자 예산 보호, 골 세션이 읽는 PLAN/VALIDATION으로 전달.

## 0.5.1 — 2026-06-21

- The GitHub-star prompt is shown in the user's current language; on a fresh session with no language signal yet, it falls back to the language detected from your recent Claude sessions (else English).
- GitHub star is now **opt-in** — on first run the command asks once via AskUserQuestion (`네, ⭐ 눌러주기` / `아니요`) instead of auto-starring. The star logic moved into `setup.sh` and records the choice (`~/.gptaku-setup/<plugin>.star.json`) so it never re-asks. `setup.sh` no longer stars anything automatically.

