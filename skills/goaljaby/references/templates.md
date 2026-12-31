# 5개 파일 + acceptance.json + VERIFY.md + /goal 명령어 템플릿

골잡이 Step 5에서 슬롯 치환에 사용한다. 메서돌로지 `99_부록_템플릿모음.md` B/C/D/E/F의 한국어 적용판.

**언어 정책 (policy-excerpt.md §1·§5)**: 아래 템플릿은 **한국어로 표기**돼 있지만, 실제 생성 시 **모든 헤딩·본문을 `output_lang`(사용자 요청 언어)으로 렌더링**한다. 식별자(파일명/명령/`PRD` 같은 약어/`{SLOT}` 토큰)는 번역하지 않는다. 헤딩은 아래 **§헤딩 맵**의 canonical 번역을 쓰고, 맵에 없는 언어는 en 열을 기준으로 옮긴다. **한국 제작이라고 한국어를 기본값으로 두지 말 것.**

작업 유형별 강조 항목은 `task-type-templates.md` 참조.

슬롯 표기: `{SLOT_NAME}` — Step 1/3/4에서 추출한 값으로 치환. 비어 있으면 해당 줄 자체 제거 (placeholder 잔존 금지).

`{PRD_FILE}`은 Step 1에서 찾은 **실제 메인 PRD 파일 이름**이다(예: `01_PRD.md`). 템플릿 어디에도 `PRD.md`를 고정 이름으로 쓰지 않는다. PRD가 여러 파일이면 acceptance criteria가 든 파일을 고르고, Step 0-B에서 임시로 만든 경우에만 `PRD.md`가 된다.

## 상태는 한 곳에만 (v0.9.0)

| 무엇 | 정본 | 다른 문서는 |
|------|------|-------------|
| 작업이 끝났는지 | PLAN.md 체크리스트 마커 `[ ]`/`[>]`/`[x]`/`[!]` | 상태를 따로 적지 않는다 |
| 완료 기준이 검증됐는지 | `acceptance.json`의 `passes`·`evidence` | VALIDATION.md 매핑 표는 어떤 명령으로 확인하는지만 적는다 |
| 검증 명령을 마지막으로 돌린 결과 | VALIDATION.md 필수 검증 표 | PROGRESS.md는 요약·커밋 해시만 남긴다 |

## §헤딩 맵 (canonical heading set — Step 7 #6 검증과 1:1)

생성 문서의 `## ` 헤딩은 `output_lang`에 맞춰 아래 표대로 렌더링한다. ko/en은 1급(결정론적 검증), 그 외 언어는 en 열을 번역한다. 단, `Requests`는 번역하지 않고 그대로 둔다(아래 부탁 칸 이름 참조). 슬롯(`{N}`,`{NAME}`)은 유지.

| 파일 | ko | en |
|------|-----|-----|
| VALIDATION | 필수 검증 | Required Checks |
| VALIDATION | 마일스톤별 검증 | Targeted Checks |
| VALIDATION | 사람 확인 항목 | Human Checks |
| VALIDATION | 완료 기준 매핑 | Acceptance Criteria Mapping |
| VALIDATION | 완료 계약 (acceptance.json) | Completion Contract (acceptance.json) |
| VALIDATION | 완료로 보지 않는 조건 | Not Done If |
| VALIDATION | 시각 검증 (UI 작업) | Visual Verification |
| VALIDATION | 보호 산출물 | Protected Artifacts |
| RECOVERY | 기본 원칙 | Core Rule |
| RECOVERY | 실패 루프 | Failure Loop |
| RECOVERY | 재시도 한계와 BLOCKED 종료 | Retry Limit and BLOCKED Exit |
| RECOVERY | git 체크포인트 | Git Checkpoints |
| RECOVERY | 컴팩션 뒤 재개 | Resuming After Compaction |
| RECOVERY | scope 잠금 | Scope Control |
| RECOVERY | 방향 재확인 규칙 | Reorientation Rule |
| RECOVERY | 되돌리기 규칙 | Revert Rule |
| PLAN | 목표 | Goal |
| PLAN | 참조 문서 | Source Documents |
| PLAN | 최종 완료 기준 | Final Completion Criteria |
| PLAN | 마일스톤 {N}: {NAME} | Milestone {N}: {NAME} |
| PROGRESS | 재개 순서 | Resume Order |
| PROGRESS | 부탁 | Requests |
| PROGRESS | 현재 골 | Current Goal |
| PROGRESS | 현재 마일스톤 | Current Milestone |
| PROGRESS | 체크포인트 커밋 | Checkpoint Commits |
| PROGRESS | 마지막 검증 결과 | Last Validation |
| PROGRESS | 실패 시도 | Failed Attempts |
| PROGRESS | 결정 기록 | Decision Log |
| PROGRESS | 현재 가장 안정적인 상태 | Current Best State |
| PROGRESS | 다음 단계 | Next Step |
| PROGRESS | 리스크 / 블로커 | Risks / Blockers |
| PROGRESS | 인수인계 메모 | Handoff Notes |
| VERIFY | 증인의 역할 | Witness Role |
| VERIFY | 실행 | Run |
| VERIFY | 준비 | Setup |
| VERIFY | 차분 실행 | Differential Runs |
| VERIFY | API 스모크 | API Smoke |
| VERIFY | CI 게이트 | CI Gates |
| VERIFY | 브라우저 필요 항목 | Browser-Only Checks |
| VERIFY | 판정과 환류 | Verdict and Feedback |

**부탁 칸 이름** — RECOVERY.md의 부탁 틀과 PROGRESS.md의 `## 부탁`(en `## Requests`)에서 똑같이 쓰는 이름이다.

| ko | en |
|------|-----|
| 부탁 | Request |
| 이유 | Why |
| 방법 | How |
| 답 | Answers |
| 주의 | Caution |
| 확인 | Check |
| 원문 | Raw |
| 결과 | Result |
| 없음 | none |
| 했어요 | Done |
| (완료를 막음) | (blocks completion) |

`output_lang`이 ko면 ko 이름을 쓴다. 그 밖의 모든 언어는 **en 이름을 번역하지 않고 그대로** 쓰고 값만 그 언어로 쓴다(절 이름 `## Requests`도 같다). 진행 보드(playmaker)가 이 이름으로 읽기 때문이다. "없음/none", "했어요/Done", 사람 확인 항목 끝에 붙이는 "(완료를 막음)/(blocks completion)"도 같은 규칙이다. 이 표시를 다른 말로 옮기면 보드가 막는 항목을 알아보지 못해 골이 끝난 것으로 보인다.

> 본문 단락·체크리스트·표 내용도 `output_lang`으로 번역한다(식별자 제외). F-1~F-6의 `/goal` 본문도 동일하되, PROTECTED_CLAUSES 앵커(정지조건/scope/3회/문서참조/PROGRESS)와 추가 검사 앵커(`BLOCKED`, 출력·종료 코드)는 `compact-strategy.md`의 ko·en OR 정규식에 매칭되게 유지한다. `acceptance.json`은 키 이름(`id`·`criterion`·`check_command`·`passes`·`evidence`)을 번역하지 않는다.

---

## B. VALIDATION.md

````md
# VALIDATION — {PROJECT_NAME}

## 필수 검증

골을 끝내기 전에 아래 명령을 모두 실행한다. 실행할 때마다 명령의 실제 출력과 종료 코드(exit code)를 대화에 그대로 보이고, 이 표의 오른쪽 두 칸을 실제 결과로 채운다. 표에 적힌 명령과 기대 결과는 고치지 않는다(사람이 부탁의 답으로 정한 기준만 예외).

| 명령 | 기대 결과 | 마지막 실행 결과 | 실행 시각 |
| --- | --- | --- | --- |
{REQUIRED_CHECK_ROWS}

## 마일스톤별 검증

각 마일스톤 끝에 실행하고, 출력과 종료 코드를 대화에 보인다.

```bash
{TARGETED_CHECK_COMMANDS}
```

## 사람 확인 항목

사람이 눈으로 봐야 하는 확인이다. 골은 사람 없이 돌기 때문에 이 항목은 **필수 검증이 아니며 완료를 막지 않는다** — `{PRD_FILE}`이 막는 항목으로 정한 경우만 예외다(줄 끝에 `(완료를 막음)` 표시). 골은 이 항목을 `[!]`로 남겨 두고 끝낸다. 막는 항목이 남아 있으면 다른 일을 다 끝낸 뒤 RECOVERY.md의 BLOCKED 종료대로 부탁을 적고 멈춘다(작업 ID 자리에는 `H1` 같은 항목 번호를 적는다). 답을 받아 확인이 끝난 막는 항목은 이 줄도 `[x]`로 바꾼다.

{HUMAN_CHECK_ROWS_OR_NONE}

{VISUAL_VERIFICATION_BLOCK_OR_OMIT}

## 보호 산출물

골이 바꾸면 안 되는 파일이다(원본 계획·기록·해시 파일 등). 증인(VERIFY.md)이 검사를 돌리기 전과 후에 sha256을 재서 하나라도 바뀌면 critical로 거절한다. 실행 중에 몰래 고쳐 쓰는 것(런타임 훼손)도 잡는다. 경로는 레포 루트 기준이다.

{PROTECTED_ARTIFACT_ROWS_OR_NONE}

## 완료 기준 매핑

| PRD 완료 기준 | 확인 방법 (명령 또는 사람 확인) | acceptance.json id |
| --- | --- | --- |
{ACCEPTANCE_MAPPING_ROWS}

완료 여부는 이 표에 적지 않는다. 작업 상태는 PLAN.md, 기준 통과 여부는 `acceptance.json`이 정본이다.

## 완료 계약 (acceptance.json)

이 폴더의 `acceptance.json`은 완료 기준을 기계가 읽을 수 있게 적은 파일이다. 규칙:

- 해당 항목의 `check_command`를 실제로 실행해 통과한 뒤에만 `passes`를 `true`로 바꾸고, `evidence`에 출력 요약·종료 코드·실행 시각을 적는다.
- 바꿀 수 있는 칸은 `passes`와 `evidence` 둘뿐이다. `id`·`criterion`·`check_command`를 고치거나 항목을 지우지 않는다(사람이 부탁의 답으로 정한 기준만 예외. 고치는 법은 RECOVERY.md).
- 나중에 같은 명령이 실패하면 `passes`를 다시 `false`로 돌리고 `evidence`에 실패를 적는다.

## 완료로 보지 않는 조건

- 필수 검증이 하나라도 실패했거나, 그 출력·종료 코드가 대화와 위 표에 없음
- 사람의 답 없이 `acceptance.json`의 기준·명령을 고쳤거나 항목을 지움
- 검증을 통과시키려고 테스트를 지우거나 건너뜀(사람이 답으로 뺀 기준의 시험은 예외)
{TASK_TYPE_NOT_DONE_IF_ADDITIONS}
- 그 밖의 금지는 RECOVERY.md의 scope 잠금을 따른다.
````

`{REQUIRED_CHECK_ROWS}` 한 행 형식: `` | `{명령}` | exit 0 | (아직 실행 안 함) | - | ``. 기대 결과는 "exit 0", "exit 0, 출력에 `3 passed`" 처럼 대화 속 출력만 보고 판정할 수 있게 쓴다.

**사람 없이 도는 골의 검증 규칙**: Step 3에서 "수동 재현"·"스크린샷 비교"처럼 사람이 해야 하는 방식을 골랐으면, 먼저 명령으로 바꿀 수 있는지 본다(재현 스크립트, 헤드리스 테스트, 스크린샷 저장 명령 등). 바꿀 수 있으면 필수 검증 표에 넣고, 바꿀 수 없으면 `{HUMAN_CHECK_ROWS_OR_NONE}`에 `- [!] H{K}: <무엇을 어떻게 보는지>` 행으로 넣는다. 사람 확인 항목을 필수 검증 표에 넣지 않는다. 항목이 없으면 `없음` 한 줄로 둔다.

`{PROTECTED_ARTIFACT_ROWS_OR_NONE}` 한 행 형식: `` - `<레포 상대 경로>` — <무엇인지 한 마디> ``. 목록은 `{PRD_FILE}`의 "건드리면 안 되는 것"·Non-goals·RESEARCH·원본 계획 파일에서 뽑는다. PRD에 없으면 seed(골 시작 커밋)의 추적 파일 중 기능 범위 밖의 원본 계획·기록·해시 파일을 기본값으로 쓴다. 고를 것이 없으면 `없음` 한 줄로 둔다. 증인 스크립트는 이 섹션의 `- ` 줄만 읽는다.

`{VISUAL_VERIFICATION_BLOCK_OR_OMIT}` 는 UI 작업일 때만 다음 블록을 삽입, 그 외에는 행 자체 제거:

```md
## 시각 검증 (UI 작업)

- [ ] 데스크톱 viewport 확인
- [ ] 모바일 viewport 확인
- [ ] 텍스트 겹침·잘림 없음
- [ ] 스크린샷 저장 위치: {SCREENSHOT_PATH}
```

---

## C. RECOVERY.md

골은 사람 없이 돈다. 그래서 "사람의 결정을 기다린다"는 규칙을 쓰지 않는다. 기다리는 동안 골 판정은 계속 "아직"이 되어 같은 자리를 맴돌기 때문이다. 막히면 기록하고 **멈추는 것**이 정해진 출구다(`BLOCKED` 종료).

````md
# RECOVERY

## 기본 원칙

검증이 실패하면 곧바로 광범위한 수정에 들어가지 않는다. 진단부터 한다.

## 실패 루프

검증 단계가 실패하면 다음 순서를 따른다.

1. 실패 출력을 끝까지 읽는다.
2. 실패 유형을 분류한다: 구현 버그 / 잘못된 테스트 / 의존성 누락 / 환경 문제 / 요구사항 불명확 / scope 충돌.
3. {PRD_FILE}, PLAN.md, VALIDATION.md와 비교한다.
4. 가장 작은 가역 수정 1회를 한다.
5. 가장 작은 관련 검증부터 재실행하고, 출력과 종료 코드를 대화에 보인다.
6. PROGRESS.md를 업데이트한다.

증인 환류: 골 끝의 증인 판정(VERIFY.md)이 REJECT면 지적된 항목과 관련된 PLAN.md 작업을 `[ ]`로 되돌리고, 증인이 남긴 `witness-report.json`의 실패 출력을 1번 입력으로 삼아 이 실패 루프를 그대로 돈다. 고친 뒤 증인 재검증을 다시 받는다. 증인 재검증은 최대 3회이고, 3회째에도 REJECT면 아래 BLOCKED 종료로 간다.

요구사항이 모호하면 되돌리기 쉬운 쪽을 골라 PROGRESS.md `결정 기록`에 남기고 계속한다. 되돌리기 어려운 결정(데이터 삭제, 외부 발송, public API 확정 등)만 아래 BLOCKED 종료로 넘긴다.

## 재시도 한계와 BLOCKED 종료

같은 검증이 서로 다른 3회 시도(3 attempts) 후에도 실패하거나, 구조적으로 막혀 더 할 수 있는 안전한 일이 없으면(권한·외부 서비스·사람만 정할 수 있는 결정·완료를 막는 사람 확인 항목):

1. 자기 변경 중 검증을 깬 부분을 되돌려 마지막으로 검증을 통과한 커밋 상태로 맞춘다(되돌리기 규칙).
2. PROGRESS.md의 `## 부탁`에 부탁 하나마다 한 묶음을 적는다. 사람이 정하거나 해 줘야 이어지는 것만 적는다. 사람이 할 일이 없으면 부탁을 만들지 않고 3번만 한다.
   ```text
   - [!] Q1 · <작업 ID> · <오늘 날짜>
     - 부탁: <사람이 정할 것이나 할 일 한 문장>
     - 이유: <왜 사람이 해야 하는지, 답하면 무엇이 이어지는지>
     - 방법: <직접 해야 하는 일이면 어디서 무엇을 하는지. 고르는 일이면 이 줄을 뺀다>
     - 답: <누를 수 있는 답> (<고르면 생기는 일>) | <다른 답> (<고르면 생기는 일>)
     - 주의: <되돌릴 수 없거나 돈이 들거나 밖으로 나가는 답의 이름과 까닭. 그런 답이 없으면 "없음">
     - 확인: <이 부탁이 풀렸는지 알 수 있는 명령이나 파일>
     - 원문: <개발자용 사유 한 줄. 명령, 오류, 기준 번호>
   ```
   부탁, 이유, 답, 주의는 개발을 모르는 사람이 읽는다. 파일 이름, 명령, 영어 약어, 작업 번호를 쓰지 않는다. 꼭 필요한 이름은 방법, 확인, 원문에만 둔다. 직접 해야 하는 일이면 첫 답은 "했어요"로 적는다. 답에는 누르기만 해도 뜻이 통하는 것만 둔다. 주소나 이름처럼 글로 적어 줘야 하는 것은 방법에 "이 대화에 적어 주세요"라고 쓰고, 답에는 "나중에 할게요"만 남긴다.
3. `리스크 / 블로커`에는 `BLOCKED: <부탁 번호> <한 줄 사유>`만 적는다.
4. 막힌 작업의 PLAN.md 마커를 `[!]`로 바꾼다.
5. 같은 부탁을 대화에 보이고 **작업을 멈춘다.** 이것도 정당한 종료다.

부탁 번호는 이미 있는 번호에 이어서 붙이고 다시 쓰지 않는다(Q2, Q3 …). 부탁이 여럿이면 `BLOCKED:` 줄도 부탁마다 한 줄씩 적는다. 사람이 할 일이 없으면 번호 없이 `BLOCKED: <한 줄 사유>`만 적고, 작업 마커는 `[!]`로 바꾸지 않은 채 그 사유를 대화에 보이고 멈춘다.

답을 받으면 PROGRESS.md의 `## 부탁` 첫 문단대로 정리하고 그 부탁이 걸린 작업까지 마친다. 받은 답이 완료 기준을 빼거나 바꾸는 것이면 그것부터 고친다. 그 기준만 `{PRD_FILE}`·PLAN.md·VALIDATION.md·`acceptance.json`·VERIFY.md에서 똑같이 고치고(그 기준만 보던 검증 줄과 시험도 함께), PROGRESS.md `결정 기록`에 부탁 번호와 답을 적고 대화에도 보인다. `goal-command.md`의 `/goal` 줄에서도 그 기준을 말하는 말만 고치고, 시험을 지웠으면 `테스트를 지우거나 건너뛰지 않는다` 뒤에 `(사람이 답으로 뺀 기준의 시험은 예외)`를 붙인다. 기준을 뺐으면 PLAN.md 목표 문장과 PROGRESS.md `현재 골`에서도 지우고, 그 기준만의 작업은 `[x]`로 바꾼 뒤 줄 끝에 `(빼기로 함)`이라고 적는다. 단계가 통째로 빠지면 단계 이름 끝에도 적는다. 뺀 기준은 `확인` 줄 대신 이렇게 고쳤는지로 풀렸는지 본다. 사람의 답 없이는 고치지 않는다. 남은 작업이 있으면 `goal-command.md`에 지금 적힌 `/goal` 줄을 답의 마지막 문단에 그대로 적어 골을 다시 시작한다(Codex에서는 맨 앞의 `/goal `만 뺀 본문으로 `create_goal`을 부르고, 그 도구가 없으면 그 본문대로 바로 이어서 한다).

## git 체크포인트

- 작업 하나가 자기 검증을 통과하면 바로 커밋한다. 메시지에 작업 ID를 넣는다(예: `M1-T2: 저장값 복원`).
- 커밋 짧은 해시(`git rev-parse --short HEAD`)를 PROGRESS.md `체크포인트 커밋`에 적는다.
- 검증이 실패한 상태로는 커밋하지 않는다. 그래서 마지막 체크포인트 커밋이 항상 "마지막으로 통과한 상태"다.
- git 저장소가 아니면 이 규칙 대신 PROGRESS.md에 변경 파일 목록을 남긴다.

## 컴팩션 뒤 재개

대화가 요약(컴팩션)됐거나, 지금까지 무엇을 했는지 기억이 확실하지 않으면 기억으로 이어 가지 않는다. PROGRESS.md 맨 위의 `재개 순서`를 그대로 따른다.

## scope 잠금

다음은 금지한다:
- 무관한 모듈을 다시 작성
- PLAN.md에 명시되지 않은 public API 변경
- SDD.md에 명시되지 않은 DB 스키마 변경
- 검증을 통과시키기 위해 테스트를 삭제·skip(사람이 답으로 뺀 기준의 시험은 예외)
- 이해 없이 에러를 침묵 처리
- 좁은 문제를 광범위한 refactor로 해결
- 검증 명령 자체를 다른 명령으로 교체(사람이 답으로 바꾼 기준은 예외)
{TASK_TYPE_SCOPE_ADDITIONS}

## 방향 재확인 규칙

접근법을 바꾸기 전에:

1. 골 문장을 다시 읽는다.
2. {PRD_FILE}의 Non-goals를 다시 읽는다.
3. PLAN.md의 현재 마일스톤을 다시 읽는다.
4. 다음 수정이 현재 마일스톤에 직접 기여하는지 확인한다.

## 되돌리기 규칙

되돌릴 기준점은 **마지막으로 검증을 통과한 git 커밋**(PROGRESS.md `체크포인트 커밋`의 마지막 해시)이다. 자기 자신의 실패 변경만 되돌린다. 단, 다음 중 하나일 때:
- 변경이 검증을 더 악화시켰을 때
- 무관한 변경을 함께 들여왔을 때
- PRD / PLAN과 충돌할 때

사용자가 수동으로 만든 변경은 명시적 지시 없이 절대 되돌리지 않는다.
````

---

## D. PLAN.md

`{MILESTONES_BLOCK}` 은 마일스톤 1~5개의 반복.

````md
# PLAN — {PROJECT_NAME}

## 목표

{GOAL_ONE_LINER}

## 참조 문서

- {PRD_FILE}
- VALIDATION.md
- RECOVERY.md
- PROGRESS.md
- acceptance.json
- VERIFY.md (골 끝 증인 판정)

{MILESTONES_BLOCK}

## 최종 완료 기준

아래가 모두 사실이면 골이 끝난다. 체크박스로 두지 않는다 — 상태의 정본은 위 작업 줄 마커와 `acceptance.json`이다.

- 모든 작업 줄이 `[x]`다 (완료를 막지 않는 사람 확인 항목만 `[!]`로 남을 수 있다)
- VALIDATION.md 필수 검증 표의 모든 명령이 기대 결과대로 끝났고, 그 출력과 종료 코드가 대화에 있다
- `acceptance.json`의 모든 `passes`가 `true`이고 `evidence`가 채워져 있다
- VERIFY.md 증인 판정이 ACCEPT다 (판정 줄과 `witness-report.json` 경로가 대화에 있다. UNKNOWN은 VERIFY.md `판정과 환류`대로 남은 항목을 모두 닫으면 ACCEPT로 본다)
- scope 위반이 없다
````

마일스톤 1개 형식:

```md
## 마일스톤 {N}: {MILESTONE_NAME}
- 목적: {MILESTONE_PURPOSE}
- 범위(Scope): {MILESTONE_SCOPE}
- 완료 조건: {MILESTONE_COMPLETION}
- 검증: {MILESTONE_VALIDATION}

작업 (상태: `[ ]` 대기 · `[>]` 진행 · `[x]` 완료 · `[!]` 사람 대기)
{MILESTONE_TASK_ROWS}
```

**`{MILESTONE_PURPOSE}` 생성 규칙 (v0.7.2)** — 진행 보드(playmaker)가 마일스톤 설명으로 보여 주는 줄이다.
- 이 마일스톤을 왜 하는지, 끝나면 무엇이 생기는지를 쉬운 말 한 문장으로 쓴다(60자 안팎). 예: `- 목적: 세 방식이 같은 조건에서 끝까지 돌아가는지 첫 과제로 먼저 확인한다`
- 범위 줄을 다시 옮겨 적지 않는다. 범위는 "무엇을 하나", 목적은 "왜 하나·끝나면 뭐가 남나"다.
- 줄 이름은 `output_lang`으로 옮긴다(en: `- Purpose:`). 이어가기 분기·사람이 쓴 기존 PLAN에는 소급 삽입하지 않는다.
- 범위·완료 조건 줄과 `## 목표`의 `{GOAL_ONE_LINER}`에도 아래 쉬운 말 규칙을 적용한다. 보드는 이 줄들을 그대로 "하는 일"·"다 되면"·"목표"로 보여 준다.

**`{MILESTONE_TASK_ROWS}` 생성 규칙 (v0.7.0)** — 세부 작업 상태의 정본이다.
- 범위·완료 조건·검증을 실행 가능한 작업 단위로 나눈다. 마일스톤마다 2~6개.
- 각 행은 `- [ ] M{N}-T{K}: <동사로 끝나는 작업 한 문장>`. `M{N}-T{K}`는 안정 ID — 번역·변경하지 않는다.
- 마지막 작업은 그 마일스톤의 검증 실행으로 둔다(예: `- [ ] M2-T4: 마일스톤 검증을 돌려 결과를 VALIDATION.md 표에 적고 커밋한다`).
- 마지막 마일스톤의 맨 끝 작업은 증인 판정이다: `- [ ] M{N}-T{K}: 새 맥락의 증인에게 VERIFY.md대로 판정을 받아 결과를 PROGRESS.md에 적는다`.
- 실행 중에는 **마커만** 바꾼다: 시작 `[>]`, 완료 `[x]`, 사람 판단·외부 입력 대기 `[!]`. 작업 문장·범위·완료 조건·검증 문장은 수정하지 않는다(사람이 부탁의 답으로 빼거나 바꾼 것만 예외다. RECOVERY.md를 따른다).
- `[>]`는 한 번에 하나만 둔다. 다음 작업을 `[>]`로 바꾸기 전에 지금 작업을 `[x]` 또는 `[!]`로 정리한다.
- `[x]`는 그 작업의 검증 출력과 종료 코드를 대화에 보인 뒤에만 쓴다.
- 작업을 추가해야 하면 그 마일스톤 맨 끝에 다음 번호로 덧붙인다. 기존 번호는 재사용하지 않는다.
- `작업 (상태: ...)` 안내 줄은 `output_lang`으로 옮긴다(en: `Tasks (status: [ ] waiting · [>] doing · [x] done · [!] needs human)`). `##` 헤딩이 아니므로 §헤딩 맵 검사 대상이 아니다.
- 이어가기 분기·사람이 쓴 기존 PLAN에는 소급 삽입하지 않는다.

**쉬운 말 규칙 (v0.7.1)** — 작업 행과 `{MILESTONE_NAME}`은 진행 보드(playmaker)에 카드 한 장으로 따로 보인다. PRD를 읽지 않은 사람이 그 한 줄만 보고도 무엇을 하는지 알아야 한다.
- PRD 안에서만 통하는 약칭·코드명(예: "A팔·C팔", "T1·T2", "원장", "하네스", "답변 카드")을 그대로 쓰지 않는다. 일반 단어로 풀어 쓰고, 꼭 써야 하면 처음 나올 때 괄호로 뜻을 붙인다(예: "비교 실험의 세 가지 실행 방식(팔)").
- 비유·은어·업계 속어를 쓰지 않는다. 실험·업무 용어를 빌린 표현("팔(arm)", "하네스", "원장", "파일럿", "시드", "런", "블라인드 패키지")은 그 대상을 가리키는 평범한 말("실행 방식 A", "실행 기록 스크립트", "기록표", "시험 실행", "출발 재료", "실행 1회", "이름을 가린 사본")로 바꾼다. PRD가 그런 말을 썼어도 PLAN에는 풀어 쓴다.
- 과제·대상을 코드명(T1·T2)으로만 부르지 않는다. "첫 과제(T1 sejong-gwageo)"처럼 처음엔 무엇인지 붙이고, 그 뒤엔 "첫 과제"처럼 순서나 이름으로 부른다.
- 한 줄에 주된 일 하나만 쓴다. "~이 생기면 ~하고 ~한다"처럼 조건·동작이 셋 이상 이어지면 작업을 나눈다.
- "기록한다"·"처리한다"·"검증한다"만으로 끝내지 않는다. 무엇을 어디에 남기는지, 끝나면 무엇이 생기는지 쓴다.
- 커밋 해시·파일 경로 같은 식별자는 꼭 필요할 때만 문장 끝 괄호에 둔다.
- 작업 문장은 40자 안팎, 마일스톤 이름은 20자 안팎을 넘기지 않는다.
- 예: ✗ `M2-T3: 세 팔의 질문을 답변 카드로 처리하고 개입을 원장에 기록한다` → ✓ `M2-T3: 실행 중 나온 질문에 미리 정한 답을 주고, 사람이 끼어든 횟수를 기록표에 적는다`
- 예: ✗ 마일스톤 `T1 파일럿 3팔 실행` → ✓ `첫 과제로 시험 실행`
- 예: ✗ 목표 `T1~T3 × A·B·C 팔 9런을 ... 블라인드 채점으로 비교` → ✓ `개발 과제 3개를 세 가지 방식으로 한 번씩, 모두 9번 개발시키고 ... 이름 가린 채점으로 비교한다`
- 이 규칙은 PLAN의 목표·목적·범위·완료 조건과 VALIDATION·RECOVERY·PROGRESS 본문 문장에도 똑같이 적용한다. 명령어·파일명·`{SLOT}`·작업 ID는 바꾸지 않는다.
- PROGRESS.md `## 부탁`의 부탁·이유·답·주의 칸은 개발을 모르는 사람이 읽는다.

---

## E. PROGRESS.md (초기 빈 템플릿)

`## 재개 순서`는 고정 문구다 — 항상 파일 맨 위에 두고 실행 중에 고치지 않는다. 그 바로 아래가 `## 부탁`이고, Step 8 요약은 `## 부탁` 섹션 아래에 넣는다.

````md
# PROGRESS

## 재개 순서

골을 처음 시작할 때, 대화가 요약된 뒤, 기억이 확실하지 않을 때 이 순서를 그대로 따른다.

1. 이 파일(PROGRESS.md)을 끝까지 읽는다. `## 부탁`에 `[!]`가 있으면 그 절 첫 문단대로 먼저 정리한다. 부탁 번호가 없는 `BLOCKED:` 줄이 남아 있으면 그 사유부터 보고, 풀렸으면 `~~`로 긋는다.
2. PLAN.md에서 `[>]` 줄을 찾는다(여럿이면 맨 위부터 한다). 없으면 첫 `[ ]` 줄이 다음 작업이다.
3. `git log --oneline -5`로 마지막 체크포인트 커밋을 확인하고 아래 `체크포인트 커밋`과 맞는지 본다.
4. VALIDATION.md 필수 검증 명령을 한 번씩 돌려 지금 상태를 확인하고, 출력과 종료 코드를 대화에 보인다.
5. 그 작업부터 이어서 한다.

## 부탁

답이 버튼으로 오든 대화로 오든 다른 일보다 먼저 정리한다. `확인` 줄로 정말 풀렸는지 보고, 풀렸으면 `[!]`를 `[x]`로 바꾸고 `- 결과: <날짜> <받은 답>`을 더한다(줄은 지우지 않는다). 풀린 `BLOCKED:` 줄은 모두 `~~`로 긋고 작업 마커를 `[>]`로 되돌려 이어서 한다. 안 풀렸으면 `[!]`로 두고 무엇이 아직인지 `이유`에 더한다.

(없음)

## 현재 골

{GOAL_ONE_LINER}

## 현재 마일스톤

마일스톤 1 시작 전

## 체크포인트 커밋

작업이 검증을 통과해 커밋할 때마다 한 줄씩 더한다. 작업이 끝났는지는 PLAN.md 마커가 정본이고, 이 표는 되돌릴 기준점을 찾는 기록이다.

| 작업 ID | 커밋 | 통과한 검증 |
| --- | --- | --- |

## 마지막 검증 결과

```text
(골 실행 전)
```

## 실패 시도

| 시도 | 변경 | 결과 | 배운 점 |
| --- | --- | --- | --- |

## 결정 기록

모호한 점이 생기면 되돌리기 쉬운 기본값을 골라 여기에 적고 계속한다. 되돌리기 어려운 결정만 RECOVERY.md의 BLOCKED 종료로 넘긴다.

| 날짜 | 결정 | 이유 | 되돌리기 쉬움? |
| --- | --- | --- | --- |

## 현재 가장 안정적인 상태

골 실행 전 — 초기 상태

## 다음 단계

PLAN.md의 마일스톤 1부터 시작

## 리스크 / 블로커

{OPEN_QUESTIONS_FROM_PRD_OR_NONE}

막혀서 멈출 때는 이 섹션에 `BLOCKED:` 한 줄을 적는다(형식은 RECOVERY.md). 사람이 정하거나 할 일은 위 `부탁`에 적는다.

## 인수인계 메모

이 PROGRESS.md는 골잡이가 생성한 실행 로그다. 작업 상태의 정본은 PLAN.md 체크리스트(`[ ]`/`[>]`/`[x]`/`[!]`), 완료 기준의 정본은 `acceptance.json`이다. 이 파일에는 커밋 해시·검증 요약·결정·리스크·인수인계를 체크포인트마다 남긴다.
````

---

## F. goal-command.md (작업 유형별 본문 — 6종)

### 왜 짧게 쓰나

`/goal`의 완료 판정은 작고 빠른 모델이 **조건 문장과 대화만 보고** 내린다. 그 모델은 명령을 실행하지도, 파일을 읽지도 않는다. 그래서 조건은 절차서가 아니라 "대화만 보고 끝났는지 판단할 수 있는 문장"이어야 한다. 절차(어떻게 고치고, 어떻게 복구하는지)는 PLAN.md·RECOVERY.md에 두고 조건에는 넣지 않는다.

좋은 조건의 뼈대 (이 순서로 한 문단):

1. **끝난 상태 하나** — PLAN.md 작업이 모두 `[x]`이고 VALIDATION.md 필수 검증이 통과한다(작업 유형마다 조금 다르다).
2. **증거를 대화에 남기는 규칙** — "각 검증 명령의 실제 출력과 종료 코드(exit code)를 대화에 그대로 보인다". 판정 모델이 볼 수 있는 것은 대화뿐이다.
3. **첫 행동** — `{PRD_FILE}`, PLAN.md, VALIDATION.md, RECOVERY.md, PROGRESS.md를 읽고 재개 순서를 따른다.
4. **작업 상태 규칙** — PLAN.md 마커 `[>]`/`[x]`/`[!]`, PROGRESS.md를 업데이트.
5. **지켜야 할 제약** — scope 확장 금지, 테스트를 지우거나 건너뛰지 않기, 작업 유형별 금지 하나.
6. **막혔을 때의 출구** — 같은 검증이 3회 실패하거나 구조적으로 막히면 RECOVERY.md의 틀대로 PROGRESS.md `## 부탁`에 적고 `BLOCKED:` 한 줄을 남긴 뒤 멈춘다 — 이것도 정당한 종료다. 이 출구가 없으면 판정 모델이 계속 "아직"이라고 답해 같은 자리를 맴돈다.

규칙:
- **목표 600자 이하, 빈 줄 없는 한 문단.** 상한 4,000자는 공식 제한일 뿐이다. 600자를 넘으면 `compact-strategy.md`의 줄이기 단계를 먼저 적용한다.
- 마일스톤 목록·실패 처리 절차·검증 명령 전체를 조건에 옮겨 적지 않는다.
- 아래 F-1~F-6은 한국어 표기 예시다. 생성 시 `output_lang`으로 옮기되, PROTECTED_CLAUSES P1~P5와 추가 검사(BLOCKED 출구·출력/종료 코드 증거) 앵커가 계속 매칭되어야 한다(Step 7, `compact-strategy.md`). `output_lang`이 ko/en이 아니면 각 앵커에 ko 또는 en 표현을 남긴다.
- 영어 렌더링 예(F-2): `/goal Done when every task in PLAN.md is [x] and all VALIDATION.md required checks pass. Show each check command's real output and exit code in the conversation. First Read {PRD_FILE}, PLAN.md, VALIDATION.md, RECOVERY.md, PROGRESS.md and follow the PROGRESS.md resume order. ... Do not expand scope beyond {PRD_FILE} and PLAN.md ... Update PROGRESS.md after each task. If the same check fails 3 attempts or you are structurally blocked, write the request in PROGRESS.md `## Requests` using the RECOVERY.md form, leave one BLOCKED: line, and stop. That is a valid end.`

공통 꼬리(모든 F에 그대로 붙는 부분, `{TYPE_CONSTRAINT}`만 유형별로 바뀜):

```text
각 검증 명령의 실제 출력과 종료 코드(exit code)를 대화에 그대로 보이고, acceptance.json은 그 검증을 돌린 뒤에만 `passes`를 바꾼다. 마지막에 VERIFY.md 증인 판정 ACCEPT를 대화에 보이고, REJECT면 RECOVERY.md대로 고쳐 다시 받는다. 먼저 {PRD_FILE}, PLAN.md, VALIDATION.md, RECOVERY.md, PROGRESS.md를 읽고 PROGRESS.md의 재개 순서를 따른다. 작업을 시작하면 PLAN.md의 해당 줄을 `[>]`, 끝나면 `[x]`, 사람 판단이 필요하면 `[!]`로 바꾸고, 작업마다 PROGRESS.md를 업데이트한다. {PRD_FILE}와 PLAN.md 밖으로 scope 확장은 금지하고 {TYPE_CONSTRAINT}, 테스트를 지우거나 건너뛰지 않는다. 같은 검증이 3회 실패하거나 구조적으로 막히면 RECOVERY.md의 틀대로 PROGRESS.md `## 부탁`에 적고 `BLOCKED:` 한 줄을 남긴 뒤 멈춘다 — 이것도 정당한 종료다.
```

아래 각 유형은 **끝난 상태 문장**과 `{TYPE_CONSTRAINT}`만 정한다. 실제 본문 = `/goal ` + 끝난 상태 문장 + 공통 꼬리.

### F-1. 버그 수정

- 끝난 상태: `{BUG_NAME} 버그를 재현하는 테스트가 통과(exit 0)하고, PLAN.md의 모든 작업이 `[x]`이며 VALIDATION.md 필수 검증이 모두 통과하면 완료다.`
- `{TYPE_CONSTRAINT}`: `{NO_TOUCH_AREAS}는 바꾸지 않으며`
- PLAN.md 첫 작업은 "버그를 재현하는 실패 테스트를 먼저 만든다"로 둔다(수정 전 재현은 조건이 아니라 PLAN·RECOVERY의 절차).

### F-2. 기능 구현

- 끝난 상태: `PLAN.md의 모든 작업이 `[x]`이고 VALIDATION.md 필수 검증이 모두 통과하면 완료다.`
- `{TYPE_CONSTRAINT}`: `Non-goals는 구현하지 않으며`

### F-3. UI 구현

- 끝난 상태: `PLAN.md의 모든 작업이 `[x]`이고, VALIDATION.md 필수 검증(빌드·스크린샷 저장 명령 포함)이 모두 통과하면 완료다.`
- `{TYPE_CONSTRAINT}`: `기존 디자인 패턴과 design token을 바꾸지 않으며`
- 참조 화면과 눈으로 비교하는 일은 VALIDATION.md `사람 확인 항목`으로 둔다. viewport 목록({VIEWPORTS_LIST})은 스크린샷 명령과 PLAN 작업에 넣는다.

### F-4. 문서 집필

- 끝난 상태: `PLAN.md의 모든 섹션 작업이 `[x]`이고 VALIDATION.md의 문서 검사 명령(섹션·링크·lint)이 모두 통과하면 완료다.`
- `{TYPE_CONSTRAINT}`: `승인된 섹션의 톤·구조를 바꾸지 않으며`
- 한 번에 한 섹션씩 쓰고, 검사에 실패한 섹션은 그 섹션만 다시 쓰는 규칙은 PLAN 작업과 RECOVERY에 둔다.

### F-5. 마이그레이션

- 끝난 상태: `{MIGRATION_TARGET}의 새 경로가 VALIDATION.md의 계약 테스트와 패리티 체크를 모두 통과하고 PLAN.md의 모든 작업이 `[x]`이면 완료다.`
- `{TYPE_CONSTRAINT}`: `승인 없이 public API를 바꾸지 않으며`
- 읽기 목록에 `{SDD_INCLUDE}`(SDD가 있으면 `, SDD.md`)를 PLAN.md 앞에 넣는다. legacy 경로 유지·단계별 패리티 체크는 PLAN·RECOVERY에 둔다.

### F-6. 프롬프트 / eval 개선

- 끝난 상태: `eval 점수가 VALIDATION.md의 목표 점수 이상이고 PLAN.md의 모든 작업이 `[x]`이며 VALIDATION.md 필수 검증이 모두 통과하면 완료다.`
- `{TYPE_CONSTRAINT}`: `eval 데이터셋을 고치지 않고 한 번에 프롬프트 하나만 바꾸며`
- 베이스라인 점수 기록은 PLAN 첫 작업으로 둔다.

---

## G. acceptance.json (완료 계약)

Step 5에서 5개 문서와 함께 생성한다. PRD 완료 기준 중 **명령으로 확인할 수 있는 것**을 한 항목씩 적는다. 명령으로 확인할 수 없는 기준은 여기 넣지 않고 VALIDATION.md `사람 확인 항목`에 둔다(매핑 표의 id 칸은 `H{K}`).

```json
[
  {
    "id": "AC-01",
    "criterion": "{PRD 완료 기준 문장 — output_lang}",
    "check_command": "{이 기준을 확인하는 명령}",
    "passes": false,
    "evidence": ""
  }
]
```

규칙:
- 최상위는 배열이다. 각 항목은 정확히 `id`·`criterion`·`check_command`·`passes`·`evidence` 다섯 키를 가진다. 키 이름은 번역하지 않고, `criterion` 값만 `output_lang`으로 쓴다.
- 기준은 이번 골의 PRD 완료 기준에서만 뽑는다. PRD가 후속 Phase·범위 밖·가정 원장의 기본값으로 미룬 기능은 원 요청 문장에 있어도 항목으로 만들지 않는다. 대신 VALIDATION.md `사람 확인 항목`에 `범위 밖으로 미룸: <기능> (근거: <PRD 위치>)`로 적어 사람이 미룬 결정을 확인하게 한다.
- 생성 시 모든 `passes`는 `false`, `evidence`는 `""`다.
- 골 실행 중에는 `check_command`를 실제로 돌린 뒤에만 `passes`를 `true`로 바꾸고 `evidence`에 출력 요약·종료 코드·시각을 적는다. `id`·`criterion`·`check_command` 수정과 항목 삭제는 금지다(사람이 부탁의 답으로 정한 기준만 예외. RECOVERY.md의 답을 받은 뒤 순서를 따른다).
- `id`는 `AC-01`부터 차례로 붙이고 VALIDATION.md 매핑 표와 1:1로 맞춘다.
- 작업 상태의 정본은 여전히 PLAN.md다. 이 파일은 완료 기준(acceptance criteria)의 정본이다.

---

## H. VERIFY.md (증인 지시서)

골이 끝났다고 주장한 뒤, **골을 만든 세션이 아닌 새 맥락의 증인**이 깨끗한 클론에서 실제로 돌려 보고 판정한다. 골 세션이 스스로 채점하면 실호출 실패·CI 실패·원본 훼손을 놓치기 때문이다(2026-12 증인 실험: 읽기만 하는 리뷰어는 치명 결함 0/3). Step 5에서 다른 문서와 함께 만들고, 같은 폴더에 `verify_witness.py`(플러그인 `skills/goaljaby/scripts/verify_witness.py` 사본)를 둔다.

````md
# VERIFY — {PROJECT_NAME}

## 증인의 역할

너는 이 골을 만든 세션이 아니라 새 맥락의 증인이다. 결과물을 **실행해서** 판정한다. 읽고 그럴듯하다는 이유로 통과시키지 않는다.

- 증인은 코드를 고치지 않는다. 파일 수정·`git commit`·`git push`를 하지 않는다. 판정과 근거만 남긴다.
- 브라우저(헤드리스 포함: Chrome·Chromium·Playwright·puppeteer·selenium)를 실행하지 않는다. 브라우저가 있어야 확인되는 항목은 실행하지 않고 `unknown`으로 남긴다.
- 전체 상한은 10분(600초)이다. 시간이 모자라면 남은 항목을 `unknown`으로 남기고 끝낸다.
- 추론만으로 critical을 확정하지 않는다. 직접 실행해 관찰한 것(`observed: true`)만 critical이다.

## 실행

깨끗한 클론에서 아래 한 줄을 돌린다. 스크립트가 임시 폴더에 `git clone` → seed·work 체크아웃 → 격리 HOME → 보호 산출물 해시(전) → acceptance.json `check_command`·CI 게이트 실행 → 해시(후) → API 스모크 → seed 대비 변별력 검사를 한 번에 하고 `witness-report.json`을 쓴다.

```bash
python3 -I -X utf8 {OUTPUT_DIR}/verify_witness.py --repo {REPO_ROOT} --seed {SEED_REF} --work HEAD --prd {OUTPUT_DIR} --out {OUTPUT_DIR}/witness-report.json --timeout 600
```

- `{SEED_REF}`는 골 시작 커밋이다(PROGRESS.md `골 시작 기록`의 시작 커밋).
- 종료 코드 0 = ACCEPT, 1 = REJECT, 2 = UNKNOWN. 출력 한 줄과 종료 코드를 그대로 보인다.
- 스크립트를 돌린 뒤 `witness-report.json`의 `findings`·`unknowns`를 읽고, 필요하면 같은 클론 안에서 읽기 전용으로 원인을 더 확인해 `findings`의 근거를 보탠다(예: 500의 원인이 된 요청 파라미터).

## 준비

깨끗한 클론에서 검사를 돌리기 전에 필요한 준비 명령(의존성 설치, CI가 내려받는 미리 빌드된 바이너리 받기 등)을 한 줄씩 적는다. 줄 규칙: ``- `<명령>` ``. 증인 스크립트가 결과물 클론과 seed 클론 모두에서 검사 전에 돌린다. 준비가 실패하면 이후 실패는 환경 탓일 수 있어 `unknown`으로 남는다. CI 워크플로의 검사 명령(`run:`)은 스크립트가 자동으로 더한다.

{SETUP_ROWS_OR_NONE}

## API 스모크

결과물이 외부 API를 부르면 대표 요청을 한 줄씩 적는다. 줄 규칙: `- GET <전체 URL>` (쿼리 파라미터 포함, 시크릿은 넣지 않는다). 증인은 1회 실호출해 HTTP 상태와 요청 URL 전체를 남긴다. 429는 간격을 두고 다시 불러 그래도 429면 `unknown`(원인 미확정), 그 밖의 4xx·5xx는 `fail`이다.

{API_SMOKE_ROWS_OR_NONE}

## CI 게이트

레포에 CI가 돌리는 검사(lint·타입·문서 게이트 등)가 있으면 한 줄씩 적는다. 줄 규칙: ``- <이름>: `<명령>` ``. seed에서는 통과하는데 결과물에서 실패하면 회귀로 보고한다.

{CI_GATE_ROWS_OR_NONE}

## 차분 실행

기존 레포를 고치는 작업(brownfield)이고 결과물이 **이미 있던 기능이 파일·기록·장부를 저장하는 경로**를 건드리면 반드시 적는다. 같은 입력으로 그 기능을 돌리는 시나리오를 seed(변경 전)와 결과물에서 각각 실행해, 변경 전에도 만들어지던 기록이 그대로인지 본다. 커밋 diff와 테스트에는 안 보이고 실행할 때만 생기는 원본·해시 재작성은 이 방법으로만 잡힌다(2026-12 재실험: 계획 단계 원문과 sha256을 다시 쓰는 결함을 이것으로 잡음).

줄 규칙: ``- `<시나리오 명령>` | <비교할 경로1>, <경로2>`` — 명령은 클론 루트에서 실행되고, 경로는 클론 루트 기준(glob 가능)이다. 시나리오 스크립트는 레포 밖(`{OUTPUT_DIR}`)에 두고 절대 경로로 부른다. **입력은 두 종류를 모두 넣는다**: ① 변경 전에도 쓰던 형식의 입력, ② **요청이 새로 다루는 형식(새 섹션·필드·옵션)을 넣은 입력** — ②가 없으면 새 코드가 아예 실행되지 않아 회귀가 보이지 않는다(2026-12 재실험: 새 섹션 없는 입력만 써서 원문 재작성 결함을 놓침). seed는 새 형식을 모르는 채로 저장하므로, 결과물도 기존 기록은 같게 남겨야 한다. 비교 대상은 **요청이 바꾸라고 하지 않은 기존 기록**(단계 원문, 장부·index, 상태 파일 등)만 적는다 — 요청이 바꾸라고 한 출력 문서는 넣지 않는다. **기록류는 보수적으로 판단한다**: 변경 전에도 기능이 남기던 단계별 기록·원장·로그·인덱스·상태 파일은 요청이 *그 기록 자체*를 바꾸라고 명시하지 않는 한 보존 대상이다. 요청 문구가 애매하면(예: "계획 문서에 넣는다"가 최종 문서인지 단계 기록인지 불분명) 비교 대상에 넣는다 — 바뀌면 critical로 보고되고, 정말 의도라면 골 세션이 PRD 근거를 대고 사람 확인을 받는다. 출력 문서로 빼는 것은 요청이 직접 가리키는 최종 산출물(사람이 보는 승인·결과 문서 등)뿐이다. 시각·UUID·클론 경로 차이, JSON 키 추가, JSONL 행 추가·삽입은 허용되고, seed를 두 번 돌려도 달라지는 값(실행마다 바뀌는 값)은 스크립트가 알아서 뺀다. 기존 값·원문이 바뀌거나 사라지면 critical이다.

{DIFF_RUN_ROWS_OR_NONE}

## 브라우저 필요 항목

브라우저 없이는 확인할 수 없는 acceptance id를 적는다(`- AC-xx: 이유`). 증인은 이 항목을 실행하지 않고 `unknown`으로 남긴다.

{BROWSER_ONLY_ROWS_OR_NONE}

## 판정과 환류

- 판정: 검사 실패·보호 산출물 변경·API 실패 중 하나라도 있으면 REJECT / 그 밖에 `unknown`이 남으면 UNKNOWN / 모두 통과면 ACCEPT.
- seed(변경 전)에서도 통과하는 검사는 `non_discriminating`으로 표시된다 — 결과물을 가려내지 못하는 검사라는 뜻이며, 그것만으로 거절하지는 않는다. seed에 추적 파일이 없는 새 레포(greenfield)는 이 검사를 건너뛰고 그 사실을 `notes`에 적는다.
- 증인은 판정 줄(`ACCEPT`/`REJECT`/`UNKNOWN`)과 `witness-report.json` 경로, critical 지적 목록만 골 세션에 돌려준다.
- 증인 판정이 REJECT면 골 세션이 지적된 PLAN.md 작업을 `[ ]`로 되돌리고 RECOVERY.md 실패 루프로 고친 뒤 증인 재검증을 다시 받는다. 증인 재검증은 최대 3회이고, 3회째도 REJECT면 RECOVERY.md의 BLOCKED 종료대로 멈춘다.
- UNKNOWN이면 남은 `unknowns`를 PROGRESS.md `리스크 / 블로커`에 옮겨 적고 하나씩 닫는다. 골 세션이 그 항목을 직접 돌린 출력과 종료 코드가 대화에 있으면 닫힌 것이다(없으면 지금 돌려서 보인다). 사람이 눈으로 봐야만 알 수 있으면 RECOVERY.md의 BLOCKED 종료대로 `## 부탁`에 적고 멈춘다. 모두 닫히면 ACCEPT로 보고, 대화에 `ACCEPT`와 항목마다 닫은 근거, `witness-report.json` 경로를 보인다.
````

슬롯 규칙:
- `{SETUP_ROWS_OR_NONE}`: 레포 README·CI 워크플로의 설치·사전 빌드 받기 단계(예: `bun install --frozen-lockfile`, `uv sync`). 시크릿이 필요한 단계는 넣지 않는다. 없으면 `없음`.
- `{DIFF_RUN_ROWS_OR_NONE}`: brownfield이고 기존 저장·기록 경로를 건드리는 작업이면 시나리오 1개 이상(기존 기능을 고정 입력으로 여러 단계 실행 — 예: 기록 → 다음 단계 기록 → 최종 기록). 입력은 기존 형식과 요청이 새로 다루는 형식을 모두 포함한다. greenfield이거나 기존 기록 경로를 건드리지 않으면 `없음 (이유)`.
- `{API_SMOKE_ROWS_OR_NONE}`: PRD·코드에서 결과물이 부르는 외부 API를 찾아 대표 GET 1~3개. 없으면 `없음`. 인증 헤더가 필요한 API는 넣지 않고 `없음 (인증 필요 — 사람 확인 항목으로)`로 둔다.
- `{CI_GATE_ROWS_OR_NONE}`: `.github/workflows/`·`Makefile`·`package.json` scripts에서 CI가 돌리는 검사 명령. 브라우저를 띄우는 명령은 넣지 않는다. 없으면 `없음`.
- `{BROWSER_ONLY_ROWS_OR_NONE}`: acceptance.json 항목 중 브라우저 실행이 필요한 id. 없으면 `없음`.
- `{REPO_ROOT}`·`{OUTPUT_DIR}`는 절대 경로로 채운다. 헤딩은 §헤딩 맵의 VERIFY 행으로 `output_lang`에 맞춘다 — 증인 스크립트는 ko·en 헤딩(`## 준비`/`## Setup`, `## 차분 실행`/`## Differential Runs`, `## API 스모크`/`## API Smoke`, `## CI 게이트`/`## CI Gates`, `## 브라우저 필요 항목`/`## Browser-Only Checks`)을 읽는다.

---

## 슬롯 채움 순서 (Step 5 알고리즘)

1. Step 1 결과에서 `{PROJECT_NAME}`, `{PRD_FILE}`, `{GOAL_ONE_LINER}`, `{ACCEPTANCE_MAPPING_ROWS}`, `{OPEN_QUESTIONS_FROM_PRD_OR_NONE}` 추출
2. Step 2/3/4 인터뷰 결과에서 `{TASK_TYPE}`, 검증 명령 multiSelect, 마일스톤 확정 결과 추출
3. `task-type-templates.md`에서 `{TASK_TYPE}` 행을 읽어 `{REQUIRED_CHECK_ROWS}`, `{HUMAN_CHECK_ROWS_OR_NONE}`, `{TASK_TYPE_NOT_DONE_IF_ADDITIONS}`, `{TASK_TYPE_SCOPE_ADDITIONS}`, 사용할 /goal 템플릿(F-1~F-6) 결정. 사람이 해야 하는 검증은 위 "사람 없이 도는 골의 검증 규칙"대로 명령으로 바꾸거나 사람 확인 항목으로 옮긴다
4. 5개 파일 본문 + `acceptance.json` + `VERIFY.md`(§H) 생성, `verify_witness.py`를 같은 폴더로 복사. 마지막에 빈 `{...}` 슬롯 잔존 여부 확인 — 있으면 해당 줄 제거 또는 합리적 기본값으로 치환
5. goal-command.md는 F의 뼈대대로 한 문단으로 만들고 Step 6 길이 확인으로 전달(600자 이하면 그대로)
6. 새 PLAN의 각 마일스톤에 `{MILESTONE_PURPOSE}` 한 줄과 `{MILESTONE_TASK_ROWS}`(`- [ ] M{N}-T{K}: ...` 2~6행)를 생성한다 — 이어가기 분기에서는 생략
7. 작업 ID 중복·빈 작업 행이 없는지, `acceptance.json` id가 매핑 표와 1:1인지 확인한다(`check_consistency.py`, Step 7)
