---
name: arabic-tech-explainer
description: >-
  Explain English technical content in Arabic (Egyptian by default) with the technical terms kept in English, as
  a right-to-left page where mixed text never scrambles. Use when the user asks for an explanation in Arabic
  ("explain this in arabic", "اشرح ده بالعربي") or says an Arabic answer came out scrambled or unclear ("rtl
  arabic with english"), and for follow-ups. Renders a widget or an HTML file, not chat text.
---

# Arabic Technical Explainer

Explain English technical content for an Arabic-speaking engineer who wants the **explanation** in Arabic (Egyptian Arabic by default) but the **technical terms** kept in English. The hard part is not translation — it's typography. Mixed Arabic (RTL) and English/numbers/code (LTR) scrambles badly in normal chat markdown: term order flips, numbers jump to the wrong side of a sentence, tables and formulas break. This skill solves that by rendering an RTL page where every Latin-script run is bidi-isolated.

## Why a page and not chat prose

Plain markdown in the chat is the thing that breaks. When you write Egyptian Arabic with inline English like "الـ AUC طلع 0.7029"، the browser's bidirectional algorithm frequently reorders the English token and the number relative to the surrounding Arabic, so the reader sees them in the wrong place. Readers hit exactly this and complain that the answer is unreadable — that is the core reason this skill exists. Do **not** answer these requests in chat prose.

## Where to render it

Use the first one that this app has:

1. **An inline widget tool** (in the Claude apps, `visualize:show_widget`; if it has a `visualize:read_me`, call that first with `modules: ["mockup"]`, once per session, without narrating it). Pass the part of `references/rtl_page.html` between `WIDGET STARTS` and `WIDGET ENDS`, with a descriptive snake_case title and, where the tool takes them, 1 to 3 short loading messages in the same Arabic variety (neutral ones when the content is sensitive).
2. **An HTML file** — any agent that can write files (Claude Code in a terminal, Gemini CLI, Cursor, Codex and so on). Copy the whole of `references/rtl_page.html`, replace the content, and save it as `<topic>-ar.html` where the user asked, else in the output or temporary folder. If writing there is refused, save it in the current folder and tell the user, so that they do not commit it by mistake. Open it for the user if you can, and give the full path.
3. **Neither:** chat prose, as in [Fallback](#fallback-when-nothing-can-be-rendered).

## The workflow

1. **Read the source carefully.** Understand the actual technical content — the argument, the numbers, the causal logic — before translating. A good explanation in this style is faithful to the reasoning, not a word-for-word translation. Preserve the author's honest hedges ("this is small but real", "not yet — confounded") rather than flattening them.

2. **Pick where to render** from the list above.

3. **Decide the dialect/term split.** Narration, connective tissue, and explanation go in **Egyptian Arabic** (عامية مصرية) by default, not Modern Standard Arabic — this is conversational explanation, not a formal report. If the user writes in another dialect (Gulf, Levantine, Maghrebi...) or asks for Modern Standard Arabic, use that instead; the typography rules below are the same for every variety. Technical terms, library names, metric names, math symbols, numbers, code, and file names stay in **English**, exactly as written in the source. Never translate a technical term into Arabic (don't turn "embeddings" into "تضمينات"). When introducing an English term inside Arabic prose, prefix it with the Arabic article "الـ" where it reads naturally: "الـ embeddings", "الـ AUC".

4. **Render the page** following the structure and styling rules below.

5. **After the page, add a short prose follow-up in chat** (this part can be normal chat text): a one or two line takeaway, and — when you have something substantive — your own honest technical commentary on the content (caveats, things the source glossed over, what you'd check). Question the source where it deserves it; do not only transcribe it. Keep this brief; the page carries the explanation.

## Page structure

Wrap everything in a single RTL container and use these building blocks as the content needs them (not every section every time):

- **Lead line** — one sentence framing what this chunk is about, in the chosen Arabic variety.
- **Section headings** (`<h3>`) — short, in the chosen Arabic variety, numbered with Arabic-Indic or Western numerals as fits.
- **Prose paragraphs** — the explanation. Arabic with isolated English terms.
- **Tables** — for comparisons, metric breakdowns, before/after. Right-aligned cells; numeric columns use the mono + isolated style.
- **Code / formula blocks** — LTR, left-aligned, monospace, isolated as a whole.
- **Callout boxes** — neutral (`.box`), success/positive (`.hi`), or warning/caution (`.warn`) for the source's caveats and "be careful about" notes.

Keep it scannable. This reader is an engineer skimming for the argument and the numbers — favor short paragraphs, tables over walls of text, and put the source's honest caveats in visually distinct callouts so they don't get lost.

## The non-negotiable typography rules

These are what make the output readable. Start from `references/rtl_page.html` every time rather than reinventing the styles; `references/rtl_rules.md` explains them and has extra blocks.

1. **Container is `dir="rtl"`** with `text-align:right`.
2. **Every Latin-script run is bidi-isolated.** Wrap inline English terms in `<bdi class="en">...</bdi>` and give `.en { unicode-bidi:isolate; }`. This is the single most important rule — it's what stops the scrambling. A bare English word sitting in Arabic prose without isolation is a bug.
3. **Numbers and metric values** that sit inside Arabic prose also get isolated — either inside a `<bdi>` or via the `.kv` (key-value) mono chip style. "AUC 0.7029" must not reorder.
4. **Code and formula blocks are `direction:ltr; text-align:left; unicode-bidi:isolate; white-space:pre`** so the math/code reads left-to-right with its own internal order intact, regardless of the RTL page.
5. **Table numeric cells** use a mono, centered, isolated class so columns of numbers line up and don't flip.
6. **Use CSS variables for all colors** (`var(--color-text-primary)`, `var(--color-background-secondary)`, etc.) and load an Arabic-friendly font (IBM Plex Sans Arabic) so the Arabic renders cleanly. Never hardcode hex colors in the content.
7. **Title** the page after the specific content (a widget title is snake_case, e.g. `granularity_confound_arabic_explainer`), so several explainers stay distinguishable.
8. **Wide tables** sit in a `.table-wrap`, so they scroll inside their own box on a phone.

## What good looks like

- Reads like a sharp colleague explaining the paper to you over coffee in their own Arabic, not like a stiff translation.
- Every English term is exactly the term from the source, sitting cleanly in its place — no scrambling, no reordering.
- The technical reasoning survives: conditions, limits and cause-and-effect claims are explained correctly, with the source's hedges intact.
- Tables and formulas are crisp and correctly oriented.
- The follow-up chat message adds genuine value (a caveat or check), not just "hope that helps".

## Fallback when nothing can be rendered

Answer in chat, but defend against scrambling: keep each English term or number at the start or the end of a sentence, or on its own line, put code and formulas in code blocks, and prefer short sentences with one English term each. Tell the user that mixed RTL/LTR text is fragile in chat. If the user wants a document to share, offer a Word or PDF file with the document direction set to RTL.

## Reference files

- `references/rtl_page.html` — the full page: styles, colours for light and dark, and one example of every block. Start from this every time.
- `references/rtl_rules.md` — why each style exists, and extra blocks (step strip, two columns).
