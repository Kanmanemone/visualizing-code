# 구현 계획 · 코드 분석을 공유하는 단계별 시퀀스

**Spec Kit 기능** `001-zenuml-diagram-skill` · **개정일** 2026-12-14 · [요구사항](spec.md) · [코드 보기 호환성](../010-stepwise-code-convergence/spec.md)

## Summary

두 스킬의 진입점은 유지한다. 코드 직접 입력과 구조 뷰 입력은 공통 스코프 분석과 목적별 추상화를 거친다. 시퀀스는 확정된 트리에 관계 정보만 추가한다. 코드 기반 요청은 같은 분석으로 두 문서를 제공하고 설명 기반 요청은 시퀀스만 제공한다. 이 개정은 이전 단일 출력 및 ZenUML 전용 계획에 우선한다.

## Technical Context

| 항목 | 결정 |
|---|---|
| 언어와 환경 | 기존 Python 3.9+ 표준 라이브러리, Markdown, CSS, 기존 Node.js 검사·내보내기 도구와 Puppeteer 테스트 환경 |
| 저장 | 코드 보기의 기존 작업 디렉토리와 JSON, 시퀀스 Markdown 및 기존 피드백 로그. 새 DB·상주 서비스 없음 |
| 배포 | 프로젝트별 Agent Skills 폴더, Claude 링크, README의 PowerShell·POSIX 설치 경로. 구조 뷰 스킬은 직접 입력의 필수 의존성이 아님 |
| 대상 | VS Code 내장 Markdown 미리보기에서 조작. GitHub·미지원 환경 및 SVG·PNG·PDF는 전체 펼침 |
| 규모와 성능 | 사용자 지정 범위만 읽는다. 한 요청에서 같은 원본 수집과 추상화를 반복하지 않는다. 그룹 수에 관계없이 한 펜스와 그룹별 상태를 사용한다. 상태 조합별 화면 생성 금지 |
| 검증 | unittest, node:test, 렌더러별 브라우저 검사, 실제 VS Code 및 정적 출력 인수. [검증 가이드](quickstart.md) 참조 |

## Constitution Check

| 원칙 | 조사 전 | 설계 후 |
|---|---|---|
| I. 단순성 | 기존 모듈·설정·로그 재사용 | 통과. 직접 입력만 추가하고 인덱스 서버, 중복 분석기, 스킬별 공통 코드 사본을 만들지 않는다. |
| II. 기존 Spec | 활성 001에서 계획 | 통과. 코드 보기의 입력·묶음 계약은 기존 010에 반영하고 이 계획에서 함께 검증한다. |
| III. 출력 변동성 | 분석 범위·입력·발행 계약 변경 | 통과. 반복 실행에서 생기는 문구 차이를 기능 요구로 추가하지 않았다. |
| IV. 설정 | 기본값은 스키마가 소유 | 통과. 신규 설정 없이 기존 로더와 스키마를 재사용하고 문서와 테스트에 기본값을 복제하지 않는다. |

## Project Structure

### Documentation

[조사 근거](research.md) · [데이터 모델](data-model.md) · [분석 및 산출물 계약](contracts/sequence-analysis.md) · [검증](quickstart.md). 기존 [기본 계약](contracts/skill-interface.md)은 공통 요청 처리에 적용한다. 충돌 시 이번 개정이 우선한다.

### Source Code

| 프로젝트 상대 경로 | 변경 책임 |
|---|---|
| `.agents/skills/revealing-code-step-by-step/` | `scripts/stages.py`의 기존 준비·빌드 흐름에 직접 입력 추가. `SKILL.md`와 `stages.md`의 추상화 지침 및 설정 설명 정합화 |
| `.agents/skills/generating-sequence-diagrams/` | `SKILL.md`의 요청 분류와 공통 단계 호출, `references/`의 관계·형식별 규칙, `scripts/`의 사건 검증·표시 구간·호버 생성 |
| `.agents/skills/exporting-markdown-diagrams/scripts/` | 기존 펜스 추출과 문서 출력 재사용. 열려 있는 조작용 접은글이 인쇄에 새어 나오는지 확인 |
| `specs/001-zenuml-diagram-skill/`, `specs/010-stepwise-code-convergence/` | 관계·표시·설치 회귀와 스코프·직접 입력 회귀를 각 소유 영역에서 검증 |
| `README.md`, `README.ko.md` | 두 설치 방식과 수동 복사, 의존 폴더·백업·링크·설정 소유권 동기화 |

## Phase 0 · 기술 선택

[연구 기록](research.md)에 입력 결합, 비인접 그룹과 순서, 분류의 근거, 두 렌더러의 제약과 대안을 정리했다. 추가 사용자 결정은 없다. 실제 렌더링 제약은 아래의 구현 검증을 통과해야 한다.

## Phase 1 · 설계

### 1. 범위와 공통 입력 (FR-020~021a, 025, 010 FR-001b~003a)

기존 `prepare <view>`는 구조 뷰 파싱을 유지한다. `prepare-source`는 명시한 범위의 대상명, 원본 위치, 요청 상황과 기준 경로를 받아 같은 준비 단계로 합류한다. 선언이 여러 개면 범위 안에서만 구별하고 특정할 수 없을 때 질문한다. 경로를 정규화하고 링크를 해석한 뒤 범위를 검증한다. 범위 밖 정의가 필요해도 자동으로 따라가지 않는다.

구조 뷰 없는 경우 첫 장면은 요청에 명시된 상황만 쓰고 없으면 생략한다. 뷰에서 얻던 책임은 생성하지 않는다. 기존 `manifest["view"]` 기반 상대 경로 계산은 입력 기준 경로를 사용하고 이전 뷰 작업 파일도 읽는다. 기존 결과 정리 전에 원본·상위 경로·다른 요청과의 충돌을 검사한다. 임시 작업 결과를 검증한 후 교체하고 실패 시 앞선 성공 결과를 보존한다.

### 2. 분석과 추상화 (FR-022~025b, 010 FR-005b)

1. 기존 `mask_code`와 언어 프로필을 재사용해 행 범위, 호출 위치, 조건·반복·종료 경계를 보존한다. `build_tree`가 한 자식 계층을 압축해도 근거 위치는 남긴다. 설명 입력은 사건과 설명의 대응을 에이전트가 작성한다.
2. `tree_scopes`의 후위 순회에 맞춰 에이전트는 한 번 받은 사실에서 목적·묶음·미확정 관계를 판단한다. `check_outline`은 모든 자식의 유일한 소속과 선행 선언을 검사한다. 네 그룹 제한을 없애고 한 목적 단위로 묶는다. `plan_steps`의 전위 순회는 읽기 순서다. 전체 펼침이 원본과 일치해야 한다. 설명 입력도 사건 ID와 문장 위치를 같은 스코프 구조로 전달한다. 2단계의 소속·참조 검증과 읽기 순서 계산을 거쳐 확정한 노드만 3단계에 넘긴다. 코드 파싱과 행 대조는 생략한다.
3. 시퀀스에만 확정된 노드별 관계를 추가한다. 원본 전체 재순회나 동일한 호출 사실의 재질의를 하지 않는다. 실제 대상과 통신 종류를 독립적으로 판단한다. 부분 순서와 조건 경로를 지키고 분기·병렬·루프를 제어 블록으로 유지한다. 모순과 미확정의 처리는 [계약](contracts/sequence-analysis.md)을 따른다.

### 3. 표시 구간과 미리보기 (FR-026~030c)

- 실행 위치를 따라 연속 구간을 나누고 각각에 같은 부모의 그룹 ID와 고유 구간 ID를 준다. 실제 대응 호출은 기존 메시지로, 순수한 의미적 부모는 그룹 요약으로 표시한다. 전체 펼침에서도 실제 호출은 발생별로 한 번만 남는다.
- 각 렌더러는 동일한 관계와 원본 순서로 완전한 펜스를 생성한다. 최종 SVG의 메시지·참여자·제어 프레임을 발생 ID에 매핑한다. ZenUML의 자기 호출처럼 DOM 순서가 다르면 표시 위치와 제어 범위로 대조한다. 같은 문구로 대상을 추측하지 않는다.
- 조작은 그룹별 상태 하나와 각 구간의 전환 지점을 연결한다. 조상 상태로 가시성을 계산하고 구간별 높이 변화 누계로 뒤쪽 메시지와 프레임을 배치한다. 표시 중인 끝점·주체만 열로 남기고 화살표 끝과 생명선을 함께 맞춘다. 전체 화면을 상태마다 미리 만들지 않는다.
- 먼저 두 렌더러의 작은 예제로 미리보기 구조와 실제 배치 가능성을 검증한다. 지원하는 SVG에만 범위가 제한된 스타일을 적용한다. 클릭한 구간을 스크롤 기준으로 유지하고 문서 위쪽의 숨은 컨트롤로 포커스를 보내지 않는다. 텍스트 선택, 키보드, 배율 변경, 비인접 두 번째 구간의 전환을 실제 VS Code에서 확인한다. 지원 대상에서 실패하면 해당 단계 진행을 멈추고 설계를 보완한다. 정적 대체만으로 인수하지 않는다.

**T003–T005에서 검증할 가설** 생성 시점의 `preview.py`는 발생 순서와 제어 경로에서 렌더러별 구조 선택자와 그룹 상태 규칙을 만든다. 미리보기의 내장 렌더러가 SVG를 배치한 뒤 브라우저가 해당 규칙을 적용한다. Python이 사용자의 최종 DOM을 읽거나 문서가 스크립트를 주입한다고 가정하지 않는다. 고정 픽셀 좌표에 의존하지 않고 SVG의 기존 좌표·크기와 CSS로 구간 이동량과 열 너비를 표현할 수 있는지 먼저 확인한다.

검증자는 개발자 도구로 각 발생과 실제 선택자의 일대일 대응, 전환 전후 구간 경계와 클릭 지점의 화면 좌표, 열 중심과 화살표 끝을 기록한다. 같은 문구, 자기 호출, G–H–G의 뒤쪽 G에서 전환한 뒤 글꼴·배율 변경 및 미리보기 재생성 후에도 다시 측정한다. 자동 재배치나 상태별 위치 보존을 입증하지 못하면 T006 진행을 중단하고 설계를 재검토한다. 미지원 환경의 전체 펼침은 별도로 검증한다.

**T005 실측 반영 (2026-12-14)** 실제 VS Code 1.149.0에서 두 렌더러 모두 `viewBox`가 글꼴·배율 변경과 무관하게 불변이며 SVG 사용자 좌표 `translate`(Mermaid 행당 `-52px`, ZenUML 행당 `-32px`)와 `%` 조작 버튼이 비례 스케일함을 확인했다. 공유 `<input type="checkbox">`를 `position: fixed`로 두어 문서 상단 스크롤 점프를 막는다. 문서 스크립트 없는 순수 CSS 한계로 앞쪽 비인접 구간 압축 시 뒤쪽 구간은 압축량만큼 위로 이동하며, 남은 참여자의 x 좌표는 화살표 끝점 보존을 위해 이동하지 않는다.

**토글 배치·단계 번호·`*.stage.md`·공통 스타일 개정 (FR-016·018·031~033)** `apply_style.py`와 `settings.schema.json`/`settings.jsonc`의 `diagram.style`(`readable`/`default`)을 Mermaid·ZenUML 공통으로 확장해, `readable`이면 두 형식 모두 `light-dark(#fff, #1e1e1e)` `paint-order: stroke` 글자 테두리를 적용한다. `render_mermaid.py`는 `003`의 Okabe-Ito 6색 팔레트를 파스텔 톤(`rgba(..., 0.08~0.09)`)으로 서브그래프 `rect`마다 다르게 배정한다. `preview.py`는 상단 컨트롤러 대신 다이어그램 내부 각 서브그래프 상단에 같은 Okabe-Ito 강조색을 띤 클릭 가능한 서브그래프 헤더 탭(`.seq-sub-tab`)을 배치한다. `interactions.py`의 `format_step_prefix`와 `stages.py`의 `*.stage.md` 출력은 유지한다.
- 합리성 평가와 원본 링크를 먼저 만든 뒤 모델 재호출 없이 개별 호버를 조립한다. 태그는 호버 전용이다. ZenUML 스타일·주석 검사와 공통 조작 스타일의 소유 범위를 분리한다. 인쇄·내보내기에는 조작용 요소만 제외하고 평가와 전체 펜스를 유지한다.

### 4. 배포와 검증 순서

미리보기 위험 검증 → 기존 코드 보기 회귀와 직접 입력 → 분석 인계 및 관계 검증 → 양쪽 표현과 호버·내보내기 → 실제 설치·인수 순으로 확인한다. 두 스킬의 설정과 링크를 독립적으로 보존하며 시퀀스 설치가 기존 코드 보기 설정을 덮어쓰지 않도록 한다. 기존 `tasks.md`는 이전 범위의 기록이며 이번 작업 분해는 후속 단계에서 작성한다.

## Complexity Tracking

헌법 예외는 없다. 새 파서 서비스나 별도 미리보기 확장을 도입하지 않는다.

---

## 이전 설계 기록

아래는 이전 버전의 기록이다. 경로, 지원 형식, 의존성, 출력 규칙과 검증 방법이 다르면 위 개정을 따른다.

### Implementation Plan: ZenUML Diagram Skill

**Branch**: `001-zenuml-diagram-skill` | **Date**: 2026-07-27 | **Spec**: [spec.md](spec.md)

**Input**: [spec.md](spec.md)

## Summary

자연어로 설명된 프로세스를 입력받아, 명시된 내용만 반영한 정확하고 군더더기 없는 ZenUML 시퀀스 다이어그램 DSL을 생성하는 Claude Code Skill을 만든다. 기술적 접근: 실행 가능한 코드가 아니라 `.claude/skills/<name>/`에 번들링되는 지침·참조 문서 형태로 구현한다 — SKILL.md에 생성/자기검증/명확화/출력-파일 워크플로를 담고, `mermaid-js/zenuml-core`의 `docs/DSL_SYNTAX.md`(MIT)를 재구성한 문법 레퍼런스를 별도 참조 파일로 1단계 깊이에 번들링해 네트워크 접근 없이 동작하도록 한다. 자기검증을 통과한 다이어그램은 채팅 응답에 코드로 노출하지 않고, ZenUML 원문을 Mermaid `zenuml` 코드펜스 형태로 저장소의 `.zenuml/`(gitignore 처리됨) 아래 파일에 저장한 뒤, 그 파일을 가리키는 상대 경로 링크만 응답에 남긴다(FR-011) — Claude Artifact 방식은 발행 시 클라이언트가 자동으로 미리보기를 띄우는 동작을 억제할 수 없어 폐기했고, VS Code 1.121+가 마크다운 프리뷰에서 Mermaid `zenuml` 타입까지 네이티브로 렌더링하는 것을 실측으로 확인해 별도 번역 없이 원문을 그대로 저장하는 로컬 파일 방식을 채택했다(research.md 참조).

## Technical Context

**Language/Version**: N/A — 실행 코드가 없는 Markdown 기반 Skill(지침 + 참조 문서 번들). Claude Code Skill 포맷(YAML frontmatter + Markdown 본문)을 사용한다.

**Primary Dependencies**: 없음 — 외부 라이브러리/런타임 의존성 없이, Claude Code가 파일시스템에서 읽는 정적 Markdown 파일로만 구성된다.

**Storage**: 영속 데이터베이스는 없음. 다만 FR-011에 따라 런타임에 생성되는 다이어그램 출력 파일을 프로젝트 루트의 `.zenuml/`에 저장한다 — 이 디렉터리는 `.gitignore`에 포함되어 있어 버전관리 대상이 아니다(research.md, Decision: 출력 파일 위치와 이름).

**Testing**: 자동화된 테스트 프레임워크 없음(코드가 없으므로). 대신 Anthropic 공식 skill 저작 가이드의 "평가 먼저 만들기(evaluation-driven development)" 권장에 따라, spec.md의 User Story 1~3과 Edge Case를 커버하는 대표 프롬프트 시나리오(최소 3개)를 `quickstart.md`에 정의하고, 수동으로 실행해 성공 기준(SC-001~SC-005) 충족 여부를 검증한다.

**Target Platform**: Claude Code (CLI/IDE) — 이 저장소의 기존 `.claude/skills/*`와 동일한 실행 환경.

**Project Type**: single — 별도 프론트엔드/백엔드 구분이 없는 단일 skill 모듈 추가.

**Performance Goals**: N/A — 런타임 서비스가 아니므로 처리량/응답시간 같은 성능 목표가 적용되지 않는다. 응답 속도는 일반적인 Claude 대화 응답 속도를 따른다.

**Constraints**:
- Claude API 실행 환경은 네트워크 접근이 없으므로, ZenUML 문법 레퍼런스는 반드시 skill 디렉터리 내부에 번들링돼야 한다 (research.md, Data & Constraints).
- Anthropic 공식 가이드 권장에 따라 SKILL.md 본문은 약 500줄 이내로 유지하고, 상세 문법은 별도 참조 파일로 분리해 SKILL.md에서 1단계 깊이로만 링크한다.
- `references/syntax.md`는 `mermaid-js/zenuml-core`의 `docs/DSL_SYNTAX.md`(MIT)를 재구성한 것이므로, 원출처 및 라이선스 고지를 유지해야 한다(spec.md FR-009).
- 출력 파일은 새 렌더러를 구축하지 않고 VS Code가 이미 내장한 Mermaid 렌더링만 사용한다 — 파일 저장이 불가능한 환경에서는 채팅 응답에 ZenUML DSL 텍스트를 직접 제공한다(spec.md FR-011, Edge Cases).
- `.zenuml/`은 생성물 디렉터리이므로 `.gitignore`에 포함되어야 한다(research.md, Decision: 출력 파일 위치와 이름).

**Scale/Scope**: 단일 skill 디렉터리(`SKILL.md` + 참조 파일 1개), 시퀀스 다이어그램 전용, 개인(저장소 소유자) 사용 전제 (spec.md Assumptions).

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md`는 아직 `[PROJECT_NAME]` 등 템플릿 placeholder 상태이며 비준된(ratified) 원칙이 없다 — 대조할 공식 게이트가 존재하지 않는다. 따라서 이번 계획 단계에서는 Constitution Check를 **적용 불가(N/A)** 로 처리하고 위반 사항 없음으로 진행한다. 추후 constitution이 채워지면 이 계획을 재검토해야 한다.

**Post-Phase 1 재확인**: Phase 1 설계(data-model.md, contracts/, quickstart.md) 완료 후에도 constitution이 여전히 placeholder 상태임을 재확인함 — 상태 변화 없음, 게이트 여전히 N/A.

## Project Structure

### Documentation (this feature)

```text
specs/001-zenuml-diagram-skill/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   └── skill-interface.md
├── checklists/
│   └── requirements.md  # /speckit-specify output
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
.claude/skills/generating-zenuml-diagrams/
├── SKILL.md              # 워크플로: 생성 → 안티패턴 자기검증 → (필요시) 명확화 질문 → .zenuml/ 출력 파일 링크
└── references/
    └── syntax.md          # ZenUML DSL 문법 레퍼런스 (mermaid-js/zenuml-core docs/DSL_SYNTAX.md 재구성, MIT 출처 고지 포함)
```

**Structure Decision**: 이 기능은 전통적인 애플리케이션이 아니라 Claude Code Skill이므로, "Option 1/2/3" 소스 구조가 적용되지 않는다. 실제 산출물은 이 저장소가 이미 사용 중인 패턴과 동일하게 `.claude/skills/<skill-name>/` 아래에 `SKILL.md` + 참조 파일 1개로 구성되는 단일 skill 모듈이다(research.md, Prior Art — 저장소 내 기존 15개 speckit skill과 동일 패턴). 별도의 `src/`, `tests/`, 백엔드/프론트엔드 분리는 필요하지 않다.

## 2026-11-21 토큰 효율 보완 계획

`SKILL.md`의 트리거 설명과 중복 예시를 줄인다. 문법 reference와 근거 제한,
자기검증, 출력 계약은 정확성 경계이므로 유지한다. 새 스크립트나 의존성은
추가하지 않으며 피드백 로그 자동화는 002에서 다룬다.

## 2026-11-23 읽기 쉬운 시퀀스 다이어그램 계획 (FR-012, FR-015, FR-016, 007 FR-015d)

- `SKILL.md` "Generation rules": FR-015 작성 규칙 bullet(상태 변경은 호출 위 주석, 상태만 바꾸는 조건 가지는 블록 위 `// → 결과`와 빈 블록, 라벨은 함수와 인자, 자기 메시지는 실제 자기 호출만). "Self-check"의 출력 파일 항목과 "Output and logging"에 `apply_style.py` 실행(저장 직후, 로그 전)을 넣는다.
- `references/syntax.md` "Comments & styling": 빈 블록 안 주석은 그려지지 않는다는 사실 한 줄.
- `scripts/apply_style.py`(새 파일, 표준 라이브러리): `apply_style.py <output> [--style=readable|zenuml-default]`. 같은 폴더의 `read_settings.load_settings`로 `diagram.style`을 읽고, 명령줄 값이 허용되면 우선한다(아니면 `⚙️ 설정 안내`). 파일에서 기존 `<details class="zenuml-style">…</details>`를 지우고, `readable`이면 고정 블록을 끝에 붙인다. 다이어그램 코드펜스는 건드리지 않는다. 블록 CSS는 research "스타일 블록"의 값.
- `settings.schema.json`·`settings.jsonc`: enum `diagram.style`(`readable`, `zenuml-default`, tokenImpact `[0]`)과 한국어 주석.
- 테스트: `specs/001-zenuml-diagram-skill/test_apply_style.py`(블록 추가·교체·제거, 코드펜스 불변, 배포 설정과 schema 기본값 일치).
- 007 문서: data-model 옵션 표와 settings-contract에 `diagram.style`.

**Constitution Check (2026-11-23)**: I — 새 파일은 스크립트 하나와 테스트 하나. 블록은 고정 문자열이고 분기는 두 값뿐이다. 스크립트로 둔 이유는 규칙만으로 정해지는 출력을 모델이 매번 쓰지 않게 하기 위함이다(토큰·변동성). II — 001·007 개정. III — 요구사항 변경. IV — 기본값은 schema와 배포 설정에만, 테스트는 schema와 비교. 위반 없음.

## 2026-11-24 주석 왼쪽 여백 계획 (FR-016)

- `scripts/apply_style.py`의 `BLOCK`에서 `.comment-text` 규칙에 조건식과 같은 `transform: translateX(6px)`를 더한다. ZenUML은 주석을 다음 문장의 x에 그대로 그리므로 조건 블록 밖 주석도 같이 6px 옮겨지지만, 주석이 놓이는 자리에서 6px는 겹침을 만들지 않는다. 블록 밖만 남기는 선택자는 ZenUML SVG에 주석이 블록 안인지 밝히는 표시가 없어 쓸 수 없다.
- research.md의 스타일 블록을 같게 맞춘다. 테스트는 `BLOCK`과 비교하므로 바꿀 것이 없다.

**Constitution Check (2026-11-24 주석 여백)**: I~IV 모두 해당 없음(CSS 선언 하나). 위반 없음.

## Complexity Tracking

*No constitution violations to justify — Constitution Check is N/A (no ratified constitution). This section is intentionally empty.*

## 2026-12-14 표현 선택과 저장 경로 (FR-017~019)

헌법 확인 I~IV 통과. 기존 001과 007의 설정 로더와 로그 도구를 재사용한다. 새 의존성이나 중간 파일 없이 SKILL.md에서 공통 사실을 한 번 정리하고 선택된 문법만 읽는다. 표현별 지침은 references에 둔다. ZenUML 도구는 실제 펜스도 확인한다. 기본값은 스키마에서만 결정한다.
기존 002 로그, 003 구조도, 사용 예시, 벤치마크와 Claude 링크도 함께 맞춘다. 단계별 문서와 내보내기는 입력 파일을 기준으로 하므로 경로를 고정하지 않는다.

## 2026-12-15 발췌한 코드 (FR-035, SC-036)

헌법 I~IV 확인. 001의 생성 경로에서 Python 표준 라이브러리로 010의 기존 산출물을 한 번 읽는다. 설정이나 별도 모델 입력은 추가하지 않는다. 표시 설정 구현은 별도 범위다.

- 단계 문서의 마지막 원문 펜스를 manifest의 범위·해시와 대조한다. confirmed-tree의 revealOrder와 nodeIndex를 manifest의 실제 줄 목록에 연결한다. 시작·끝 번호만으로는 하위 단계까지 포함되므로 소속 줄을 사용한다.
- 간선은 stageSteps와 근거 링크, 분기는 기존 원문 링크의 조건이 속한 단계로 제한한다. 기존 근거에 인용된 식이 링크 범위의 다른 단계에 있으면 그 구문에 속한 줄만 추가한다. 붙여넣기는 itemId로 대응한다. 중복을 제거하고 원문 순서로 정렬해 누락 구간마다 자동으로 한 줄을 넣는다. 사용자 지정 경로 외의 링크는 읽지 않는다.
- evidence.py에서 코드 블록을 만들고 다시 읽을 때 코드 안의 Markdown을 해석하지 않는다. 단계 문서가 없는 예전 입력과 설명 입력의 호환성을 유지한다. 기존 IME 문서와 양쪽 렌더러로 대조한다.

### 독립 구간 들여쓰기 (FR-035)

단계 생성 때 저장한 구문별 줄과 부모 관계를 재사용한다. 생략 지점에서 다음 줄이 이미 표시된 구문이나 부모에 속하면 기존 구간을 유지한다. 독립 구간마다 공통 공백만 제거하고 구간 사이에는 들여쓰기 없는 생략 표시를 둔다. 줄 선택과 원문 파일은 그대로 둔다.

### 근거와 다이어그램 왕복 (FR-031, FR-034~039)

기존 설정 로더와 두 렌더러의 공통 미리보기를 사용한다. 각 분기의 발생 위치와 조건 경로를 한 번 계산해 표시명과 이동 대상을 공유한다. 단계 번호가 중복되어도 간선의 발생 ID로 연결한다. 섹션별 표시 설정을 먼저 적용하고 표시된 근거에서만 호버를 읽는다.

묶음별 details 안에 해당 행을 한 번씩 두어 문서 내 링크가 조상 묶음을 열도록 한다. 묶음이 비연속이거나 제어 블록과 경계가 다르므로 CSS Grid의 행 번호로 원래 순서를 유지하고 제어 블록 테두리는 해당 행 범위에 걸친다. 분기 경로와 직접 소속된 분기를 각 행에 기록한다. 제어 블록을 누르면 경로에 해당 분기가 있는 행 전체에 같은 흐림 상태를 지정한다. 복귀 링크는 목적지의 조상과 대상 분기에 직접 속한 행만 복원한다.

헌법 점검 — 기존 001 기능을 확장하며 새 의존성 없이 두 표시 옵션의 기본값은 설정 정의에만 둔다. 두 형식의 문서, 설정 조합, 실제 브라우저의 왕복·상태 동기화 및 스타일 제거를 검증한다.

### VS Code 내장 미리보기에서 펼침 유지 (FR-038)

브라우저의 기본 문서 이동은 접힌 조상 details를 연다. VS Code는 이 이동을 가로채 scrollIntoView만 호출하므로 링크에 포커스가 들어오는 순간 목적지의 조상을 표시한다. 표시 상태는 CSS 애니메이션의 마지막 값으로 보존한다. 이 상태에서 요약을 한 번 누르면 표시 상태만 해제해 같은 클릭이 기본 펼침까지 실행되지 않게 한다. 이 보정은 VS Code 미리보기에만 적용한다.
