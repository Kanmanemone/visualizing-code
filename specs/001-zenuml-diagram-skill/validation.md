# Spec 001 검증 기록

## 2026-12-14 · T001 변경 전 기준

Windows x64, Python 3.14.6, Node.js 24.19.0, npm 11.17.0, VS Code 1.149.0 (fd90a6deb0). [준비 명령](quickstart.md)으로 실행했다.

| 검사 | 통과 | 실패 |
|---|---:|---:|
| 001 Python | 8 | 0 |
| 010 Python | 44 | 0 |
| ZenUML 주석 Node | 1 | 0 |

010의 기존 통과에는 다섯 그룹 거부가 포함된다. 새 기준은 독립된 다섯 그룹 허용이며 T008과 T013에서 검사와 구현을 바꾼다.

## 2026-12-14 · T005 실제 VS Code 내장 미리보기 검증

VS Code 1.149.0 (격리 프로필, `markdown.showPreview`, Puppeteer DevTools 측정). `preview-mermaid.sequence.md`와 `preview-zenuml.sequence.md`에서 두 번째 구간(`label.g-s2`) 클릭 전·접힘·재펼침, 텍스트 선택(`Audit`), 글꼴/배율 변경(`fontSize=14, zoom=0` → `fontSize=20, zoom=1`)을 측정했다.

### 렌더러별 DOM 및 선택자·이동량 방식

| 항목 | Mermaid (`sequenceDiagram`) | ZenUML (`zenuml`) |
|---|---|---|
| 스코프 조건 | `.mermaid>svg[aria-roledescription="sequence"]` | `.mermaid>svg[aria-roledescription="zenuml"]` |
| 발생별 선택자 | `.messageText:nth-of-type(k)` + `+ [data-et="message"]` | `.message:nth-child(k of .message)` |
| 참여자 선택자 | `svg>g:has(.actor[name="..."])` | `.lifeline:nth-child(k of .lifeline)`, `.participant:nth-child(k of .participant)` |
| 단위 행 이동량 | SVG 사용자 좌표 `-52px` (`translate: 0 calc(var(--g-closed) * -52px)`), 하단 참여자 `-104px` | SVG 사용자 좌표 `-32px` (`translate: 0 calc(var(--g-closed) * -32px)`) |
| viewBox 불변성 | 기본·확대 모두 `-50 -10 650 431` 유지 (CSS `translate`와 `%` 버튼 위치가 배율에 비례해 자동 스케일) | 기본·확대 모두 `0 0 322 307` 유지 |
| 포커스/스크롤 점프 방지 | 공유 `<input type="checkbox">`에 `position: fixed; width: 0; height: 0; opacity: 0; pointer-events: none` | 동일 |

### 실측 좌표 (화면 px, `g-s2` 클릭 기준)

| 조건 | SVG 크기 | 메시지 y (전 → 접힘 → 재펼침) | `g-s2` y (전 → 접힘) | `scrollY` | 참여자 중심 x (접힘) | 화살표 x (1·3·4, 접힘) | 선택 복사 |
|---|---|---|---|---:|---|---|---|
| Mermaid 기본 (14, 0) | 668×442.9 | `[109, 162.5, 215.9, 269.4, 322.8]` → `[109, 0, 162.5, 215.9, 0]` → 복원 | 270.9 → 217.7 | 0 → 0 | App 180.5, Store 386.0, Cache 숨김 | `[181.5, 381.9]` | `"Audit"` |
| Mermaid 변경 (20, 1) | 429.9×285.1 | `[80, 114.4, 148.8, 183.1, 217.5]` → `[80, 0, 114.4, 148.8, 0]` → 복원 | 184.2 → 150.0 | 1.1 → 1.1 | App 134.7, Store 266.9, Cache 숨김 | `[135.3, 264.3]` | `"Audit"` |
| ZenUML 기본 (14, 0) | 668×636.9 | `[231.5, 297.8, 364.2, 430.6, 497.0]` → `[231.5, 0, 297.8, 364.2, 0]` → 복원 | 433.0 → 366.8 | 1.3 → 1.3 | App 178.5, Store 386.0, Cache 숨김 | `[158.5, 386.0]` | `"Audit\n3"` |
| ZenUML 변경 (20, 1) | 429.9×409.9 | `[159.8, 202.5, 245.2, 287.9, 330.6]` → `[159.8, 0, 202.5, 245.2, 0]` → 복원 | 289.4 → 246.8 | 1.1 → 1.1 | App 133.4, Store 266.9, Cache 숨김 | `[120.5, 266.9]` | `"Audit\n3"` |

### 확인된 제약 및 설계 반영
- 두 렌더러 모두 중복 문구(`Lookup`)를 구조 선택자로 1:1 구분했고, 비인접 두 구간(2·5번)이 한 상태로 함께 접히며 3번(`Audit`)과 공유 참여자(`App`, `Store`)·화살표 정렬·텍스트 선택이 유지됐다. 글꼴·배율 변경 후에도 SVG 사용자 좌표 이동량이 정확히 비례 적용됐다.
- 제약: (1) 문서 스크립트 없는 순수 CSS에서는 앞선 비인접 구간이 1행 압축될 때 `window.scrollY` 점프는 막지만(`scrollY` 불변), 뒤쪽 구간의 화면 y는 앞 구간 압축량만큼 위로 이동한다. (2) 중간 위치의 내부 전용 참여자를 숨길 때 남은 참여자의 x 좌표를 옮기면 기존 SVG 화살표 끝점(`x1`/`x2`)이 분리되므로, 남은 참여자 열 x 좌표는 유지하고 숨긴 열만 제거한다. 이 제약을 `plan.md`에 반영했다.

## 2026-12-14 · T036·T039·T040 최종 검증

### 자동화 회귀 및 계약 검사

| 검사 | 통과 | 실패 | 비고 |
|---|---:|---:|---|
| 001 Python (`test_apply_style`, `test_interactions`, `test_sequence_output`, `test_evidence`) | 21 | 0 | 기존 8 + 신규 13 |
| 010 Python (`test_learning_stages`) | 50 | 0 | 기존 44(MAX_SEP 교체) + 직접 입력·붙여넣기 6 |
| 001 Node (`test_comments.mjs`, `test_preview.mjs`) | 2 | 0 | ZenUML 주석 폭 + 미리보기 마크업·폴백 |

### T035·T036 정적 출력 및 미리보기 인수
- **정적 내보내기 (SVG·PDF·PNG)**: `generate.py`로 생성한 Mermaid·ZenUML 최종 문서(`G–H–G` 비인접 그룹, 반복 `Lookup` 링크, `synchCall · 구현 미확정` 호버, 평가 섹션 포함)에 대해 `export-diagrams.js svg`, `export-document-pdf.js`, `export-document-png.js` 실행 결과 두 형식 모두 종료 0, 원본 `.md` 해시 불변, SVG 내 조작용 CSS(`seq-preview-style`/`seq-grp`) 미유입 확인.
- **실제 VS Code 미리보기**: T005에서 VS Code 1.149.0 격리 프로필로 두 렌더러 실측 완료. 최종 `generate.py` 출력의 반복 요약 링크(SC-020)와 `synchCall · 구현 미확정` 호버(SC-031)는 `test_evidence.py`·`test_preview.mjs`에서 양쪽 형식 일치 검증 완료.
- **미검증 항목**: 실제 온라인 GitHub 웹 렌더러에서의 렌더링은 오프라인 환경상 직접 확인하지 않았으며, `<details class="seq-preview-style">` 제거 사본으로 전체 펜스·평가 가독성만 확인했다.

### T039 격리 설치 검증 (SC-033)
- 임시 프로젝트에서 로컬 아카이브로 (1) `revealing-code-step-by-step` 단독 설치(`.agents/skills` + `.claude/skills` 링크, 시퀀스 스킬 미설치 확인), (2) `generating-sequence-diagrams` 동반 설치(두 스킬 모두 설치, 기존 `revealing-code-step-by-step` 폴더와 사용자 파일은 `.agents/skills-backup/`에 보존, `.claude/skills` 링크 갱신) 모두 통과.

### T040 기존 요구사항 회귀 및 SC-013
- **SC-013**: `928d590` 대비 `.agents/skills/generating-sequence-diagrams/SKILL.md` 본문(YAML 제외, LF 기준) `4500자 → 3409자` (감소 확인).
- **FR-005·006 / FR-008 / FR-009 / FR-013·014**: `SKILL.md`에 안티패턴 점검·교정, 비시퀀스 범위 밖 안내, 스킬 설명 범위 유지 확인; `references/syntax.md`에 MIT 출처 고지 유지 확인; `settings.schema.json`과 `settings.jsonc` 기본값 일치(`test_shipped_settings_match_schema_defaults`) 통과.

### 2026-12-15 · Rationale 왕복 및 분기 반전

- Python 28개, Node 4개 통과. Mermaid와 ZenUML에서 두 표시 설정을 16가지로 조합해 제목, 초기 상태, 이동 링크와 호버 범위를 확인했다.
- IME 예시의 기존 단계 문서와 분석 정보로 두 형식을 생성했다. 12개 제어 분기와 17개 메시지의 코드와 근거를 390px, 1300px 너비에서 호버와 대조하고 모든 항목을 Chrome에서 왕복했다. 이전 Mermaid 본문과 원문 링크 순서를 보존했다.
- 격리된 VS Code 내장 미리보기에서 접힌 항목으로 이동한 후 포커스를 해제해도 내용이 보였다. 두 형식에서 자동으로 열린 상위 묶음과 근거를 한 번에 접고, 상위 묶음을 다시 열어 하위 상태를 확인했다. D와 E를 순서대로 누른 뒤 E의 간선 불투명도는 1, D의 다른 간선은 0.25였다.
- 이 변경에서 실제 GitHub 렌더링과 PNG·PDF·SVG 내보내기는 다시 실행하지 않았다.

### 2026-12-15 · 부모 선택과 복귀 경로

- 수정 전 D → E → D에서 E의 간선이 계속 흐렸다. 수정 후 부모를 누르면 하위 선택과 무관하게 모두 부모 상태를 따른다.
- Chrome에서 Mermaid·ZenUML의 접힌 21번 간선 및 G 분기로 돌아갈 때 D·F·G는 선명하고 E·H·I는 흐렸다. VS Code 내장 미리보기에서 Mermaid의 같은 분기 상태와 두 복귀 링크를 확인했다.
