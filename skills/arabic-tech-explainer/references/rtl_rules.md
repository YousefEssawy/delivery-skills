# RTL page rules and extra blocks

The template is [`rtl_page.html`](rtl_page.html). This file says why each part of it exists, and holds extra blocks.

## Rules recap (why each piece exists)

- `dir="rtl"` + `text-align:right` — the page flows the natural Arabic direction.
- `.en { unicode-bidi:isolate }` on every `<bdi>` — **this is the fix for scrambling.** Each English token becomes its own isolated bidi run, so the surrounding Arabic can't drag it out of place. If you see scrambling, you forgot an isolation wrapper.
- `.kv` chips — for metric values and parameter names inline in prose, both styled and isolated in one move.
- `.code` block — `direction:ltr` + `white-space:pre` + `isolate` so a formula like `(correct+1)/(answered+2)` keeps its left-to-right order on an RTL page.
- `td.num` — numeric table columns stay mono, centered, and isolated so they line up and don't flip.
- `.table-wrap` — a wide table scrolls inside its own box on a phone, not the page.
- CSS variables only for color (`--color-text-primary`, `--color-background-secondary`, `--color-background-success`, `--color-background-warning`, `--color-text-success`, `--color-text-warning`, `--color-border-tertiary`, `--border-radius-lg`, etc.) — never hardcode hex in the content, so it adapts to light/dark. The stand-alone page defines them in its `<head>`; a chat widget gets them from the host.
- IBM Plex Sans Arabic — clean Arabic glyphs; loaded from Google Fonts; without a connection the page falls back to `var(--font-sans)`.

## Optional extra building blocks

**Progress / step strip** (e.g. "passed 3 of 12 gates"):
```html
<style>
.prog{display:flex; gap:6px; margin:12px 0;}
.cell{flex:1; height:30px; border-radius:6px; display:flex; align-items:center; justify-content:center; font-family:var(--font-mono); font-size:12px; unicode-bidi:isolate;}
.done{background:var(--color-background-success); color:var(--color-text-success); font-weight:600;}
.todo{background:var(--color-background-secondary); color:var(--color-text-tertiary);}
</style>
<div class="prog">
<div class="cell done">1</div><div class="cell done">2</div><div class="cell todo">3</div>
</div>
```

**Two-column side-by-side** (e.g. contrasting two concepts):
```html
<style>
.two{display:flex; gap:10px; margin:12px 0; flex-wrap:wrap;}
.col{flex:1; min-width:200px; background:var(--color-background-secondary); border-radius:var(--border-radius-lg); padding:14px 16px;}
.col h4{margin:0 0 6px; font-size:14px; font-weight:600;}
</style>
<div class="two">
<div class="col"><h4>المفهوم الأول</h4><p>شرحه</p></div>
<div class="col"><h4>المفهوم التاني</h4><p>شرحه</p></div>
</div>
```
