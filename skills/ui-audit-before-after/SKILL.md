---
name: ui-audit-before-after
description: |
  Audit a web front end at phone and tablet widths, in every language and theme, measuring in code (not by eye):
  touch targets (40 px on coarse pointers, 24 px with a mouse), page and card overflow, clipped text, overlapping or
  off-screen controls, right-to-left order. Then fix the findings test-first, re-measure on the test environment,
  and publish one before/after HTML report with numbered findings, 2x cropped before and after screenshots, a
  status per finding and a working filter. Use when the user says "audit the UI on mobile", "check the phone
  layout", "before and after report", "fix the mobile problems", "اعمل كشف للموبايل", "مشاكل الفرونت على
  الموبايل", "تقرير قبل وبعد", "حل كل المشاكل اللي في الشيت".
---

# ui-audit-before-after

A screen that looks fine on a desktop often breaks at 360 px, in the second language or in dark mode. Measuring in
code finds those breaks reliably. The before/after report shows the user and the team exactly what changed. On the
first real run, 50 findings ended as 47 fixed, 3 by design and 0 still present, all shipped within one day.

## 1. Set up

- **Where to run.** Use the project's own browser setup: Playwright against a local dev server, or the test
  environment with a signed-in storage state that the user created. Never type credentials. Run one browser process
  at a time when the machine is shared.
- **Pages.** List every route, the details pages with a real record, and every dialog that opens from a row.
- **The matrix.** Widths 360, 375, 390, 414 and 768, plus 1440 for desktop regressions. Every language the product
  ships, in light and dark.

## 2. Measure, in code

For each page at each matrix point, record:

- **Touch targets.** The `getBoundingClientRect` of every button, link and input. The minimum is 40 px on coarse
  pointers (check with `matchMedia('(pointer: coarse)')` or by emulating touch) and 24 px with a mouse. Report the
  measured size, not "too small".
- **Overflow.** `document.documentElement.scrollWidth > clientWidth` for the page, and the same check for each card and
  table container. Report the element and the overflow in px.
- **Clipped or overlapping elements.** Text whose `scrollWidth` exceeds its box, buttons whose rectangles intersect,
  and controls outside the viewport.
- **Right-to-left.** For mixed Arabic and Latin text and for dates, record the painted order: read characters with
  `Range.getClientRects()` and sort them by x. A handle, an email or «م/ص» on the wrong side is a finding.

Save the raw measurements as JSON. Take a 2x device-scale screenshot of each finding, cropped to the element with
some context.

## 3. Report the findings and decide

Number the findings and give each one a page, width, language, theme, severity, measurement and screenshot. Where a fix
has real design options (for example, scrolling a table, switching it to cards, or wrapping it), build a small
options mockup with screenshots, using relative units, and let the user choose before building.

## 4. Fix

Fix in small batches, test-first, one PR per batch, each with one review sized by risk. The patterns that worked:

- **Touch targets.** Use a `pointer-coarse:` variant (or `@media (pointer: coarse)`) for 40 px, so desktop density
  stays the same. A utility such as `tap-area` enlarges the hit area without changing the visual size.
- **Row actions.** Keep all of a row's actions in one row: text buttons wider, icon buttons narrower, all in `rem`.
  Name the shapes by the button mix (`row-actions-3i1t`).
- **Tables on phones.** Switch a table to cards by a container query on the table's container, not by the screen
  width, so it also follows side panels.
- **Units.** Use relative units (`rem`, `%`, container units), not `px`.
- **Direction.** Dates come from one formatter, wrapped in a right-to-left isolate for Arabic and never a left-to-right
  one. Text a person typed gets a direction attribute.

Each batch adds e2e tests that assert the measurement: the size, no overflow, and the painted order.

## 5. Re-measure and publish

After the fixes are merged and promoted, run the same measurements on the test environment. Give each finding one
status:

| Status | Meaning |
|---|---|
| FIXED | the measurement now passes |
| FIXED by design | the product owner or user chose the current behaviour |
| changed by design | the fix took a different form, which is explained |
| STILL PRESENT | open, with the reason |

Build one self-contained HTML report:

- a summary line of counts by status;
- a filter by status, page, width and severity;
- one card per finding, with its number, page, matrix point, measurement before and after, and the before and after
  2x cropped screenshots side by side;
- new findings discovered during the work, marked as new.

Open the report and click every filter before handing it over: a filter that does nothing, or blurry screenshots,
make the report useless. Keep the report under about 15 MB. Embed images as compressed data URIs.

## 6. Hand over

Report the counts by status, the PRs, and the report path. List any finding left open with its reason, and the rules
the audit produced for the project's bug-prevention file (see the `bug-prevention-rules` skill).
