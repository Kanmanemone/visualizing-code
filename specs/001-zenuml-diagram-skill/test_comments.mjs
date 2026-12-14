import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const checker = fileURLToPath(new URL("../../.agents/skills/generating-sequence-diagrams/scripts/check_comments.mjs", import.meta.url));

test("report overflowing notes and accept the same text on multiple lines", (t) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "zenuml-comments-"));
  const file = path.join(dir, "flow.md");
  t.after(() => fs.unlinkSync(file));
  t.after(() => fs.rmdirSync(dir));
  const native = "```mermaid\nsequenceDiagram\n    A->>B: go()\n```\n";
  fs.writeFileSync(file, native);
  assert.equal(spawnSync(process.execPath, [checker, file]).status, 0);
  assert.equal(fs.readFileSync(file, "utf8"), native);
  for (const separator of [" ", "\n  // "]) {
    const note = ["delta > 0이면", "여백 축소 +", "animateScrollBy,", "그 외에는", "scrollDownToIme"].join(separator);
    const md = "```mermaid\nzenuml\nA -> B.start() {\n  // " + note + "\n  C.scrollBy(delta)\n}\n```\n";
    fs.writeFileSync(file, md);
    const result = spawnSync(process.execPath, [checker, file], { encoding: "utf8" });
    assert.equal(result.status, separator === " " ? 1 : 0, result.stderr);
    if (separator === " ") assert.match(result.stderr, /px \/ \d+px: .*scrollDownToIme/);
    assert.equal(fs.readFileSync(file, "utf8"), md);
  }
});
