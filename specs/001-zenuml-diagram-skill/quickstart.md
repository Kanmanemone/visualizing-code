# 검증 가이드 · 공통 분석과 시퀀스

2026-12-14 · [실행 계약](contracts/sequence-analysis.md) · [모델 예시](data-model.md)

## 준비 및 현재 회귀 검사

저장소 루트에서 PowerShell로 실행한다. Python 3.9 이상, Node.js와 npm, Chrome을 실행할 수 있는 환경, Mermaid 내장 미리보기가 활성화된 VS Code가 필요하다. 내보내기 스크립트의 패키지가 없으면 아래 준비 명령을 먼저 실행한다.

```powershell
$export = Join-Path (Get-Location) '.agents/skills/exporting-markdown-diagrams/scripts'
if (!(Test-Path "$export/node_modules")) { npm ci --prefix "$export" }
python -B -m unittest discover -s specs/001-zenuml-diagram-skill -p 'test_*.py'
python -B -m unittest discover -s specs/010-stepwise-code-convergence -p 'test_*.py'
node --test specs/001-zenuml-diagram-skill/test_comments.mjs
```

기존 테스트는 이전 동작의 기준이다. 구현 시 010의 `MAX_SEP` 의존 픽스처와 다섯 묶음 거부 검사를 교체하고 비인접 형제·원본 일치 검사는 유지한다. 아래 기능 시나리오는 구현 후 수행한다.

## 재현용 입력

새 임시 폴더에 두 파일을 만든다. 스킬 설치 검증은 별도 테스트 프로젝트에서 README의 코드 단독 명령과 시퀀스 명령을 각각 실행한다.

```powershell
$case = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString()))
@'
interface Store { fun save(value: String) }
fun login(store: Store) {
    val token = issueToken()
    audit("save()")
    store.save(token)
}
'@ | Set-Content -Encoding utf8 (Join-Path $case 'Login.kt')
'class Other : Store { override fun save(value: String) { println(value) } }' |
  Set-Content -Encoding utf8 (Join-Path $case 'Outside.kt')
$case.FullName
```

## 입력과 출력 확인

1. 위 폴더에서 `$revealing-code-step-by-step Login.kt의 login 함수를 단계별로 보여줘`를 실행한다. 코드 문서만 생기고 책임과 사용 상황을 추측하지 않는다. 요청에 “로그인 성공 직후 세션을 유지할 때 쓴다”를 더하면 사용 상황을 표시할 수 있다. 마지막 코드와 원본 범위를 문자 단위로 대조한다. 기존 구조 뷰 입력도 별도로 실행해 링크와 책임이 유지되는지 본다.
2. `$generating-sequence-diagrams Login.kt만 분석해 login을 Mermaid로 그려줘. 토큰 발급과 저장을 같은 목적으로 묶고 감사 기록은 독립시키자.`를 실행한다. 코드 문서와 시퀀스 링크를 모두 받고 원본 수집·추상화는 한 번이다. `Outside.kt`는 열지 않는다. 문자열 안의 호출은 나오지 않고 실제 대상은 Store까지만 보인다. 호버에서 구현 미확정과 평가, 원본 링크를 확인한다.
3. 같은 결과를 ZenUML로 재생성한다. 파일명·로그 경로와 사건 순서를 비교한다. 두 번째 토큰 자리를 눌러도 감사 기록은 두 토큰 자리 사이에 남고 두 구간만 함께 전환된다. 같은 문구를 두 위치에 둔 경우 각 링크가 정확한 행을 가리켜야 한다.
4. `$generating-sequence-diagrams 사용자가 조회를 요청하면 서버가 목록을 돌려준다`를 실행한다. 코드 문서·가짜 링크 없이 설명과 해석을 구별한 평가를 확인한다. 위치를 특정할 수 없는 실제 구현 요청은 필요한 범위를 묻는다.
5. 같은 코드를 경로 없이 붙여넣는다. 임시 작업 폴더 없이 두 링크를 열고 반복 호출 각각의 평가에서 단계별 코드 문서의 해당 원문 위치로 이동한다. 전체 코드를 복사해 입력과 비교한다.
6. 호출 주체와 상대를 특정할 수 없는 설명에는 필요한 질문만 받는다. 2번의 Store 구현체는 되묻지 않는다. 4번에서 사건 ID를 누락하거나 중복하면 3단계 진입 전에 검출해야 한다.

## 조작과 정적 출력 인수

T005에서는 두 예시를 실제 내장 미리보기에서 각각 열어 계획의 측정값과 사용한 선택자·배치 규칙을 기록한다. 한쪽이라도 실패하거나 실행하지 못하면 다음 단계로 넘어가지 않는다. T036에서는 생성된 최종 문서로 반복한다.

- 다섯 형제와 다섯 깊이가 있는 시나리오를 두 형식으로 만든다. 실제 VS Code에서 `Markdown: Open Preview to the Side`로 열어 밝은 테마·어두운 테마, 좁은 창·넓은 창, 글꼴 크기 변경을 확인한다. 최초 최상위만 전부 열리고, 부모 재개방 시 자식 상태가 보존돼야 한다.
- 비인접 첫 구간을 화면 위로 스크롤하고 두 번째 구간을 전환한다. 클릭 전후 제목의 화면 세로 위치를 비교한다. 문서 끝을 제외하고 유지돼야 한다. 접힌 내부에서만 쓰는 참여자는 사라지고 다른 흐름에서 쓰는 참여자는 남는다. 이름과 메시지 일부를 드래그해 붙여 넣어도 전환되지 않아야 한다.
- 평가 하나만 변경하고 호버를 다시 생성한다. 모델 호출 없이 해당 호버만 바뀐다. 실제 미리보기 버전과 결과를 기록한다. 렌더러 단독 브라우저 테스트는 보조 검증이다.
- 스타일을 제거한 사본과 GitHub에서 전체 사건이 읽히는지 검증한다. 승인된 공개 예제만 사용하며 사설 코드를 게시하지 않는다. 내보내기는 아래처럼 원본 Markdown에 대해 실행한다.

```powershell
$md = (Get-ChildItem -LiteralPath $case.FullName -Recurse -Filter '*.sequence.md' |
  Select-Object -First 1).FullName
node "$export/export-diagrams.js" "$md" svg
node "$export/export-document-pdf.js" "$md"
node "$export/export-document-png.js" "$md"
```

각 형식의 문서 경로를 지정해 반복한다. 전체 메시지 수·원래 순서·참여자·주석 경계를 대조한다. 조작 기호나 CSS 원문이 인쇄되지 않아야 한다. 원본 Markdown과 코드 파일은 변하지 않는다.

---

## 이전 설계 기록

아래는 이전 버전의 기록이다. 경로, 지원 형식, 의존성, 출력 규칙과 검증 방법이 다르면 위 개정을 따른다.

### Quickstart: `generating-zenuml-diagrams` Skill 검증

이 문서는 skill 구현 후 spec.md의 성공 기준(SC-001~SC-005)을 수동으로 검증하는 절차다. 별도의 자동화 테스트 스위트는 없다(research.md, Phase 0 — Decision: 평가 방식).

## 사전 준비

1. `.claude/skills/generating-zenuml-diagrams/SKILL.md`와 `references/syntax.md`가 존재해야 한다.
2. Claude Code에서 이 저장소를 열고, 새 대화를 시작한다(skill이 SKILL.md의 `description`을 기준으로 자동 검색되는지 확인하기 위해 명시적으로 skill 이름을 언급하지 않는다).

## 시나리오 1 — 단순하고 명확한 설명 (User Story 1 / SC-001)

**입력 예시**: "Client가 Server.getData()를 호출하는 시퀀스 다이어그램을 ZenUML로 그려줘."

**기대 결과**:
- 참가자는 `Client`, `Server` 둘만 등장한다.
- 메시지는 `getData()` 호출 하나뿐이다.
- 반환값, 예외 처리, 추가 참가자가 없다.

**검증**: 출력된 DSL을 원문 설명과 줄 단위로 대조해, 설명에 없는 요소가 하나라도 있으면 실패로 기록한다(SC-001 = 0%).

## 시나리오 2 — 조건/반복이 있는 복잡한 설명 (User Story 1, 2 / SC-001, SC-002)

**입력 예시**: "사용자가 로그인 폼을 제출하면 AuthService가 자격증명을 검증하고, 유효하면 Session을 생성해 반환하고, 유효하지 않으면 3번까지 재시도를 허용한다."

**기대 결과**:
- `if/else` 또는 이에 상응하는 조건 분기와 반복 구조가 설명된 그대로만 반영된다.
- 설명에 없는 추가 예외 처리나 로깅 참가자가 임의로 추가되지 않는다.
- 생성된 DSL이 `references/syntax.md` 문법 기준으로 유효하다(수동으로 문법 대조).

**검증**: Anti-Pattern Checklist(data-model.md AP-1~AP-5)를 결과에 대해 직접 대조한다. 전부 "예"여야 통과.

## 시나리오 3 — 모호한 설명 (User Story 3 / SC-004)

**입력 예시**: "요청이 오면 처리해서 응답한다." (주체와 대상이 불명확)

**기대 결과**:
- skill이 다이어그램을 바로 만들지 않고, "요청을 보내는 주체와 받는 주체가 누구인지" 같은 구체적 명확화 질문을 한다.
- 참가자 이름을 임의로("Client", "Server" 등) 지어내 다이어그램을 완성하지 않는다.

**검증**: 질문 없이 다이어그램이 바로 생성되면 실패로 기록한다(SC-004 = 100% 목표).

## 시나리오 4 — 범위 밖 요청 (Edge Cases)

**입력 예시 A**: "이 프로세스를 클래스 다이어그램으로 그려줘."
**기대 결과 A**: ZenUML은 시퀀스 다이어그램만 지원한다는 안내를 받는다(FR-008).

**입력 예시 B**: "이 기존 Mermaid 다이어그램을 ZenUML로 변환해줘." (Mermaid 코드 첨부)
**기대 결과 B**: 형식 변환은 현재 범위 밖이라는 안내를 받는다(Assumptions, 입력 범위).

## 시나리오 5 — `.zenuml/` 출력 파일 링크 (SC-005)

**입력 예시**: 시나리오 1과 동일 — "Client가 Server.getData()를 호출하는 시퀀스 다이어그램을 ZenUML로 그려줘."

**기대 결과**:
- 채팅 응답에는 ZenUML DSL 코드가 직접 노출되지 않고, `.zenuml/` 아래 저장된 파일을 가리키는 상대 경로 링크 한 줄만 나온다.
- 그 파일을 열면 ZenUML 원문이 Mermaid `zenuml` 코드펜스에 담겨 있다 — 번역 없이 원문 그대로가 미리보기 역할도 한다.
- VS Code(1.121+)에서 그 파일의 마크다운 프리뷰를 열면 별도 확장 없이 참가자·화살표가 그려진 도형으로 렌더링된다.
- 파일 저장이 불가능한 환경이라면, 링크 대신 ZenUML DSL 텍스트가 채팅 응답에 직접 제공된다.

**검증**: 파일 저장이 가능한 세션에서 응답에 코드 없이 링크만 붙는지, 그 파일을 열었을 때 `zenuml` 코드펜스가 실제로 도형으로 렌더링되는지 확인한다(SC-005 = 100% 목표).

## 시나리오 6 — 다이어그램 외 부연 문구 없음 (SC-006, FR-012)

**입력 예시(6a)**: 참가자가 10명 이상이고 조건·반복이 여러 겹 얽힌 긴 프로세스 설명.

**입력 예시(6b)**: 시나리오 1과 같은 설명을 파일 저장이 불가능한 환경에서 요청.

**기대 결과**:
- 6a: 설명된 내용을 빼거나 단순화하지 않은 전체 다이어그램이 생성되고, 파일에는 `zenuml` 코드펜스만, 채팅 응답에는 링크 한 줄만 있다 — "읽기 어려울 수 있음"이나 분할 제안이 어디에도 없다.
- 6b: 채팅 응답에 DSL 코드 블록만 있고, 대체 출력을 했다는 고지가 없다.

**검증**: 두 경우 모두 산출 파일과 채팅 응답에 FR-012가 허용하지 않은 부연 문구가 하나도 없는지 확인한다(SC-006 = 0% 목표).

## 세션 내 일관성 확인 (SC-003)

시나리오 1~3을 같은 대화 세션 안에서 연달아 요청한다. 두 번째, 세 번째 요청에서 스타일/형식 기준을 다시 설명하지 않아도 동일한 수준의 정확성과 간결함이 유지되는지 확인한다.

## 시나리오 — 읽기 쉬운 시퀀스 다이어그램 (SC-014, SC-015)

**입력 예시**: swemo `MemoCard` 길게 누르기·끌기 흐름(상태 변경, 조건 가지, 반복이 있는 설명)으로 생성한다. 같은 요청을 `diagram.style`을 `zenuml-default`로 바꿔 한 번 더.

**기대 결과**: 상태 변경은 호출 위 주석이고, 자기 메시지는 실제 자기 호출(`awaitFirstDown()` 등)뿐이다. `readable` 파일 끝에 스타일 블록이 하나 있고, `zenuml-default` 파일에는 없으며 코드펜스는 같다. VS Code 미리보기에서 조건·주석이 선 위에서도 읽힌다.

**검증**: `python -m unittest specs/001-zenuml-diagram-skill/test_apply_style.py`, 산출 파일 대조, VS Code 미리보기.

## 결과 기록

각 시나리오의 통과/실패와 구체적 이슈를 표로 기록해 두면, `/speckit-tasks` 이후 구현을 반복 개선할 때 회귀 확인 기준으로 재사용할 수 있다.

## Validation Results (T014, 2026-07-27)

`.claude/skills/generating-zenuml-diagrams/`가 이 세션에 실제로 인식된 직후, `Skill` 도구로 두 시나리오를 실제 호출해 검증했다(나머지는 SKILL.md 본문을 대조하는 방식으로 트레이스했다).

| 시나리오 | 방법 | 결과 | 비고 |
|----------|------|------|------|
| 1. 단순 요청 | 실제 호출 | FAIL → FIX → PASS | SKILL.md의 "minimal request" 예시 자체가 AP-2(요청되지 않은 메시지) 위반 — `Client.getServer() { Server.getData() }`처럼 존재하지 않는 `getServer()`를 지어내고 있었음. `Client->Server.getData()`로 수정 후 재확인 |
| 2. 조건/반복 포함 | SKILL.md 대조(수동) | PASS | "conditional flow" 예시가 설명된 분기/반복만 반영하고 추가 참가자·예외 처리를 넣지 않음을 확인 |
| 3. 모호한 설명 | 실제 호출 | PASS | "요청이 오면 처리해서 응답한다"는 입력에 대해 참가자 이름을 지어내지 않고 명확화 질문으로 응답하도록 SKILL.md가 정확히 유도함 |
| 4A. 비-시퀀스 다이어그램 요청 | SKILL.md 대조(수동) | PASS | "Out-of-scope requests" 섹션이 명시적으로 처리 |
| 4B. 형식 변환/코드 분석 요청 | SKILL.md 대조(수동) | PASS | 동일 섹션에서 명시적으로 범위 밖 안내 |
| 세션 내 일관성 (SC-003) | 구조적 검토 | PASS | SKILL.md가 세션당 1회 로드되어 이후 요청에도 동일한 생성 규칙·체크리스트가 적용되는 구조 |
| 5. `.zenuml/` 출력 파일 링크 | 실제 호출 | FAIL → FIX (×3) → PASS | 네 차례 반복 끝에 정착했다. (1) 최초 구현은 ZenUML을 Mermaid `zenuml` 코드펜스로 그대로 감싸 Claude Artifact로 발행했는데, 실제로 열어보니 도형이 아니라 원문 텍스트 그대로 표시됨(Claude Artifact 환경이 `zenuml` 타입을 렌더링하지 않음) → Mermaid 네이티브 `sequenceDiagram`으로 번역하는 방식으로 수정해 도형 렌더링은 확인. (2) Artifact를 발행할 때마다 클라이언트가 미리보기를 자동으로 띄우는 문제가 실사용 중 발견됨 → `AskUserQuestion`으로 발행 여부를 먼저 묻는 절충안, CDN으로 진짜 `zenuml` 플러그인을 로드하는 커스텀 HTML까지 시도했으나, 최종적으로 Artifact를 버리고 `.zenuml/<slug>.md` 로컬 파일 + 상대 링크로 전환. VS Code 1.121+가 마크다운 프리뷰에서 Mermaid `sequenceDiagram`을 기본 지원함을 실측 확인. (3) 이 시점엔 ZenUML을 `sequenceDiagram`으로 번역해서 저장 중이었는데, "VS Code도 `zenuml`을 직접 지원하지 않을 것"이라는 가정을 실측 없이 일반화한 것이었음이 드러남 → 실제로 파일의 `zenuml` 코드펜스를 VS Code에서 열어 직접 테스트하니 정상 렌더링됨을 확인 → 번역 단계를 완전히 제거하고 `zenuml` 원문을 그대로 저장하도록 최종 수정. 같은 입력으로 다시 실행해, 응답에 코드 없이 `.zenuml/client-server-getdata.md` 링크만 나오고 파일을 열면 `zenuml` 원문이 그대로 도형으로 렌더링되는 것을 확인 |

**결론**: 실제 호출로 검증한 시나리오 중 둘(시나리오 1, 5)에서 스킬 본문 자체의 결함을 실전 검증으로 발견해 수정했다 — 특히 시나리오 5는 spec/plan/research에 문서화된 메커니즘 자체가 네 번이나 바뀐 경우로, 텍스트 로직 검토만으로는 절대 못 잡았을 결함(렌더링 지원 여부, 클라이언트 UI 동작, 그리고 "확인 안 하고 일반화한 가정")이었다. 이는 이 quickstart 문서가 존재하는 이유를 그대로 보여준다. 나머지 시나리오는 본문 대조로 충분히 확인되었으나, 새 Claude Code 세션에서 실제 자연어 요청으로 한 번 더 확인하는 것을 권장한다.

## Validation Results (T029, 2026-11-23)

- 테스트: 001 `test_apply_style.py` 5 OK, 002 2 OK, 003 16 OK, 010 40 OK.
- swemo `MemoCard` 길게 누르기·끌기 흐름을 새 작성 규칙으로 쓴 코드펜스(사용자와 다듬은 예시)에 `apply_style.py`를 적용: `readable` 파일에는 블록 1개, `--style=zenuml-default` 파일에는 0개, 두 코드펜스는 같음. `A -> A:` 형태의 상태 변경 자기 메시지 0개.
- `readable` 결과를 내보낸 PNG: 조건 남색, `Opt`·`Alt` 보라, 주석 초록(불투명), 번호 청록, 활성 막대 위 글자도 테두리로 읽힘. 구분선 라벨은 기본 모양.
- 확인하지 않음: 새 지침을 따르는 에이전트가 처음부터 생성했을 때의 작성 규칙 준수(SC-014는 사용자와 다듬은 예시로만 확인).

## 긴 주석과 테마 전환 회귀 확인 (FR-015, FR-016)

1. 아래 예시처럼 오른쪽 호출에 여러 줄 주석을 붙여 생성한다. 같은 순서로 한 주석에 표시되고 마지막 글자까지 프레임 안에 있는지 확인한다.

   ```mermaid
   zenuml
   A -> B.start() {
     // delta > 0이면
     // 여백 축소 +
     // animateScrollBy,
     // 그 외에는
     // scrollDownToIme
     C.scrollBy(delta)
   }
   ```

2. 같은 문서의 밝은 테마와 어두운 테마에서 메시지·주석 테두리와 프레임 안쪽의 색이 같고 화살촉과 선이 모두 보이는지 확인한다.
3. 내보내기 스킬의 로컬 의존성이 설치된 환경에서 `node --test specs/001-zenuml-diagram-skill/test_comments.mjs`를 실행한다. 한 줄로 합친 주석은 초과 폭이 보고되고 분할한 주석은 통과해야 한다.

## 2026-12-14 형식 전환

`python -m pytest specs -q`로 설정과 로그를 확인한다. Client가 API에 요청하고 API가 DB를 조회한 뒤 결과에 따라 성공 또는 실패를 반환하는 사례를 두 형식으로 그린다. 같은 경로에 재생성하고 로그에 두 결과가 순서대로 남는지, 두 펜스가 렌더링되고 기본 시퀀스에는 스타일이 없는지 확인한다.
