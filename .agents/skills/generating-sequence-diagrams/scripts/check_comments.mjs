// Measure the original SVG before the exporter widens its viewBox.
import fs from "node:fs";
import { createRequire } from "node:module";

const exporter = new URL("../../exporting-markdown-diagrams/scripts/", import.meta.url);
const require = createRequire(new URL("package.json", exporter));
const md = fs.readFileSync(process.argv[2], "utf8");
if (/^```mermaid\r?\nsequenceDiagram\s/m.test(md)) process.exit(0);
const code = md.match(/^```mermaid\r?\nzenuml\r?\n([\s\S]*?)^```/m)?.[1];
if (!code) throw new Error("Expected a Mermaid ZenUML fence");
if (!/^\s*\/\//m.test(code)) process.exit(0);

let browser;
try {
  const { BROWSER_LAUNCH_OPTIONS } = await import(new URL("lib/browser-config.js", exporter));
  const puppeteer = require("puppeteer");
  browser = await puppeteer.launch(BROWSER_LAUNCH_OPTIONS);
  const page = await browser.newPage();
  await page.setOfflineMode(true);
  // ZenUML reads localStorage, which is unavailable on about:blank.
  await page.goto(new URL("package.json", exporter).href);
  await page.addScriptTag({ path: require.resolve("@zenuml/core") });
  const issues = await page.evaluate((code, css) => {
    const result = window.zenuml.renderToSvg(code);
    if (!result.width) throw new Error("No ZenUML diagram rendered");
    document.body.replaceChildren();
    const style = document.createElement("style");
    style.textContent = css;
    document.head.append(style);
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("width", result.width);
    svg.setAttribute("height", result.height);
    svg.innerHTML = result.innerSvg;
    document.body.append(svg);
    const edge = svg.getBoundingClientRect().right - 1;
    const issues = [];
    for (const line of svg.querySelectorAll("text.comment-text > tspan")) {
      const box = line.getBoundingClientRect();
      const halo = parseFloat(getComputedStyle(line).strokeWidth) / 2;
      if (box.right + halo > edge) {
        issues.push(`${Math.ceil(box.width)}px / ${Math.floor(edge - box.left - halo)}px: ${line.textContent}`);
      }
    }
    return issues;
  }, code, md.match(/<style>([\s\S]*?)<\/style>/)?.[1] ?? "");
  if (issues.length) {
    console.error("Comment width / available width:\n" + issues.join("\n"));
    process.exitCode = 1;
  }
} catch (error) {
  console.error("Comment check unavailable:", error.message);
  process.exitCode = 2;
} finally {
  await browser?.close();
}
