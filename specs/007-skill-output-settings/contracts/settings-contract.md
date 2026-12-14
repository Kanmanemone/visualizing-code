# Contract: 스킬 설정 파일과 공통 처리

## 파일 계약

- 위치: `<skill dir>/settings.jsonc`(사용자 편집), `<skill dir>/settings.schema.json`(옵션 정의).
- `settings.jsonc`: 주석(`//`, `/* */`)을 허용하는 JSON. 최상위는 객체. 묶음 객체 아래 옵션 키. 키·값은 영어.
- 배포본 `settings.jsonc` 맨 위 두 줄과 각 옵션 바로 위 주석 형식:

  ```jsonc
  // <skill> 설정 — 요청 문장에서 다르게 말하면 그 요청에서는 말한 쪽이 우선
  // 토큰 소모(초기 기본값 대비): [-] 줄어듦  [0] 거의 같음  [+] 늘어남  [++] 큼
  {
    "<group>": {
      // <한국어 의미 한 줄> (초기 기본값: <default>)
      //   <값1> [<토큰 영향>] <뜻>
      //   <값2> [<토큰 영향>] <뜻>
      "<leaf key>": <default>
    }
  }
  ```

  값 이름은 열을 맞춰 적는다. `number`·`relativePath`는 값 목록 대신 `//   허용 [<토큰 영향>] <규칙>` 한 줄을 쓴다. 주석 내용은 옵션 정의의 `description`·`values`·`tokenImpact`·`default`와 같아야 한다.

## 공통 처리 계약 (모든 스킬 공통)

1. 실행마다 옵션 정의와 설정 파일을 새로 읽는다.
2. data-model.md "해석 규칙" 표대로 값을 정한다.
3. 안내 문구는 채팅 응답에만 붙인다(산출 파일에 넣지 않음). 형식: `⚙️ 설정 안내: <스킬 디렉터리 기준 파일 경로> — <내용>`.
4. 스킬은 설정 파일을 고치지 않는다.

## generating 스크립트 계약 (FR-017b)

- `generating-architecture-views`, `generating-sequence-diagrams`는 각자 `scripts/read_settings.py`를 둔다(다른 스킬의 코드를 import하지 않음 — 003 FR-014). 표준 라이브러리만 쓰고 Python 3.9 이상에서 돈다.
- 인터프리터는 `python3` → `python` → `py -3` 순으로 찾되 Windows에서는 `python` → `py -3` → `python3` 순으로 찾아(Windows의 `python3`은 Microsoft Store 안내만 띄우는 경우가 많음) `<인터프리터> scripts/read_settings.py`로 실행한다. 출력은 exporting의 `read-settings.js`와 같은 한 줄 JSON `{"values": {...}, "notices": ["..."]}`이고 종료 코드는 0이다.
- 인터프리터를 찾지 못하거나 실행이 실패하면 스킬은 옵션 정의(`settings.schema.json`)의 `default`만 읽어 쓰고(`settings.jsonc`는 읽지 않음) `⚙️ 설정 안내: settings.jsonc — 설정 스크립트를 실행하지 못해 모든 값을 기본값으로 사용` 한 줄을 남긴다.

### architecture 노드 이름 적용 계약 (FR-012d)

- `dependency.nodeNameFormat.declarationMarkers = true`: 실제 원본에서 확인한 파일 내부 선언 키워드를 이름 앞에 보인다. `false`: 선언 키워드를 감춘다.
- `dependency.nodeNameFormat.fileExtensions = true`: 실제 파일 자체를 가리키는 노드의 마지막 확장자를 보인다. `false`: 확장자를 감춘다. 스킬은 파일 자체 노드에 항상 확장자를 쓰고, 감추는 일은 `build_diagram.py`가 한다.
- `dependency.sourceFile.enabled = true`: 링크가 있고 파일 자체 노드가 아닌 노드의 위쪽 모서리에 그 노드가 나온 파일 이름을 작은 회색 글씨로 보인다(003 FR-037). `false`: 보이지 않는다.
- `dependency.sourceFile.position = right | left`: 그 파일 이름을 오른쪽 위 또는 왼쪽 위 모서리에 붙인다.
- `dependency.nodeNameFormat.functionParentheses = true`: 실제 원본에서 함수임을 확인한 노드 이름 끝에 `()`를 정확히 한 번 붙인다. `false`: 붙이지 않는다.
- 세 값은 독립적으로 적용한다. 함수 종류나 파일 확장자를 언어별 목록으로 판별하지 않고 입력 근거로 확인한다.
- 적용 범위는 Dependency 라벨뿐이다. Responsibility·Collaboration 이름, Mermaid ID, 링크 대상과 hover 내용은 바꾸지 않는다.
- 요청이 표시 방식을 직접 밝히면 그 요청에서만 해당 값보다 우선한다.

### architecture 옅은 선 계약 (FR-012f)

- `dependency.faintNonUsageEdges = true`: 라벨이 `생성`·`전달`·`타입 참조` 중 하나와 정확히 같은 간선을 출발 노드 색을 옅게 한 선으로 진한 선 아래에 그리고, 범례에 `옅은 간선: 사용 외 의존 (생성·전달 등)` 한 줄을 붙인다(003 FR-044·FR-045). `false`: 모든 간선을 진한 선으로 그리고 범례 줄을 붙이지 않는다.
- 이 값은 `build_diagram.py`만 읽는다. 스킬이 쓰는 라벨은 값과 상관없이 같다. 요청이 값을 직접 밝히면 `--faint-edges=<true|false>`로 그 요청에서만 우선한다.

### zenuml 스타일 계약 (FR-015d)

- `diagram.style = readable`: 저장 뒤 `apply_style.py`가 산출 파일 끝에 고정 스타일 블록(001 research "스타일 블록")을 붙인다. 이미 있으면 바꿔 끼운다. `zenuml-default`: 블록을 붙이지 않고, 있으면 지운다. 다이어그램 코드펜스는 바꾸지 않는다.
- 요청이 값을 직접 밝히면 `--style=<readable|zenuml-default>`로 그 요청에서만 우선한다. 허용되지 않는 값이면 설정 값을 쓰고 `⚙️ 설정 안내` 한 줄을 출력한다.

## exporting 스크립트 계약

- `node scripts/read-settings.js` → 표준 출력에 `{"values": {...}, "notices": ["..."]}` 한 줄 JSON. 종료 코드 0(설정 문제로 실패하지 않음).
- `export-diagrams.js`, `export-document-pdf.js`는 시작할 때 같은 로더로 설정을 읽어 `png.scale`, `output.directory`를 적용한다. 명시적 출력 경로 인자가 있으면 그 경로가 `output.directory`보다 우선한다. 안내 문구는 출력하지 않는다(SKILL.md가 `read-settings.js`로 이미 전달).
- `export-document-pdf.js`는 HTML 단계에서 모든 `<details>`에 `open`을 붙여 인쇄한다(FR-015).
- 모든 mermaid-cli 호출은 `render.theme`을 따른다(FR-014c). `vscode-light-plus`이면 `scripts/vscode-light-plus.json`을 함께 넘기고, `mermaid-default`이면 아무것도 더하지 않는다. 명령줄 끝의 `--theme=<값>`이 설정보다 우선하며, 허용되지 않는 값이면 설정 값을 쓰고 `⚙️ 설정 안내` 한 줄을 출력한다.

## exporting 대화 계약

- `questions.enabled = true`: 기존 질문 규칙 그대로. 각 질문의 선택지 중 `defaults.*` 값(`settings.jsonc`에 사용자가 설정한 값이며, 초기 기본값이 아님)과 같은 것의 `label` 끝에 ` (기본값)`을 붙인다. 기본값이 `none`이면 붙이지 않는다.
- `questions.enabled = false`: 빠진 형식·범위·레이아웃을 `defaults.*`로 채운다. `none`이라 채울 수 없는 항목만 기존 규칙대로 묻는다(이때 " (기본값)"은 붙지 않음).
- 문서 전체 범위의 형식 고정(PDF), 형식·범위 한 번에 묻기, 레이아웃 후속 질문 규칙은 바뀌지 않는다.

### architecture 링크 노드 글자색 계약 (FR-012g)

- `dependency.linkStyle = plain`: Dependency 다이어그램에서 링크가 있는 노드 이름을 링크 없는 노드와 같은 글자색으로, 평소에는 밑줄 없이 보인다(003 FR-046). `link`: 보는 곳의 링크 색과 밑줄을 그대로 둔다.
- 이 값은 `build_diagram.py`만 읽는다. 스킬이 쓰는 다이어그램은 값과 상관없이 같다. 요청이 값을 직접 밝히면 `--link-style=<plain|link>`로 그 요청에서만 우선한다.

## 2026-12-14 시퀀스 표현 선택

`generating-sequence-diagrams`의 `diagram.renderer`는 enum(mermaid, zenuml)이다. 요청이 설정보다 우선하며 diagram.style은 zenuml에서만 사용한다. 두 생성 스킬은 log.directory 아래 산출물과 같은 이름에 이력을 추가한다.
