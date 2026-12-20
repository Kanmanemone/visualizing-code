import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";

const ROOT = path.resolve(import.meta.dirname, "../..");
const GEN = path.join(ROOT, ".agents/skills/generating-sequence-diagrams/scripts/generate.py");
const FIXTURES = path.join(ROOT, "specs/001-zenuml-diagram-skill/fixtures");

test("wrapped captions and jump links stay inside the canvas without moving arrows", async (t) => {
  const scripts = path.join(ROOT, ".agents/skills/exporting-markdown-diagrams/scripts");
  if (!fs.existsSync(path.join(scripts, "node_modules/puppeteer"))) {
    return t.skip("Install the export skill's browser dependencies to run this layout check");
  }
  const puppeteer = createRequire(path.join(scripts, "package.json"))("puppeteer");
  const md = execFileSync("python", ["-B", "-c", `
import sys
from preview import wrap_preview_document
actors = [dict(id=a, displayName=a) for a in "ABC"]
events = [dict(sender=a, receiver=b, occurrenceId=str(i), label=label)
          for i, (a, b, label) in enumerate([
              ("A", "A", "릴리스 키스토어 생성 요청 " * 4),
              ("A", "B", "applicationId" * 8),
              ("C", "C", "사용자 기기별 Split APK 조립 및 배포"),
              ("C", "B", "OK")])]
sys.stdout.buffer.write(wrap_preview_document("", "mermaid", [], actors, events, [],
    evaluation_md="### Rationale - Messages").encode())
`], { cwd: path.dirname(GEN), encoding: "utf8" });
  const browser = await puppeteer.launch();
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 480, height: 640 });
    await page.setContent('<body class="vscode-body">' + md);
    const rows = await page.evaluate(() => {
      const canvas = document.querySelector(".seq-canvas").getBoundingClientRect();
      const centers = [...document.querySelectorAll(".seq-line")].map(line => {
        const rect = line.getBoundingClientRect();
        return rect.left + rect.width / 2;
      });
      const [a, b, c] = centers;
      const expectedLeft = [a, a, c, b];
      return [...document.querySelectorAll(".seq-msg")].map((row, i) => {
        const label = row.querySelector(".seq-lbl");
        const rect = label.getBoundingClientRect();
        const jump = row.querySelector(".seq-jump").getBoundingClientRect();
        const arrow = row.querySelector(".seq-arrow,.seq-self-loop").getBoundingClientRect();
        return {
          fits: rect.left >= canvas.left && jump.right <= canvas.right && jump.width > 0 &&
            label.scrollWidth <= label.clientWidth && rect.bottom <= arrow.top,
          centered: getComputedStyle(label).textAlign === "center",
          lines: Math.round(rect.height / parseFloat(getComputedStyle(label).lineHeight)),
          aligned: Math.abs(arrow.left - expectedLeft[i]) < 1,
        };
      });
    });
    assert.equal(rows.length, 4);
    assert.ok(rows.every(r => r.fits && r.centered && r.aligned), JSON.stringify(rows));
    assert.ok(rows[0].lines > 1 && rows[1].lines > 1 && rows[3].lines === 1);
  } finally {
    await browser.close();
  }
});

function runGenerate(payload, renderer, root) {
  const tmp = path.join(root, `in-${payload.slug}-${renderer}.json`);
  fs.writeFileSync(tmp, JSON.stringify(payload), "utf8");
  const out = execFileSync("python", ["-B", GEN, tmp, "--root", root, "--renderer", renderer], {
    encoding: "utf8",
  });
  return JSON.parse(out.trim());
}

test("non-adjacent G-H-G toggle, duplicate labels, participant hiding, and unsupported fallback", () => {
  const cases = JSON.parse(fs.readFileSync(path.join(FIXTURES, "sequence-cases.json"), "utf8"));
  const split = cases.find((c) => c.id === "split");
  const payload = {
    kind: "code",
    slug: "split-preview",
    confirmedTree: [
      { id: "G", parent: null, depth: 0, purpose: "토큰 관리", with: [], sep: [], sourceRefs: [], revealOrder: 1 },
      { id: "H", parent: null, depth: 0, purpose: "감사 기록", with: [], sep: [], sourceRefs: [], revealOrder: 2 },
    ],
    events: split.events.map((e, i) => ({
      occurrenceId: `e${e.id}`,
      nodeId: i === 2 ? "H" : "G",
      sender: e.sender,
      receiver: e.receiver,
      label: e.label,
      sort: "synchCall",
      implementationUnresolved: i === 0,
    })),
    evaluations: [
      {
        nodeId: "G",
        occurrenceRefs: ["e1"],
        summary: "토큰 발급",
        rationale: "발급 호출",
        limitations: "구현 미확정",
        links: [{ href: "Login.kt#L3", label: "Login.kt:3" }],
      },
      {
        nodeId: "G",
        occurrenceRefs: ["e5"],
        summary: "두 번째 조회",
        rationale: "저장 캐시 조회",
        limitations: "",
        links: [{ href: "Login.kt#L6", label: "Login.kt:6" }],
      },
    ],
  };

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "seq-prev-"));
  try {
    for (const renderer of ["mermaid", "zenuml"]) {
      const res = runGenerate(payload, renderer, tmpDir);
      assert.equal(res.ok, true);
      const md = fs.readFileSync(res.output, "utf8");
      assert.equal((md.match(/<details class="seq-fold" id="seq-g-G" open>/g) || []).length, 1);
      assert.equal((md.match(/class="seq-lbl is-toggle"/g) || []).length, 1);
      assert.match(md, /<div class="seq-stage">/);

    assert.match(md, /::details-content \{ content-visibility: visible !important;/);
      assert.match(md, /<div class="seq-fallback">/);
      assert.doesNotMatch(md, /<div class="seq-outline"/);
      assert.doesNotMatch(md, /translate: 0 calc/);
      assert.match(md, /content: var\(--arrow, "▶\\fe0e"/);
      assert.match(md, /content: "▼\\fe0e"/);
      assert.equal((md.match(/이 문서에 적용되지 못한 &lt;style&gt; 코드/g) || []).length, 1);
      if (renderer === "mermaid") {
        assert.match(md, /\/\* readable-style:start \*\/[\s\S]*\.mermaid-style/);
        assert.doesNotMatch(md, /rect rgba\(/);
      } else {
        assert.match(md, /\/\* readable-style:start \*\/[\s\S]*\.zenuml-style/);
      }
      assert.match(md, /<details class="seq-preview-style">/);
      assert.ok(md.trimEnd().endsWith("</details>\n</div>"));
      assert.match(md, /@supports selector\(:has\(\*\)\)/);
      assert.match(md, /user-select: text/);
      assert.match(md, /<hr class="seq-style-divider">/);
      assert.match(md, /\.seq-col-3\)/);
      assert.match(md, /동기 호출 \(synchCall\) · 구현 미확정 \(implementation unresolved\)/);
      const stripped = md.split('<details class="seq-preview-style">')[0];
      assert.doesNotMatch(stripped, /class="seq-stage"/);
      assert.match(stripped, /Issue/);
      assert.match(stripped, /Audit/);
      assert.match(stripped, /Save/);
      assert.match(stripped, /### Rationale/);
    }
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("five siblings and five nested depth levels cascade collapse and preserve child state (T042/T043)", () => {
  const cases = JSON.parse(fs.readFileSync(path.join(FIXTURES, "sequence-cases.json"), "utf8"));
  const siblings = cases.find((c) => c.id === "siblings");
  const depth = cases.find((c) => c.id === "depth");

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "seq-nest-"));
  try {
    // 1. Five siblings (all depth 0 -> all initially checked; semantic parent with empty occurrenceRefs also gets a toggle)
    const sibPayload = {
      kind: "description",
      slug: "five-siblings",
      confirmedTree: [
        { id: "sem", parent: null, depth: 0, purpose: "전체 조회 묶음", with: [], sep: [], sourceRefs: [], revealOrder: 0 },
        ...siblings.events.map((e, i) => ({
          id: `g${i + 1}`,
          parent: "sem",
          depth: 1,
          purpose: `작업 ${i + 1}`,
          with: [],
          sep: [],
          sourceRefs: [],
          revealOrder: i + 1,
        })),
      ],
      events: siblings.events.map((e, i) => ({
        occurrenceId: `e${e.id}`,
        nodeId: `g${i + 1}`,
        sender: e.sender,
        receiver: e.receiver,
        label: e.label,
        sort: "synchCall",
      })),
      evaluations: [],
    };
    for (const renderer of ["mermaid", "zenuml"]) {
      const res = runGenerate(sibPayload, renderer, tmpDir);
      const md = fs.readFileSync(res.output, "utf8");
      assert.match(md, new RegExp(`<div class="seq-preview seq-${renderer}" hidden>`));
      assert.match(md, /<details class="seq-fold" id="seq-g-sem" open><summary>/);
      assert.match(md, /class="seq-lbl is-toggle"/);

    }

    // 2. Five depth levels (g0 depth=0 open; g1..g3 depth=1..3 closed; collapsing g0 hides all descendants + labels)
    const depthPayload = {
      kind: "description",
      slug: "five-depth",
      confirmedTree: [
        { id: "g0", parent: null, depth: 0, purpose: "깊이 0", with: [], sep: [], sourceRefs: [], revealOrder: 1 },
        { id: "g1", parent: "g0", depth: 1, purpose: "깊이 1", with: [], sep: [], sourceRefs: [], revealOrder: 2 },
        { id: "g2", parent: "g1", depth: 2, purpose: "깊이 2", with: [], sep: [], sourceRefs: [], revealOrder: 3 },
        { id: "g3", parent: "g2", depth: 3, purpose: "깊이 3", with: [], sep: [], sourceRefs: [], revealOrder: 4 },
        { id: "g4", parent: "g3", depth: 4, purpose: "깊이 4", with: [], sep: [], sourceRefs: [], revealOrder: 5 },
      ],
      events: depth.events.map((e, i) => ({
        occurrenceId: `e${e.id}`,
        nodeId: `g${i}`,
        sender: e.sender,
        receiver: e.receiver,
        label: e.label,
        sort: "synchCall",
      })),
      evaluations: [],
    };
    for (const renderer of ["mermaid", "zenuml"]) {
      const res = runGenerate(depthPayload, renderer, tmpDir);
      const md = fs.readFileSync(res.output, "utf8");
      assert.match(md, /id="seq-g-g0" open><summary>/);
      for (let i = 1; i <= 3; i++) assert.ok(md.includes('id="seq-g-g' + i + '"><summary>'));
      assert.match(md, /seq-g-g0" open>[\s\S]*seq-g-g3">[\s\S]*seq-occ-5[\s\S]*(<\/details>\s*){4}/);

      assert.doesNotMatch(md, /translate: 0 calc/);
    }
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test("complex Notes + nested alt/loop/par/opt + synthetic root never collides or leaks empty frames", () => {
  const payload = {
    kind: "code",
    slug: "complex-ime",
    confirmedTree: [
      { id: "N0", parent: null, depth: 0, purpose: "전체 흐름", with: [], sep: [], sourceRefs: [], revealOrder: 0 },
      { id: "N1", parent: "N0", depth: 1, purpose: "초기화", with: [], sep: [], sourceRefs: [], revealOrder: 1 },
      { id: "N2", parent: "N0", depth: 1, purpose: "정렬", with: [], sep: [], sourceRefs: [], revealOrder: 2 },
      { id: "N3", parent: "N0", depth: 1, purpose: "복귀", with: [], sep: [], sourceRefs: [], revealOrder: 3 },
    ],
    events: [
      { occurrenceId: "e1", nodeId: "N1", sender: "Client", receiver: "State", label: "시작", sort: "synchCall" },
      { occurrenceId: "e2", nodeId: "N1", sender: "State", receiver: "State", label: "상태 초기화", sort: null, kind: "state" },
      { occurrenceId: "e3", nodeId: "N2", sender: "Client", receiver: "State", label: "정렬 요청", sort: "synchCall" },
      { occurrenceId: "e4", nodeId: "N2", sender: "State", receiver: "List", label: "즉시 이동", sort: "synchCall", controlPath: ["alt:바닥", "loop:상승 중", "opt:가려짐"] },
      { occurrenceId: "e5", nodeId: "N2", sender: "State", receiver: "State", label: "여백 축소", sort: null, kind: "state", controlPath: ["else:일반", "par:여백"] },
      { occurrenceId: "e6", nodeId: "N2", sender: "State", receiver: "List", label: "부드럽게 이동", sort: "synchCall", controlPath: ["else:일반", "and:스크롤"] },
      { occurrenceId: "e7", nodeId: "N3", sender: "Client", receiver: "State", label: "종료", sort: "synchCall" },
      { occurrenceId: "e8", nodeId: "N3", sender: "State", receiver: "State", label: "여백 복귀", sort: null, kind: "state" },
    ],
    evaluations: [
      { nodeId: "N1", occurrenceRefs: ["e1"], summary: "시작 요약", rationale: "시작 근거", limitations: "", links: [{ href: "Ime.kt#L1", label: "Ime.kt:1" }] },
      { nodeId: "N2", occurrenceRefs: ["e5"], summary: "여백 노트", rationale: "노트 근거", limitations: "", links: [{ href: "Ime.kt#L20", label: "Ime.kt:20" }] },
    ],
  };

  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "seq-complex-"));
  try {
    const res = runGenerate(payload, "mermaid", tmpDir);
    const md = fs.readFileSync(res.output, "utf8");
    // No class="mermaid" collision on outer div
    assert.match(md, /<div class="seq-preview seq-mermaid" hidden>/);
    assert.doesNotMatch(md, /<div class="seq-preview mermaid">/);
    // Synthetic root N0 skipped; N1/N2/N3 start open
    assert.doesNotMatch(md, /id="seq-g-N0"/);
    assert.match(md, /id="seq-g-N1" open/);
    assert.match(md, /id="seq-g-N2" open/);
    assert.match(md, /id="seq-g-N3" open/);
    // Unified Mermaid-parity HTML+CSS stage (.seq-stage) + Mermaid fallback (.seq-fallback) (FR-031)
    assert.doesNotMatch(md, /Note over /);
    assert.match(md, /State->>State: 1\. 상태 초기화/);
    assert.match(md, /<div class="seq-stage">/);
    assert.match(md, /::details-content \{ content-visibility: visible !important;/);
    assert.match(md, /<div class="seq-fallback">/);
    assert.match(md, /class="seq-frame seq-cf-1"/);
    assert.doesNotMatch(md, /:has\(:scope/);
    // Participants intro section appears before diagram with plain borderless Okabe-Ito background highlight (FR-034)
    assert.match(md, /^### Sequence\n\n- <strong style="background:color-mix\(in srgb,#E69F00 24%,transparent\);padding:0 3px;">Client<\/strong>\n/);
    assert.doesNotMatch(md, /aria-hidden="true">●<\/span>/);
    assert.ok(md.indexOf("### Sequence") < md.indexOf('<div class="seq-preview seq-mermaid" hidden>'));
    // In-flow toggle labels (no overlays, no translate) + per-actor Okabe-Ito colors + halo
    assert.doesNotMatch(md, /<div class="seq-outline"/);
    assert.doesNotMatch(md, /translate: 0 calc/);
    assert.doesNotMatch(md, /rect rgba\(/);
    assert.equal((md.match(/class="seq-lbl is-toggle"/g) || []).length, 3);

    assert.doesNotMatch(md, /<label [^>]*title=/);
    assert.match(md, /content: var\(--arrow, "▶\\fe0e"/);
    assert.match(md, /content: "▼\\fe0e"/);
    assert.match(md, /filter: drop-shadow\(1\.5px 0 0 var\(--seq-halo\)\)/);
    assert.match(md, /:not\(\[open\]\)::details-content \{ --parent-visibility: var\(--reveal\); visibility: var\(--reveal, hidden\); \}/);
    assert.match(md, /text-decoration: underline/);
    // Per-actor Okabe-Ito colors applied via --c on columns and outgoing messages
    assert.match(md, /class="seq-col seq-col-1" style="--c:#E69F00;"/);
    assert.match(md, /class="seq-col seq-col-2" style="--c:#56B4E9;"/);
    assert.match(md, /class="seq-col seq-col-3" style="--c:#009E73;"/);
    assert.match(md, /class="seq-msg seq-occ-1" data-occ="e1" style="[^"]*--c:#E69F00;/);
    assert.match(md, /class="seq-msg is-self seq-occ-2" data-occ="e2" style="[^"]*--c:#56B4E9;/);
    assert.equal((md.match(/이 문서에 적용되지 못한 &lt;style&gt; 코드/g) || []).length, 1);
    assert.match(md, /\/\* readable-style:start \*\/[\s\S]*\.mermaid-style/);
    assert.ok(md.indexOf("### Rationale") < md.indexOf('<details class="seq-preview-style">'));
    assert.ok(md.trimEnd().endsWith("</details>\n</div>"));
    assert.doesNotMatch(md, /label\.seq-toggle/);
    // Code-based sequence labels carry stage step prefixes (FR-032)
    assert.match(md, /1\. 시작/);
    assert.match(md, /2\. 정렬 요청/);
    for (const title of ["A. when", "B. while", "C. if", "D. else", "E. parallel", "F. parallel"]) {
      assert.ok(md.includes('<span class="seq-frame-tag">' + title + '</span>'));
    }
    assert.match(md, /#### <a id="seq-br-a"><\/a>A\. when \\\[바닥\\\]/);
    assert.match(md, /\[A\. when \\\[바닥\\\]\]\(#seq-br-a\)/);
    assert.match(md, /href="#seq-diagram-br-a"/);
    assert.match(md, /@keyframes seq-reveal/);
    assert.match(md, /summary \.seq-refold:active/);
    assert.match(md, /animation-play-state: running/);
    assert.match(md, /href="#seq-br-a"/);
    assert.match(md, /\*\*조건\*\*:\n  - \[A\. when[^\n]+\n  - \[B\. while/);

    assert.ok(md.indexOf("<!-- br:a -->") < md.indexOf("<!-- occ:e1 -->"));
    assert.match(md, /\[data-branch="a"\]:hover/);
    assert.match(md, /data-path="d e" data-owner="e"/);
    assert.match(md, /data-path="d f" data-owner="f"/);
    assert.match(md, /data-branch="d"\] > \.seq-set:focus\) \[data-path~="d"\] \{ animation-play-state: running;/);
    assert.match(md, /data-branch="d"\] > \.seq-clear:focus\) \[data-path~="d"\] \{ animation-name: none;/);
    const resets = md.split("\n").filter(line => line.includes('data-owner=') && line.includes('animation-name: none'));
    for (const key of ["br-e", "msg-e5"]) {
      const owners = resets.filter(line => line.includes('#seq-diagram-' + key + '"'))
        .map(line => line.match(/data-owner="([^"]+)"/)[1]);
      assert.deepEqual(owners, ["d", "e"]);
    }
    assert.doesNotMatch(md, /> :not\(\.is-toggle\) \{ opacity:/);
    assert.doesNotMatch(md, /<span class="seq-frame-tag"[^>]*>[a-z]+\. and<\/span>/);
    assert.match(md, /background: color-mix\(in srgb, var\(--fc, #52687e\) 30%, var\(--seq-halo\)\);/);
    assert.match(md, /:scope \.seq-frame-cond \{[^}]*filter: drop-shadow\(1\.5px 0 0 var\(--seq-halo\)\)/);
    assert.match(md, /\.seq-frame \{ position: relative; pointer-events: none;/);
    assert.match(md, /:scope \.seq-frame::before \{ content: ""; position: absolute; inset: 0 calc\(var\(--d, 1\) \* 16px\); border: 1px solid var\(--bd\);/);
    assert.doesNotMatch(md, /border-left: 3px solid/);
    assert.doesNotMatch(md, /:scope \.seq-frame:hover/);
    assert.doesNotMatch(md, /:scope \.seq-frame-cond \{ position: absolute;/);
    // Standard preset preserves alt/opt/loop/par
    const stdIn = path.join(tmpDir, "std-in.json");
    fs.writeFileSync(stdIn, JSON.stringify({ ...payload, slug: "complex-std" }), "utf8");
    const stdRes = JSON.parse(execFileSync("python", [
      "-B", GEN, stdIn, "--root", tmpDir, "--renderer", "mermaid", "--control-labels", "standard",
    ], { encoding: "utf8" }));
    const stdMd = fs.readFileSync(stdRes.output, "utf8");
    assert.match(stdMd, /<span class="seq-frame-tag">A\. alt<\/span>/);
    assert.match(stdMd, /<span class="seq-frame-tag">B\. loop<\/span>/);
    assert.match(stdMd, /<span class="seq-frame-tag">C\. opt<\/span>/);
    assert.match(stdMd, /<span class="seq-frame-tag">E\. par<\/span>/);
    // Every occurrence in Sequence has a matching entry in Rationale
    for (let i = 1; i <= 8; i++) {
      assert.match(md, new RegExp(`<!-- occ:e${i} -->`));
    }
    // hover=false disables hover CSS while keeping Rationale
    const noHoverIn = path.join(tmpDir, "nohover-in.json");
    fs.writeFileSync(noHoverIn, JSON.stringify({ ...payload, slug: "complex-nohover" }), "utf8");
    const noHoverRes = JSON.parse(execFileSync("python", [
      "-B", GEN, noHoverIn, "--root", tmpDir, "--renderer", "mermaid", "--hover", "false",
    ], { encoding: "utf8" }));
    const noHoverMd = fs.readFileSync(noHoverRes.output, "utf8");
    assert.doesNotMatch(noHoverMd, /\/\* seq-hover:start \*\//);
    assert.match(noHoverMd, /### Rationale/);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});
