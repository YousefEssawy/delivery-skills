---
name: change-impact-review
description: >-
  Find every place a change affects, before and after making it. Use for ANY edit, rename, replacement, move or
  removal of existing code, text or values, quick fixes included, and above all for dates, prices, names, emails
  and permissions. Searches for the old value first; what it finds sets the depth, from one line to a full
  cross-layer audit. Also "عدّل", "غيّر", "امسح", "استبدل", "صلّح", "انقل".
---

# Change Impact Review — Skill

> **Golden rule:** every change to code or to a value must be followed by a **full review of every
> place it affects** — even when the link is not obvious or not direct.

## Size the change first

Every change starts with the search of Phase 1. **What the search finds sets the size, not the user's words:** "a quick
fix" to a price is high-risk, and a long request to reword one comment is small.

| Size | How to tell | What to do |
|---|---|---|
| **Small** | Nothing outside the file uses or repeats it: a comment, a typo in one place, formatting, the inside of a private function | Search, edit, search again. Report in **one line**: what changed, and that nothing else uses it |
| **Normal** | Other files use or repeat it: a shared function, a label, a component, a setting | Phases 1, 3 and 4, and in Phase 2 only the layers that the hits and the project's structure point to. Report the files changed and the final search |
| **High-risk** | Anything in the [high-risk list](#high-risk-change-categories-extra-care-required), or a value that reaches users outside the app (email, SMS, PDF, a public page) | All 5 phases, every layer, the full report |

The high-risk list always wins: a price or a permission check inside a private function is high-risk, not small. When
unsure between two sizes, take the larger one. If a small change turns up a surprise, move up a size.

## The 5 phases

### Phase 1 — Pre-Change Discovery (Search-First)

Before touching a single line:

1. **Identify the change scope.** Ask: what's the OLD value? What's the NEW value? What field/file/string/component/route/ID is affected?
2. **Run a full-codebase search for the OLD value** in every form:
   - Exact match
   - All casing variants (camelCase, snake_case, kebab-case, UPPER_CASE, PascalCase)
   - All supported languages (ar, en, fr, etc.) in i18n files
   - Both in code and in seed/migration/fixture files
3. **List every hit** with file path + line number before deciding the change plan.

```bash
# Reference search commands
grep -ri "<OLD_VALUE>" . --exclude-dir=node_modules --exclude-dir=.git
grep -ri "<OLD_VALUE_camelCase>" .
grep -ri "<OLD_VALUE_kebab-case>" .
# For dates, check multiple formats:
# (include the formats of every language the product uses, e.g. Arabic "15 مارس 2030")
grep -rE "(2030-03-15|15/03/2030|March 15, 2030|15 مارس 2030)" .
```

### Phase 2 — Cross-Layer Audit

For a high-risk change, walk through EVERY layer below and confirm the value is/isn't present. Do not skip layers because "I'm sure it's not there":

| Layer | What to check |
|---|---|
| **Database** | Seed files, migrations, fixtures, default values, lookup/enum tables, stored procedures, views |
| **Backend** | Controllers, services, DTOs, validators, business rules, response messages, error strings |
| **Frontend** | Components, pages, constants files, route configs, hardcoded JSX strings, alt texts, aria-labels |
| **Email Templates** | HTML, MJML, Markdown, plain text — EVERY broadcast template AND every transactional template |
| **SMS / Push / WhatsApp** | Notification templates, push payloads, WhatsApp Business templates, in-app banners |
| **Document Generators** | PDF templates, Word templates, Excel exports, invoice generators, certificate generators |
| **Documentation** | README, User Manual, System Overview, API docs |
| **Marketing** | Landing pages, blog posts, social media drafts, meta tags, OG images, schema.org JSON-LD |
| **i18n** | EVERY locale file in EVERY supported language |
| **Config / Env** | CI/CD secrets and variables (e.g. GitHub Actions secrets, GitLab CI variables), env files, deployment manifests, feature flag configs |
| **Tests** | Unit, integration, e2e — snapshots and fixtures included |

### Phase 3 — Source of Truth Check

For every value the change touches:

- Is there a **single source of truth**? (Preferred: database row, or a `constants.ts`, or a config service.)
- If duplicates exist:
  - **Best case:** refactor so the duplicates read from the SOT dynamically.
  - **Acceptable fallback (time-constrained):** update ALL copies to match, AND log explicit tech debt with an issue in the project's tracker (GitHub Issues, Jira, Linear...) + comment-banner above each copy: `// DUPLICATED VALUE — see issue #N`.
  - **Forbidden:** updating one copy and leaving the others stale "because nobody will notice."

### Phase 4 — Verification Pass (Before You Say "Done")

Run a hard verification before declaring the change complete:

```bash
# 1. No residue of the old value (allow only changelog/history files)
grep -ri "<OLD_VALUE>" . --exclude-dir=node_modules --exclude-dir=.git --exclude="CHANGELOG*"
# Expected: 0 results

# 2. New value count matches expectation
grep -rci "<NEW_VALUE>" . --exclude-dir=node_modules --exclude-dir=.git
# Expected: matches the count from Phase 2 audit

# 3. Visual smoke test on every user-facing surface that touches the value
#    - Render at least one email template with the new value
#    - Open at least one affected page in dev mode
#    - Generate at least one PDF/Excel sample
```

If a staging or test environment is available: deploy and smoke-test there before production.

### Phase 5 — Report Back

End with a report in chat. A small change gets one line and a normal one a short list. A high-risk change gets this:

```
Change Impact Report
====================
Change:           <OLD>  ->  <NEW>
Files modified:   <count>
  - path/to/file1 (line N)
  - path/to/file2 (line N)

Audited but unaffected (proof of due diligence):
  - email templates: <list>
  - DB seeds: <list>
  - i18n files: <list>

Tech debt discovered:
  - <duplicate value pattern> -- opened issue #N

Needs human review:
  - <ambiguous area> -- see <file:line>

Verification:
  - grep "<OLD>" -> 0 hits
  - grep "<NEW>" -> N hits (matches plan)
  - Smoke-tested: <surface 1>, <surface 2>
```

## High-Risk Change Categories (Extra Care Required)

When ANY of these appears in the change, treat as P0 and double-check everything:

- **Dates / times / timezones** of public events, deadlines, launches
- **Prices, fees, discount codes, taxes, currencies**
- **Event titles, product names, brand names, person names**
- **Email subject lines, sender names, sender addresses**
- **URLs, redirect targets, deep links, tracking parameters**
- **Database IDs, foreign keys, primary key types, enum values**
- **Authentication scopes, permissions, role names**
- **Public API endpoint paths or response shapes**

## Anti-Patterns (Forbidden)

- "I'll just fix this one file" — without a scan
- Assuming "the email reads from the database" — without verifying the template source
- Copy-pasting a date/price/title in multiple places "for speed"
- Closing the task without Phase 4 verification
- Relying solely on IDE find-and-replace without grepping casing variants and translations
- Ending without the report that fits the size ("the diff speaks for itself" — no, it doesn't)
- Printing the full report for a one-line change: nobody reads the next one

## Integration with Other Skills

Use these when they are installed (check the available-skills list; never guess a name):

- `review-all`, for the full review of a finished story. It checks the whole diff with every review skill that fits; this skill
  covers one change, starting **before** the edit. When `review-all` calls it after the work, phases 4 and 5 are enough if
  phases 1 to 3 already ran.
- `code-review`, for correctness bugs in the diff. Change Impact Review is a precondition for opening a PR.
- A tech-debt skill, when duplicates are found that can't be deduped now.
- A deploy-checklist skill, before any production deploy that touches user-facing values.
- `i18n-locale-sync`, when the change touches translation files.

## Why it exists

A date hardcoded in three places and updated in only one goes out wrong to every client on the mailing list. The cost is
trust, not code, so the search comes before the edit even when the change looks like one line.
