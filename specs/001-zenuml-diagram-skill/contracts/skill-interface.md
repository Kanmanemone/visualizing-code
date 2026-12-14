# Contract: `generating-sequence-diagrams` Skill Interface

이 skill은 API나 CLI가 아니라 Claude Code Skill이므로, "계약"은 SKILL.md가 Claude에게 보장해야 하는 **입력→동작→출력 규약**으로 정의한다.

## Trigger

설명이나 코드에서 호출 순서·분기·반환을 시퀀스 다이어그램으로 보여 달라는 요청을 처리한다. 기존 시퀀스의 표현 변경도 포함한다.

## Input Contract

| 필드 | 필수 | 설명 |
|------|------|------|
| description | 필수 | 다이어그램으로 표현할 프로세스에 대한 자연어 설명 또는 분석할 코드 |
| target_participants_hint | 선택 | 사용자가 참가자 이름을 명시적으로 지정한 경우 |

**전제조건**: 입력이 비어있거나 프로세스를 특정할 수 없으면, skill은 다이어그램을 생성하지 않고 무엇을 그려야 하는지 되묻는다.

## Output Contract

- [코드 보기와 시퀀스의 입출력 계약](sequence-analysis.md)을 함께 적용한다. 코드 기반 시퀀스는 같은 분석으로 단계별 코드 문서도 제공한다. 설명만으로 요청하면 시퀀스만 생성한다. 응답에는 생성한 각 산출물의 링크를 둔다.
- 두 형식 모두 전체 흐름을 담은 단일 펜스를 유지한다. 합리성 평가와 호버, 접기·펼치기 요소는 FR-012의 허용 범위를 따른다.

- 공통 흐름을 정한 뒤 이번 요청의 선택을 `diagram.renderer`보다 먼저 적용한다.
- `mermaid`이면 `references/mermaid.md`에 따라 `sequenceDiagram`으로 시작하는 Mermaid 펜스 하나를 저장한다.
- `zenuml`이면 `references/syntax.md`에 따라 `zenuml` 펜스를 쓰고 스타일과 주석 검사를 적용한다.
- 새 파일은 `.visualizing-code/<slug>.sequence.md`이고 기존 시퀀스를 재생성하면 경로를 유지한다. 로그는 설정된 폴더 아래 같은 이름으로 쌓는다.
- 저장 성공 시 FR-025의 요청별 결과 링크만 반환한다. 저장할 수 없으면 펜스만 제공하고 로그는 생략한다. 발행을 막는 분석 오류는 대상과 사유를 보고한다.

### 명확화가 필요할 때 (Process Description에 ambiguity 있음)

- 시퀀스 다이어그램을 생성하지 않고, 다이어그램 정확성에 직접 영향을 주는 구체적 질문을 제시한다(spec.md FR-007, User Story 3).
- 질문은 "누가 누구를 호출하는가", "어떤 조건에서 분기하는가"처럼 다이어그램 구조에 영향을 주는 것에 한정하고, 사소한 표시 이름 같은 세부사항은 합리적으로 기본값을 사용한다(research.md, Phase 0). 확인된 호출의 실제 구현체나 메시지 유형만 미확정이면 질문 없이 진행한다.

### 범위 밖 요청일 때

- 시퀀스 이외의 다이어그램 유형(클래스/배포 등) 요청 시: 지원 범위(시퀀스 다이어그램 전용)를 안내한다(spec.md FR-008, Edge Cases).
- 관련 없는 형식의 변환 요청 시: 현재 범위 밖임을 안내한다(spec.md Edge Cases, Assumptions).
- 렌더링된 이미지 요청 시: 주 출력물은 텍스트 DSL이며, FR-011에 따라 저장되는 파일 안에 Mermaid 미리보기가 이미 포함되어 있으므로 그 파일을 열어 확인하면 된다는 점을 안내한다(spec.md FR-010, Edge Cases).
