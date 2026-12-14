<div class="probe mermaid-test">

```mermaid
sequenceDiagram
App->>Store: Issue
Store->>Cache: Lookup
App->>Store: Audit
App->>Store: Save
Store->>Cache: Lookup
```

<div class="seq-controls">
<input type="checkbox" id="seq-g-m" class="grp-g" aria-label="G 그룹 펼침" checked>
<label for="seq-g-m" class="seg-toggle g-s1" aria-label="G 첫 구간 전환"></label>
<label for="seq-g-m" class="seg-toggle g-s2" aria-label="G 두 번째 구간 전환"></label>
</div>

<details class="seq-preview-style">
<summary>이 문서에 적용되지 못한 &lt;style&gt; 코드 (<a href="https://github.github.com/gfm/#disallowed-raw-html-extension-">관련 GFM 공식 문서</a>)</summary>

<style>
@supports selector(:has(*)) {
@scope (.probe.mermaid-test:has(.mermaid>svg[aria-roledescription="sequence"])) {
:scope { position: relative; overflow: auto; --g-closed: 0; }
:scope:has(#seq-g-m:not(:checked)) { --g-closed: 1; }
:scope .mermaid-wrapper, :scope .mermaid-content, :scope pre:has(.mermaid), :scope .seq-controls { display: contents !important; }
:scope .mermaid-zoom-controls, :scope .mermaid-resize-handle, :scope details.seq-preview-style { display: none !important; }
:scope .mermaid { margin: 0 !important; border: 0 !important; padding: 0 !important; max-width: none !important; }
:scope .mermaid>svg { display: block; max-width: none !important; }
:scope svg text, :scope svg tspan { user-select: text !important; pointer-events: auto !important; }
:scope input.grp-g { position: fixed; top: 0; left: 0; width: 0; height: 0; opacity: 0; pointer-events: none; margin: 0; }
:scope label.seg-toggle { position: absolute; z-index: 2; cursor: pointer; width: 20px; height: 22px; display: block; color: inherit; }
:scope label.seg-toggle::before { content: ""; position: absolute; left: 6px; top: 6px; border: solid currentColor; border-width: 2px 2px 0 0; width: 7px; height: 7px; transform: rotate(45deg); }
:scope:has(#seq-g-m:checked) label.seg-toggle::before { transform: rotate(135deg); }
:scope label.g-s1 { left: 10px; top: 22%; }
:scope label.g-s2 { left: 10px; top: calc(58% - var(--g-closed) * 12%); }
:scope:has(#seq-g-m:not(:checked)) :is(
  .messageText:nth-of-type(2), .messageText:nth-of-type(2) + [data-et="message"],
  .messageText:nth-of-type(5), .messageText:nth-of-type(5) + [data-et="message"]
) { display: none; }
:scope :is(
  .messageText:nth-of-type(3), .messageText:nth-of-type(3) + [data-et="message"],
  .messageText:nth-of-type(4), .messageText:nth-of-type(4) + [data-et="message"]
) { translate: 0 calc(var(--g-closed) * -52px); }
:scope svg>g:has(.actor-bottom) { translate: 0 calc(var(--g-closed) * -104px); }
:scope:has(#seq-g-m:not(:checked)) svg>g:has(.actor[name="Cache"]) { display: none; }
}
}
</style>

</details>
</div>
