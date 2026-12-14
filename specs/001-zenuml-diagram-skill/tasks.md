# Tasks · 코드 분석을 공유하는 단계별 시퀀스

2026-12-14 · `001-zenuml-diagram-skill` · [계획](plan.md) · [명세](spec.md) · [코드 보기](../010-stepwise-code-convergence/spec.md)

[설계 근거](research.md) · [데이터 모델](data-model.md) · [분석 인계](contracts/sequence-analysis.md) · [스킬 계약](contracts/skill-interface.md) · [검증 절차](quickstart.md)

이번 US1~US3은 [이번 개정의 세 가지 사용자 시나리오](spec.md#사용자-시나리오)를 순서대로 가리킨다. 모두 P1이다. 기존 설명 입력·자체 점검·명확화 동작은 회귀 기준으로 유지한다. [이전 37개 완료 작업](tasks-history.md)은 이번 집계에서 제외한다.

경로는 저장소 루트 기준이다. `[P]`는 아래 병렬 실행 표에서 같은 시작 조건을 공유하는 작업끼리만 병렬로 진행한다. 각 단계의 검증을 통과한 뒤 다음 단계로 넘어간다. 신규 파일은 해당 작업에서 만든다. 모델 필드 링크는 이번 개정의 개체 표를 가리킨다.

## Phase 1 · Setup

**목표** 기존 설치와 회귀 동작을 기록하고 동일 입력으로 두 표현을 비교할 수 있게 한다.

- [X] T001 [P] `specs/001-zenuml-diagram-skill/quickstart.md`의 준비 명령으로 기존 001·010 Python 검사와 Node 주석 검사를 실행하고 버전·결과를 `specs/001-zenuml-diagram-skill/validation.md`에 기록한다. 기존 구현의 네 그룹 제한과 새 인수 기준을 구별한다.
- [X] T002 [P] `specs/001-zenuml-diagram-skill/fixtures/sequence-cases.json`에 공개 가능한 설명 입력, IME 조기 종료, 중복 문구, 독립된 다섯 형제와 다섯 깊이, 비인접 G–H–G의 기대 발생 순서·참여자·표시 구간을 작성한다. 완성 화면 조합을 나열하지 않는다.

**통과 기준** 기존 실패가 있다면 원인과 새 변경의 영향을 구분할 수 있고 동일 사례를 양쪽 렌더러에 사용할 수 있다.

## Phase 2 · Foundational

**목표** 본 구현에 앞서 실제 미리보기의 조작 가능성을 검증하고 입력·출력 경계와 기존 스코프 분석의 회귀 기준을 마련한다.

- [X] T003 [P] `specs/001-zenuml-diagram-skill/fixtures/preview-mermaid.sequence.md`와 `specs/001-zenuml-diagram-skill/fixtures/preview-zenuml.sequence.md`에 한 펜스에서 두 비인접 구간을 함께 여는 최소 검증 예시를 만든다. 각 구간에 별도 클릭 지점을 두고 내부 전용 참여자, 공유 참여자, 선택 가능한 메시지를 포함한다.
- [X] T004 [P] `specs/010-stepwise-code-convergence/test_learning_stages.py`에 구조 뷰 준비·원본 대조의 기존 결과를 고정하고 직접 입력의 범위 이탈, 모호한 선언, 상황 유무, 기존 결과 충돌, 원본 변경에 대한 계약 사례를 추가한다. 새 동작이 없는 상태에서 실패 원인을 확인한다.
- [X] T005 T003의 두 문서를 실제 VS Code 내장 Markdown 미리보기에서 연다. 두 번째 구간을 클릭했을 때의 위치, 선택·복사, 내부 참여자 열과 화살표 정렬, 확대 및 글꼴 변경 결과와 렌더러별 DOM 차이를 `specs/001-zenuml-diagram-skill/validation.md`에 기록한다. 지원 환경에서 재현되는 실패는 T003 예시와 `specs/001-zenuml-diagram-skill/plan.md`의 설계를 보완해 재검증한다. 두 형식 각각에 대해 발생별 선택자와 구간 이동량 계산 방식, 클릭 전후 화면 좌표와 열·화살표 끝 좌표를 기록한다. 글꼴·배율 변경 후 재측정한다. 실패 또는 미실행이면 T006을 시작하지 않는다.
- [X] T006 `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에서 뷰 파싱과 공통 준비를 분리하고 입력 기준 경로를 작업 정보에 보존한다. 기존 prepare·build의 인자, 이전 manifest 해석, 출력과 코드 일치 검증은 유지한다. [`data-model.md` `입력.kind`](data-model.md) · [`data-model.md` `입력.slug`](data-model.md) · [`data-model.md` `입력.sourceBase`](data-model.md)
- [X] T007 `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에서 직접 입력의 경로 정규화·링크 해석·허용 범위 검사를 파일 읽기 앞에 두고, 원본과 상위 경로·타 요청 결과를 교체하지 않도록 작업 경로와 발행 경로를 분리한다. [`data-model.md` `입력.allowedRanges`](data-model.md)

**통과 기준** SC-025·032·034의 위험 사례를 실제 환경에서 확인하고 기존 뷰 입력의 동작을 유지한다. T004의 직접 입력 전용 사례는 T015까지 추적한다. 브라우저 단독 결과를 실제 IDE 인수로 대체하지 않는다.

## Phase 3 · User Story 1 — 원본 확인 (P1, MVP)

**목표** 원본 범위를 지킨 공통 분석으로 구조 뷰 없이도 단계별 코드 문서를 만들고 설명 입력과 구분한다.

**독립 검증** [직접 입력 예시](quickstart.md)와 기존 구조 뷰로 코드 보기만 요청한다. 외부 구현 파일을 열지 않고 마지막 장면이 원본과 일치해야 한다. 설명만 주면 코드 준비를 건너뛰며, 대상이 모호한 구현 요청에서는 위치를 묻는다. SC-017·028, 010 SC-001a·001b를 확인한다.

- [X] T008 [P] [US1] `specs/010-stepwise-code-convergence/test_learning_stages.py`의 MAX_SEP 기반 픽스처와 다섯 묶음 거부 기대를 교체한다. 비인접 형제의 공통 번호·원본 위치, 함께 열리는 자식의 선언 의존성, 누락·중복·순환 거부를 검증한다.
- [X] T009 [P] [US1] `.agents/skills/revealing-code-step-by-step/stages.md`와 `.agents/skills/revealing-code-step-by-step/stage1-prompt.md`에 구조 뷰의 격리된 상황 작성 규칙과 직접 입력의 요청 설명만 사용하는 경계를 구분한다. 직접 입력에 구조 뷰용 프롬프트를 실행하지 않도록 안내한다.
- [X] T010 [US1] `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에 계약의 prepare-source 진입점을 추가한다. 지정 파일·선언·행 범위를 선택하고 상황 설명이 없으면 첫 장면을 생략하며, 뷰 없이 책임 문장을 만들지 않는다. 잘못된 범위는 종료 2로 처리한다. 붙여넣은 본문의 입력 행 범위와 해시를 작업 사본에 연결한다. [`data-model.md` `입력.situation`](data-model.md)
- [X] T011 [US1] `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에서 기존 언어 프로필과 마스킹을 재사용한다. 단일 자식 압축 전에 행 범위·해시, 호출 위치, 분기·반복·조기 종료·지연 실행 경계를 수집하고 구조 트리와 연결한다. [`data-model.md` `원본 항목.id`](data-model.md) · [`data-model.md` `원본 항목.parent`](data-model.md) · [`data-model.md` `원본 항목.children`](data-model.md) · [`data-model.md` `원본 항목.sourceRef`](data-model.md) · [`data-model.md` `원본 항목.order`](data-model.md) · [`data-model.md` `원본 항목.controlPath`](data-model.md)
- [X] T012 [US1] `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에서 허용 범위의 선언과 호출 귀속·대상 근거를 발생별로 수집한다. FR-023a의 참조 관계 중 확인된 사실과 미확정 후보를 분리하고, 이미 확인한 사실을 재질의하지 않게 스코프 목록에 연결한다. [`data-model.md` `참조 사실.occurrenceId`](data-model.md) · [`data-model.md` `참조 사실.owner`](data-model.md) · [`data-model.md` `참조 사실.target`](data-model.md) · [`data-model.md` `참조 사실.kind`](data-model.md) · [`data-model.md` `참조 사실.evidenceRefs`](data-model.md) · [`data-model.md` `참조 사실.status`](data-model.md)
- [X] T013 [US1] `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에서 MAX_SEP과 개수 거부를 제거한다. check_outline과 plan_steps로 소속·선행 선언·후위 요약·전위 펼침을 검증하고 코드 문서와 후속 분석이 함께 읽을 확정 트리와 근거 조회를 제공한다. 설명 사건 ID·문장 위치도 같은 소속·참조·순서 검사를 거치게 하고 코드 전용 대조만 생략한다. [`data-model.md` `추상화 노드.id`](data-model.md) · [`data-model.md` `추상화 노드.parent`](data-model.md) · [`data-model.md` `추상화 노드.depth`](data-model.md) · [`data-model.md` `추상화 노드.purpose`](data-model.md) · [`data-model.md` `추상화 노드.with`](data-model.md) · [`data-model.md` `추상화 노드.sep`](data-model.md) · [`data-model.md` `추상화 노드.sourceRefs`](data-model.md) · [`data-model.md` `추상화 노드.revealOrder`](data-model.md)
- [X] T014 [US1] `.agents/skills/revealing-code-step-by-step/SKILL.md`와 `.agents/skills/revealing-code-step-by-step/settings.schema.json`의 입력·경로 설명을 갱신한다. 원본이나 구조 뷰를 한 번만 준비하고 단순 자식과 목적별 묶음을 정하는 공통 지침을 분리해 `.agents/skills/revealing-code-step-by-step/references/abstraction.md`에 둔다. 기본값과 기존 설정 호환성을 유지한다.
- [X] T015 [US1] `.agents/skills/revealing-code-step-by-step/scripts/stages.py`에 직접 입력의 코드 문서 조립과 안전한 발행을 연결한다. 마지막 원본 대조 실패 시 종료 3과 앞선 결과 보존을 확인하고 T004·T008의 전체 사례를 실행한다. 경로 없는 코드에는 원본 항목별 원문 앵커를 제공하고 전체 코드 복사 결과를 검증한다.
- [X] T016 [US1] `.agents/skills/generating-sequence-diagrams/SKILL.md`에 원본 확인 및 설명·구현 요청 분기를 연결한다. 완결된 설명에는 에이전트가 사건별 설명 위치가 있는 트리를 채우고 모호한 구현은 범위만 묻는다. 무관한 프로젝트 파일을 읽지 않는다. FR-007에 따라 필수 주체·선후가 빠지면 질문하고 실제 구현체만 미확정이면 진행한다. 설명 트리는 T013에서 확정한 뒤 전달한다.

**통과 기준** 코드 스킬 단독으로 직접 입력과 기존 구조 뷰가 모두 작동한다. 공통 트리와 설명 기반 사건 입력을 US2에서 재사용할 수 있다. 두 문서 동시 발행은 US2에서 확인한다.

## Phase 4 · User Story 2 — 호출과 실행 조건 파악 (P1)

**목표** 고정된 추상화 계층을 보존하면서 호출·응답·조건을 구분하고 선택한 형식으로 완전한 시퀀스를 발행한다.

**독립 검증** 확정 트리 픽스처를 입력해 UI 없이 발생 위치, 조건, 미확정 대상과 두 펜스를 대조한다. 코드 요청은 두 문서, 설명 요청은 시퀀스만 생성해야 한다. SC-018·018a·023·026·027을 검증한다. SC-020·031은 두 펜스의 순서·분기, 발생별 근거 ID, 동기 호출과 구현 미확정 상태까지만 확인한다. 링크와 호버는 T036에서 인수한다.

- [X] T017 [P] [US2] `specs/001-zenuml-diagram-skill/test_interactions.py`에 동일 이름의 다른 발생, 인터페이스 호출, 재정의 후보, 반대 분기, 재귀, 비동기와 병렬, 미확정과 모순의 구별을 검증하는 계약 사례를 작성한다. 3단계 전후 트리 동일성과 허용된 근거 조회도 검사한다. 설명 사건이 누락·중복되면 확정 전에 차단하고 정상 사례는 노드 ID를 보존하는지 검사한다.
- [X] T018 [P] [US2] `specs/001-zenuml-diagram-skill/test_sequence_output.py`에 두 표현의 사건·참여자·조건 일치, 설명과 코드 요청의 출력 조합, 재생성 경로·로그·설정 우선순위, 오류 시 기존 결과 보존 사례를 작성한다.
- [X] T019 [US2] `.agents/skills/generating-sequence-diagrams/scripts/interactions.py`에서 확정 트리의 노드별 근거만 조회해 참여자를 식별한다. 같은 이름을 가진 다른 대상과 선언만 확인된 호출을 구별한다. [`data-model.md` `참여자.id`](data-model.md) · [`data-model.md` `참여자.displayName`](data-model.md) · [`data-model.md` `참여자.evidenceRefs`](data-model.md)
- [X] T020 [US2] `.agents/skills/generating-sequence-diagrams/scripts/interactions.py`에 발생별 송수신, 메시지 종류와 응답 연결, 조건 경로·부분 순서 검증을 구현한다. 선언·상태·그룹·재귀를 추가 호출로 만들지 않는다. [`data-model.md` `상호작용.occurrenceId`](data-model.md) · [`data-model.md` `상호작용.nodeId`](data-model.md) · [`data-model.md` `상호작용.sender`](data-model.md) · [`data-model.md` `상호작용.receiver`](data-model.md) · [`data-model.md` `상호작용.sort`](data-model.md) · [`data-model.md` `상호작용.controlPath`](data-model.md) · [`data-model.md` `상호작용.predecessors`](data-model.md) · [`data-model.md` `상호작용.replyTo`](data-model.md) · [`data-model.md` `상호작용.statusByField`](data-model.md)
- [X] T021 [US2] `.agents/skills/generating-sequence-diagrams/references/interactions.md`와 `.agents/skills/generating-sequence-diagrams/scripts/interactions.py`에 에이전트가 보충할 항목과 재검토 절차를 정의한다. 모순된 노드와 근거만 2단계에 돌려보내고 영향을 받은 결과만 갱신한다. 미해결 모순은 발행을 중지하고 단순 미확정은 유지한다.
- [X] T022 [US2] `.agents/skills/generating-sequence-diagrams/scripts/segments.py`에서 원래 사건 순서를 따라 구간을 나눈다. G–H–G의 두 자리에 같은 그룹을 연결하고 호출에 대응하지 않는 요약은 그룹으로 남긴다. [`data-model.md` `표시 구간.groupId`](data-model.md) · [`data-model.md` `표시 구간.segmentId`](data-model.md) · [`data-model.md` `표시 구간.occurrenceRefs`](data-model.md) · [`data-model.md` `표시 구간.controlPath`](data-model.md) · [`data-model.md` `표시 구간.representative`](data-model.md)
- [X] T023 [P] [US2] `.agents/skills/generating-sequence-diagrams/references/mermaid.md`와 `.agents/skills/generating-sequence-diagrams/scripts/render_mermaid.py`에 같은 분석 결과를 sequenceDiagram 한 펜스로 표현하는 경로를 구현한다. 조건·루프·병렬·상태를 보존하고 ZenUML 전용 후처리를 호출하지 않는다.
- [X] T024 [P] [US2] `.agents/skills/generating-sequence-diagrams/references/syntax.md`와 `.agents/skills/generating-sequence-diagrams/scripts/render_zenuml.py`에서 같은 분석 결과를 zenuml 한 펜스로 표현한다. 실제 자기 호출과 상태 주석을 구분하고 `.agents/skills/generating-sequence-diagrams/scripts/apply_style.py`와 `.agents/skills/generating-sequence-diagrams/scripts/check_comments.mjs`의 기존 검사를 유지한다.
- [X] T025 [US2] `.agents/skills/generating-sequence-diagrams/scripts/generate.py`와 `.agents/skills/generating-sequence-diagrams/SKILL.md`에서 형식 선택, 공통 분석 한 번, 요청별 산출물 조합과 충돌 없는 재생성을 연결한다. 요청별 결과를 모두 검증한 후 함께 교체하고 성공 시에만 `.agents/skills/generating-sequence-diagrams/scripts/append_feedback.py`로 최종 시퀀스 로그를 한 번만 남긴다. FR-025의 결과 링크만 반환하고 실패 시 부분 교체와 로그를 금지한다. 저장 불가 시 기존 펜스 응답을 유지한다.

**통과 기준** T017·T018과 기존 스타일·주석 검사가 통과하고, 상호작용을 추가해도 추상화 트리의 소속·문장·깊이가 바뀌지 않는다.

## Phase 5 · User Story 3 — 사건과 근거 대조 (P1)

**목표** 각 요약의 원본과 타당성을 확인하고, 기본 렌더링을 유지하면서 필요한 사건만 펼쳐 읽는다.

**독립 검증** 동일한 사건 이름의 서로 다른 위치와 G–H–G 픽스처로 평가 한 건만 수정한다. 그 자리의 호버만 변경되고 양쪽 G는 함께 열리며 H와 클릭 위치가 유지돼야 한다. 조작 없이도 전체 흐름과 평가를 읽을 수 있다. SC-019~022·024·025·029·030·031·032·034를 확인한다.

- [X] T026 [P] [US3] `specs/001-zenuml-diagram-skill/test_evidence.py`에 같은 문구의 서로 다른 위치·링크, 코드 없는 평가, 호버 단독 재생성, 특수문자 및 링크 이스케이프 회귀 사례를 추가한다. 붙여넣은 본문의 원문 앵커, 깨진 링크 및 임시 경로 유출을 검사한다.
- [X] T027 [P] [US3] `specs/001-zenuml-diagram-skill/test_preview.mjs`에 두 렌더러의 실제 확장 마크업과 스타일 미지원 사례를 추가한다. 다섯 형제·다섯 깊이, 반복 문구, 비인접 전환, 참여자 변화, 드래그·키보드와 스크롤 위치를 검사한다.
- [X] T028 [P] [US3] `.agents/skills/generating-sequence-diagrams/scripts/evidence.py`에 발생 위치별 합리성 평가 섹션 작성·검증을 구현한다. 원문 링크는 실제 경로·URL에 연결하고 설명 입력에서는 명시 내용과 해석을 구분한다. 경로 없는 코드는 T015의 앵커와 입력 범위를 대조한다. [`data-model.md` `평가.nodeId`](data-model.md) · [`data-model.md` `평가.occurrenceRefs`](data-model.md) · [`data-model.md` `평가.summary`](data-model.md) · [`data-model.md` `평가.rationale`](data-model.md) · [`data-model.md` `평가.limitations`](data-model.md) · [`data-model.md` `평가.links`](data-model.md)
- [X] T029 [P] [US3] `.agents/skills/generating-sequence-diagrams/scripts/folding.py`에서 조상 가시성, 그룹별 최초 상태와 자손 상태 보존, 비인접 구간 동시 전환, 보이는 주체·송수신자 집합을 계산한다. [`data-model.md` `펼침 상태.openByGroupId`](data-model.md)
- [X] T030 [US3] `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 T005의 검증 결과를 사용해 두 렌더러의 메시지·참여자·제어 프레임을 발생 위치와 구간에 연결한다. 자기 호출과 중복 라벨을 처리하고 안전하게 연결할 수 없으면 전체 원본을 보존한다. 지원 환경에서 매핑 실패는 검증 오류로 처리한다.
- [X] T031 [US3] `.agents/skills/generating-sequence-diagrams/scripts/evidence.py`에서 같은 문서의 평가·링크를 읽어 호버를 생성한다. 태그와 필드별 미확정 표시는 호버에서만 보이고, 한 항목 수정 후 모델 재호출 없이 해당 호버만 바뀌게 한다.
- [X] T032 [US3] `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 구간별 조작 지점과 공통 상태를 연결한다. 표시 구간의 높이 변화와 보이는 참여자 열에 맞춰 프레임·메시지·화살표를 배치하고, 실제 호출 또는 의미적 요약에만 펼침 표시를 붙인다. 상태 조합별 화면은 만들지 않는다.
- [X] T033 [US3] `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 클릭과 드래그를 구분하고 키보드 전환 및 클릭한 구간의 세로 위치를 유지한다. 비인접 두 번째 위치에서 앞쪽 높이가 바뀌는 경우와 문서 끝의 이동 한계를 포함한다.
- [X] T034 [US3] `.agents/skills/generating-sequence-diagrams/scripts/generate.py`에 평가 → 호버·접기 → 최종 검증 → 발행 순서를 연결한다. 조작 스타일은 별도 접은글로 분리하고 실제 미리보기에서만 활성화한다. `.agents/skills/generating-sequence-diagrams/scripts/apply_style.py`의 재적용이 공통 요소를 지우지 않는지 확인한다. T025의 교체·로그 처리를 최종 검증 뒤에 한 번만 실행한다.
- [X] T035 [US3] `.agents/skills/exporting-markdown-diagrams/scripts/lib/document-pdf.js`의 접은글 자동 열기와 `.agents/skills/exporting-markdown-diagrams/scripts/export-diagrams.js`의 펜스 추출을 확인한다. 필요한 경우에만 조작 전용 요소를 출력 대상에서 제외한다. `.agents/skills/exporting-markdown-diagrams/scripts/export-document-png.js`를 포함한 세 형식에서 원본·평가·사건 누락과 CSS 노출이 없는지 출력 종류에 맞게 대조한다.
- [X] T036 [US3] `specs/001-zenuml-diagram-skill/quickstart.md`의 실제 VS Code·GitHub·정적 출력 인수 절차를 양쪽 형식으로 수행해 `specs/001-zenuml-diagram-skill/validation.md`에 환경, 실행 결과, 미검증 항목을 남긴다. 브라우저 모의 검증과 실제 IDE 결과를 구분한다. SC-020의 반복 요약 링크와 SC-031의 동기 호출·구현 미확정 호버를 두 형식에서 확인한다.

**통과 기준** T026·T027과 실제 미리보기 인수를 통과한다. 접근할 수 없는 환경의 결과는 미검증으로 남기고 성공으로 처리하지 않는다.

## Phase 6 · Polish & Cross-Cutting Concerns

- [X] T037 [P] `README.ko.md`의 수동 복사 및 POSIX·PowerShell 설치·업데이트 명령에 두 스킬의 단방향 의존, 설정과 링크 보존, 코드 보기 단독 설치를 반영한다.
- [X] T038 [P] `README.md`의 설치 명령·예제·문제 해결에 같은 설치 조합과 경로, 공통 설정 소유권, 코드 입력과 설명 입력의 결과 차이를 반영한다.
- [X] T039 `specs/001-zenuml-diagram-skill/quickstart.md`의 격리 프로젝트에서 양 언어 설치 명령을 비교한다. 두 스킬 동반 설치·개별 설치·재설치·누락 시 안내를 검증하고 기존 사용자 설정, Claude 링크와 백업 보존 결과를 `specs/001-zenuml-diagram-skill/validation.md`에 기록한다 (SC-033).
- [X] T040 `specs/001-zenuml-diagram-skill/validation.md`에 001·010 회귀, 기존 로그·기본 표현 호환성, 설정값 출처, 산출물별 원본 보존과 SC-017~034의 실제 검증 결과를 정리한다. 실패한 인수 조건은 원인 작업에서 재검증하고 `specs/001-zenuml-diagram-skill/quickstart.md`의 실행 명령을 최종 경로에 맞춘다. FR-005·006의 안티패턴 탐지·자동 교정, FR-008의 미지원 유형 안내, FR-009의 MIT 출처, FR-013·014의 설명 범위와 중복을 검사한다. SC-013은 `928d590`과 현재 `.agents/skills/generating-sequence-diagrams/SKILL.md`에서 앞머리 YAML을 제외하고 LF로 통일한 본문 글자 수를 비교한다.

## Dependencies & Execution Order

`Phase 1 → Phase 2 → US1 → US2 → US3 → Phase 6`

- T001·T002 완료 후 T003·T004를 진행한다. T005는 T003을 사용하며 T006·T007은 T004와 T005 이후 순서대로 진행한다.
- US1은 T008·T009 이후 T010~T016 순서다. US2는 US1의 확정 트리를 소비하고 T017·T018 → T019~T022 → T023·T024 → T025로 진행한다.
- US3는 US2의 발생·구간·완전한 펜스를 사용한다. T026·T027 → T028·T029 → T030~T036 순서다. T035는 T034에서 완성된 문서를 사용한다.
- T037·T038 이후 T039와 T040을 순서대로 진행한다. 한 작업에서 수정한 파일을 동시에 편집하지 않는다.

## Parallel Examples

| 구간 | 같이 시작할 작업 | 독립적으로 진행할 내용 |
|---|---|---|
| 준비 | T001 + T002 | 기존 동작 기록과 새 입력 작성 |
| 기반 | T003 + T004 | 미리보기 예시와 코드 보기 계약 검사 |
| US1 | T008 + T009 | 그룹 검사와 상황 작성 규칙 |
| US2 | T017 + T018, 이후 T022 완료 시 T023 + T024 | 관계·출력 검증, 형식별 렌더러 |
| US3 | T026 + T027, 두 작업 완료 시 T028 + T029 | 평가·조작 검증, 평가 문서와 그룹 상태 계산 |
| 마무리 | T037 + T038 | 한국어와 영어 설치 안내 |

## Implementation Strategy

1. **MVP** T001~T016에서 범위 제한, 직접 입력 및 코드 보기 단독 회귀를 먼저 검증한다. 시퀀스를 포함한 첫 통합 결과는 T025에서 확인한다.
2. **단계별 인수** 스토리별 독립 입력을 고정하고 하위 스토리의 UI가 없어도 앞 단계 결과를 확인한다. 원본과 트리의 오류는 이를 소유한 단계에서 바로잡는다.
3. **최종 인수** T036의 실제 미리보기 결과와 T039의 설치 결과가 있어야 두 스킬을 함께 배포할 준비가 됐다고 판단한다. 작업 완료 표시와 리뷰어 체크리스트는 별개다.

## Phase 7: Convergence

- [X] T041 Cascade ancestor-collapse CSS rules in `.agents/skills/generating-sequence-diagrams/scripts/preview.py` so collapsing a parent group hides all descendant groups' occurrences and nested toggle labels while preserving descendant checkbox state and computing nested vertical shifts per FR-030, FR-030a, SC-025, SC-029 (partial)
- [X] T042 Add 5-siblings (`siblings`) and 5-depth nested (`depth`) preview cases to `specs/001-zenuml-diagram-skill/test_preview.mjs` covering initial top-level-open / nested-closed states, ancestor collapse cascading to descendants, and child checkbox state preservation per SC-025, SC-029, T027 (partial)
- [X] T043 Anchor a toggle `<label>` for pure semantic parent groups with empty `occurrenceRefs` (whose occurrences live in descendant groups) at their first descendant occurrence in `.agents/skills/generating-sequence-diagrams/scripts/preview.py` without inventing calls or banners per FR-030b, SC-029 (partial)
- [X] T044 Extend `collect_reference_facts` in `.agents/skills/revealing-code-step-by-step/scripts/stages.py` to distinguish statically identifiable `childof`, `ref/call`, `defines/binding`, and `overrides` relations and reject `with` children referencing identifiers declared inside a folded `sep` group in `check_outline`, with regression tests in `specs/010-stepwise-code-convergence/test_learning_stages.py` per FR-023a, FR-025b (partial)

## Phase 8 · Stage Naming, Step Cross-References & Inline Toggle Placement (FR-031~033)

- [X] T045 `.agents/skills/revealing-code-step-by-step/scripts/stages.py`의 `assign_documents`와 `cmd_prepare_source` 출력 파일명을 `<이름>.stage.md`로 통일하고 `specs/010-stepwise-code-convergence/fixtures/expected/` 및 `test_learning_stages.py`를 갱신한다 (FR-033).
- [X] T046 `.agents/skills/generating-sequence-diagrams/scripts/interactions.py`에 `format_step_prefix`를 추가하고, 코드 기반 시퀀스(`kind`가 `code`/`source`/`pasted`)에서 `stageSteps`(또는 `confirmedTree[nodeId].revealOrder`)를 `1. …`, `13~18. …`, `17, 21, 88. …` 형식으로 `render_mermaid.py`와 `render_zenuml.py` 라벨에 표기하며 `references/interactions.md`에 안내한다 (FR-032).
- [X] T047 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 토글 화살표의 가로 위치를 고정 왼쪽 여백(`8px`) 대신 대표 발생의 송수신자 참여자 열 인덱스 기반 `%` 위치로 계산해 메시지 바로 옆에 배치한다 (FR-031).
- [X] T048 `specs/001-zenuml-diagram-skill/test_interactions.py`, `test_sequence_output.py`, `test_preview.mjs`에 `format_step_prefix`(단일·연속·비연속·설명 입력 생략)와 메시지 열 기준 토글 배치 회귀 테스트를 추가한다 (SC-035).
- [X] T049 실제 VS Code 1.149.0에서 복합 시퀀스 문서의 토글 가로 좌표(송수신자 열 구간 내부 배치)와 단계 번호 라벨을 확인하고 전체 테스트와 `$speckit-converge`를 통과한다 (SC-035).

## Phase 9 · Subgraph Tree Control & `rect` Bands (FR-031 UX Redesign)

- [X] T050 `.agents/skills/generating-sequence-diagrams/scripts/render_mermaid.py`에서 제어 경계(`else`/`and`)와 겹치지 않는 최상위 그룹 구간을 `rect rgba(128, 128, 128, 0.05)` 서브그래프 영역으로 감싸고 `generate.py`에서 그룹 정보를 전달한다 (FR-031).
- [X] T051 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 SVG 위 `position: absolute` 오버레이 화살표를 제거하고, 다이어그램 상단에 붙은 계층형 서브그래프 트리 컨트롤(`.seq-tree`, 깊이별 들여쓰기·단계 번호·그룹 요약·VS Code 테마 변수)과 `svg rect.rect` 스타일로 교체한다 (FR-031).
- [X] T052 `specs/001-zenuml-diagram-skill/test_preview.mjs`를 `.seq-tree` 계층 트리 컨트롤, `position: absolute` 토글 미사용, Mermaid `rect` 서브그래프 영역 검증으로 갱신한다 (SC-035).
- [X] T053 실제 VS Code 1.149.0에서 `.seq-tree` 클릭으로 중첩 그룹·제어 블록·노트·내부 참여자가 접히고 펼쳐지는지 확인하고 전체 테스트와 `$speckit-converge`를 통과한다 (SC-035).

## Phase 10 · Shared Readable Halo, Okabe-Ito Pastel Subgraphs & In-Diagram Subgraph Tabs (FR-016·018·031)

- [X] T054 `.agents/skills/generating-sequence-diagrams/settings.schema.json`, `settings.jsonc`, `SKILL.md`에서 `diagram.style`을 Mermaid·ZenUML 공통(`readable`/`default`)으로 확장하고, `scripts/apply_style.py`와 `scripts/generate.py`가 `readable`일 때 Mermaid `sequenceDiagram`에도 라이트/다크 글자 테두리(`light-dark(#fff, #1e1e1e)`, `paint-order: stroke`)를 적용하게 한다 (FR-016, FR-018).
- [X] T055 `.agents/skills/generating-sequence-diagrams/scripts/render_mermaid.py`에 `003`의 Okabe-Ito 6색 팔레트(`#E69F00`, `#56B4E9`, `#009E73`, `#0072B2`, `#D55E00`, `#CC79A7`) 파스텔 배경(`rgba(..., 0.08~0.09)`)을 서브그래프 `rect`마다 순서대로 다르게 배정한다 (FR-031).
- [X] T056 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 상단 `.seq-tree` 컨트롤러를 제거하고, 다이어그램 내부 각 서브그래프 상단에 같은 Okabe-Ito 강조색과 채워진 큰 삼각형(`▶`/`▼`)을 띤 클릭 가능한 서브그래프 헤더 탭(`.seq-sub-tab`, 가중치 기반 세로 위치 계산)을 배치한다 (FR-031).
- [X] T057 `specs/001-zenuml-diagram-skill/test_apply_style.py`, `test_sequence_output.py`, `test_preview.mjs`를 공통 `diagram.style` 글자 테두리, Okabe-Ito 6색 파스텔 `rect`, 다이어그램 내부 `.seq-sub-tab` 클릭 구조로 갱신한다 (SC-035).
- [X] T058 실제 VS Code 1.149.0에서 Mermaid 글자 테두리·Okabe-Ito 파스텔 서브그래프·내부 `.seq-sub-tab` 클릭 접기/펼치기를 검증하고 전체 테스트와 `$speckit-converge`를 통과한다 (SC-035).

## Phase 11 · Vanilla Minimal In-Rect Triangle Controls & Borderless Pastel Rects (FR-031)

- [X] T059 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 `.seq-sub-tab`의 긴 문장·단계 배지·박스 배경·테두리·그림자를 제거해 각 파스텔 `rect` 좌상단 안쪽에 깔끔한 `▶`/`▼` 삼각형만 작게 두고(그룹 요약은 `title` 속성으로 제공), `rect.rect`의 임의 `stroke` 규칙을 제거해 바닐라 파스텔 면만 남긴다 (FR-031).
- [X] T060 `specs/001-zenuml-diagram-skill/test_preview.mjs`와 실제 VS Code 1.149.0 검증을 바닐라 최소 삼각형 컨트롤과 무테두리 파스텔 `rect` 기준으로 갱신·통과하고 `$speckit-converge`로 수렴을 확인한다 (SC-035).

## Phase 12 · Clickable Shadowed Edge Card Wrappers (FR-031)

- [X] T061 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 각 접기 가능 그룹의 대표 간선(sender→receiver 중앙) 위에 은은한 그림자가 있는 클릭 가능한 카드 래퍼(`.seq-edge-card`, `▶`/`▼` + 간선 라벨)를 배치하고, `@scope` 안에서 해당 대표 간선의 중복 SVG 텍스트만 투명 처리하며 `top: calc(var(--y-pct) - ...)` 비율 이동으로 SVG 축척과 동기화한다 (FR-031).
- [X] T062 `specs/001-zenuml-diagram-skill/test_preview.mjs`와 실제 VS Code 1.149.0 검증을 `.seq-edge-card` 클릭·그림자·비율 배치 기준으로 갱신·통과하고 `$speckit-converge`로 수렴을 확인한다 (SC-035).

## Phase 13 · Structurally Non-Overlapping In-Flow Shadowed Cards (FR-031)

- [X] T063 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 SVG 위 `position: absolute` 오버레이와 SVG 텍스트 숨김을 제거하고, 일반 문서 흐름(`.seq-card-bar` flex-wrap)에 Okabe-Ito 강조색과 은은한 그림자가 있는 클릭 가능한 카드(`.seq-card`, `▶`/`▼`)를 배치해 어떤 창 크기·축척에서도 SVG 요소나 카드 간 겹침이 구조적으로 불가능하게 한다 (FR-031).
- [X] T064 `specs/001-zenuml-diagram-skill/test_preview.mjs`와 실제 VS Code 1.149.0 검증에서 `position: absolute` 미사용·카드 간 겹침 0건·카드와 SVG 간 겹침 0건(`card.bottom <= svg.top`)·클릭 접기/복원·호버를 확인하고 `$speckit-converge`로 수렴을 확인한다 (SC-035).

## Phase 14 · Actor-Based Okabe-Ito Coloring & Control-Frame Overlap Fix (FR-031)

- [X] T065 `.agents/skills/generating-sequence-diagrams/scripts/render_mermaid.py`와 `generate.py`에서 서브그래프 `rect` 배경 블록을 제거하고, `preview.py`에서 `generating-architecture-views`와 동일한 Okabe-Ito 6색 팔레트(`#E69F00`, `#56B4E9`, `#009E73`, `#0072B2`, `#D55E00`, `#CC79A7`)를 참여자 선언 순서대로 각 참여자 상자·수직 생명선·해당 수직선에서 시작하는 화살표에 동일하게 적용한다 (FR-031).
- [X] T066 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 아직 보이는 제어 블록(`alt`/`else`/`loop`/`par`/`opt`) 내부의 부분 접힘이 하위 블록을 `else` 경계 위로 밀어 올려 겹치지 않도록 세로 이동(`translate`) 조건을 보완하고, `test_preview.mjs`와 실제 VS Code 1.149.0 검증 및 `$speckit-converge`를 통과한다 (FR-031, SC-035).

## Phase 15 · Participants Intro Section Before Diagram (FR-034)

- [X] T067 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`, `generate.py`, `references/interactions.md`에서 선택적 `participantRoles`를 받아 다이어그램 바로 앞에 `## 참여자` 섹션(Okabe-Ito 색상 점 `●` + 이름 + 한 줄 역할, 역할 미제공 시 이름만 표시)을 렌더링한다 (FR-034).
- [X] T068 `specs/001-zenuml-diagram-skill/test_sequence_output.py`와 `test_preview.mjs`에 `## 참여자` 섹션 렌더링과 색상 일치 검증을 추가하고 전체 테스트와 `$speckit-converge`를 통과한다 (FR-034).

## Phase 16 · Nested Outline Console Matching Stage 1 (FR-031)

- [X] T069 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 평면 `.seq-card-bar`를 `revealing-code-step-by-step` 1단계 윤곽(`⟨번호. 요약⟩`) 형식의 중첩 들여쓰기 윤곽 콘솔(`.seq-outline` / `.seq-node`, `▶`/`▼`, 깊이별 세로 가이드선)로 교체한다 (FR-031).
- [X] T070 `specs/001-zenuml-diagram-skill/test_preview.mjs`를 중첩 윤곽 콘솔(`.seq-outline`, `⟨…⟩`, `depth-1..4` 세로 가이드선) 기준으로 갱신하고 전체 테스트와 `$speckit-converge`를 통과한다 (SC-035).

## Phase 17 · Font-Independent CSS Triangle & Full-Tree Outline Lines (FR-031)

- [X] T071 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 유니코드 `▶`/`▼` 대신 글꼴에 무관하게 크기가 일정한 순수 CSS 채워진 삼각형(`clip-path` + `rotate(90deg)`)을 적용하고, `confirmedTree`의 모든 노드를 각 한 줄씩 윤곽 콘솔에 표시하되 클릭 가능한 노드에만 삼각형을 두고 리프 노드는 기호 없이 정렬한다 (FR-031).
- [X] T072 `specs/001-zenuml-diagram-skill/test_preview.mjs`를 CSS 삼각형(`clip-path`, `rotate(90deg)`)과 토글/리프 윤곽 줄 검증으로 갱신하고 전체 테스트와 `$speckit-converge`를 통과한다 (SC-035).

## Phase 18 · Single `n. xxx` Labels, Fixed Expanded Height & Clickable Edge-Text Overlay (FR-031·032)

- [X] T073 `.agents/skills/generating-sequence-diagrams/scripts/interactions.py`의 `format_step_prefix`를 반드시 단일 대표 번호(`n. xxx`)만 반환하도록 단순화한다 (FR-032).
- [X] T074 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 상단 `.seq-outline` 콘솔과 세로 `translate` 이동을 제거해 다이어그램 높이를 전체 펼침 상태로 고정하고, 각 접기 가능 그룹의 대표 간선 글자 위에 박스·그림자 없는 클릭 가능한 간선 텍스트 오버레이(`.seq-edge-link`, CSS 채워진 삼각형 `clip-path` + `rotate(90deg)` + 호버 밑줄/평가 연동)를 배치한다 (FR-031).
- [X] T075 `test_interactions.py`, `test_sequence_output.py`, `test_preview.mjs`를 단일 `n. xxx` 라벨·높이 고정·`.seq-edge-link` 기준으로 갱신하고 전체 테스트와 `$speckit-converge`를 통과한다 (FR-031, FR-032, SC-035).

## Phase 19 · Top Stage Document Hyperlink Line (FR-034)

- [X] T076 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`와 `generate.py`에서 `codeDocPath`가 있는 코드 기반 시퀀스 문서 맨 위에 상대 경로 하이퍼링크 한 줄(`기반 단계별 코드 문서: [<name>.stage.md](<relpath>)`)을 출력하고 `test_sequence_output.py`로 검증한다 (FR-034).

## Phase 20 · Mermaid Self-Arrows for Internal State Events (FR-031)

- [X] T077 `.agents/skills/generating-sequence-diagrams/scripts/render_mermaid.py`, `evidence.py`, `preview.py`에서 Mermaid 내부 상태 이벤트를 `Note over` 회색 상자 대신 자기 화살표(`A->>A`)로 렌더링·색칠·호버·접기 연결한다 (FR-031).
- [X] T078 `specs/001-zenuml-diagram-skill/test_preview.mjs`를 Mermaid 자기 화살표 기준으로 갱신하고 전체 테스트와 `$speckit-converge`를 통과한다 (FR-031, SC-035).

## Phase 21 · Unified Mermaid-Parity HTML+CSS Interactive Stage (FR-031)

- [X] T079 `.agents/skills/generating-sequence-diagrams/scripts/evidence.py`에서 `.seq-stage`의 `[data-occ="<id>"]` 선택자 호버도 함께 지원하도록 보강한다 (FR-027, FR-031).
- [X] T080 `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 오버레이와 좌표 추정을 전면 제거하고, Mermaid `sequenceDiagram`과 시각적으로 동일한 단일 HTML+CSS 스테이지(`.seq-stage`: `trebuchet ms`, 참여자별 Okabe-Ito 상자·생명선·화살표·화살촉, 자기 화살표, 중첩 점선 제어 블록, 모든 간선 동일 간격, 인라인 `<label>` `▶\fe0e`/`▼\fe0e` 클릭, 전체 펼침 `min-height` 고정)와 미지원 환경용 `.seq-fallback` Mermaid 코드펜스를 렌더링한다 (FR-030c, FR-031).
- [X] T081 `specs/001-zenuml-diagram-skill/test_preview.mjs`와 실제 VS Code 1.149.0 검증에서 클릭 가능/불가 간선의 글자-화살표 거리 0px 일치, 중첩 접기/복원, 내부 참여자 숨김, 호버, 전체 테스트 및 `$speckit-converge` 통과를 확인한다 (SC-035).

## Phase 22 · 사건과 근거 대조 (FR-035, SC-036)

- [X] T082 [US3] `.agents/skills/generating-sequence-diagrams/scripts/excerpts.py`에서 단계 원문과 소속 줄을 확인하고 링크·단계별 코드와 생략 표시를 추출한다.
- [X] T083 [US3] `.agents/skills/generating-sequence-diagrams/scripts/generate.py`와 `scripts/evidence.py`에 분기·간선 발췌와 호버 재해석을 연결하고 `references/interactions.md`에서 코드 전사 지시를 제거한다.
- [X] T084 [US3] `specs/001-zenuml-diagram-skill/test_evidence.py`와 `specs/001-zenuml-diagram-skill/test_sequence_output.py`에서 두 렌더러, 중첩 단계, 비연속 구간, 붙여넣기, 원문 불일치와 설명 입력을 검증하고 IME 예시를 대조한다.

## Phase 23 · 독립 구간 들여쓰기 (FR-035, SC-036)

- [X] T085 [US3] `specs/001-zenuml-diagram-skill/test_evidence.py`에서 부모가 생략된 구간과 부모가 남은 구간의 정렬 차이를 검증한다.
- [X] T086 [US3] `.agents/skills/generating-sequence-diagrams/scripts/excerpts.py`에서 독립 구간별 공통 들여쓰기를 제거하고 IME 문서 본문과 호버를 대조한다.

## Phase 24 · 근거 탐색과 분기 선택 (FR-031, FR-034~039)

- [X] T087 [US3] `.agents/skills/generating-sequence-diagrams/settings.schema.json`, `settings.jsonc`, `scripts/generate.py`, `scripts/evidence.py`에 독립 표시, 근거 목록과 호버 형식을 반영한다.
- [X] T088 [US3] `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 분기 경로를 공유하고 이동·자동 펼침·상태 동기화과 스타일 미지원 보기를 연결한다.
- [X] T089 [US3] `specs/001-zenuml-diagram-skill/test_evidence.py`, `test_sequence_output.py`, `test_preview.mjs`로 두 형식의 표시 조합과 발생별 이동, 분기 동기화, 접기 및 기존 동작을 확인하고 스킬 지침을 맞춘다.

## Phase 25: Convergence

- [X] T090 [US3] FR-038 — VS Code에서 스크롤 후 포커스가 바뀌면 자동으로 열린 경로가 닫힌다. `.agents/skills/generating-sequence-diagrams/scripts/preview.py`에서 펼침 상태를 유지하고 `specs/001-zenuml-diagram-skill/test_preview.mjs`와 두 형식의 내장 미리보기에서 확인한다.
