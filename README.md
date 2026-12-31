# delivery-skills

[![Release](https://img.shields.io/github/v/release/YousefEssawy/delivery-skills)](https://github.com/YousefEssawy/delivery-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**17 skills I wrote to help a coding agent finish a story the way QA expects it**: plan the checks before building, review
the real diff, test every acceptance criterion like QA before handing over, check migrations before release, and turn past
bugs into rules. No skill is tied to one product, and the ones for a specific stack say so.

Works with Claude Code, Codex, Cursor, OpenCode and every agent the [Skills CLI](https://github.com/vercel-labs/skills)
supports.

| Section | What you find there |
|---|---|
| [Quick start](#quick-start) | Install and update in one command each |
| [My skills](#my-skills) | The 17 skills in this repo |
| [Skills I recommend](#skills-i-recommend) | Good skills by other people, installed from their own repos |
| [Skill details](#skill-details) | What to type for each of my skills, and what you get back |
| [Do they help?](#do-they-help) | The same tasks with the skills and without them |
| [Maintaining this repo](#maintaining-this-repo) | Releases, evals and contributing |

---

## Quick start

You need [Node.js](https://nodejs.org) and Git.

```bash
# Install, for every project on this machine
npx skills add YousefEssawy/delivery-skills --global

# Get the latest version later
npx skills update --global
```

The installer asks which skills and which agents you want. An installed skill does not change until you run the update.

Then just work: the agent usually picks a skill up on its own when your request matches it. To be sure, start a story with
`skills-router`, or name the skill: "use qa-rehearsal on PROJ-123".

<details>
<summary>A skill is not picked up?</summary>

- Name it in your request. For example, "add a Save draft button" says nothing about translation, so `i18n-locale-sync` may
  not load; "add a Save draft button, use i18n-locale-sync" does it.
- Do you have many skills installed? Claude Code gives the whole list
  [1% of the model's context](https://code.claude.com/docs/en/skills.md) and drops the descriptions that do not fit, those of
  the skills you use least first. Remove the skills you do not use, or give the list more room in
  `~/.claude/settings.json`: `"skillListingBudgetFraction": 0.02`.

</details>

<details>
<summary>More ways to install</summary>

```bash
# See what is inside, without installing
npx skills add YousefEssawy/delivery-skills --list

# One skill
npx skills add YousefEssawy/delivery-skills --skill qa-rehearsal --global

# All of them, for one agent only
npx skills add YousefEssawy/delivery-skills --skill '*' --agent claude-code --global
```

**As a Claude Code plugin** (all skills plus a push reminder hook):

```text
/plugin marketplace add YousefEssawy/delivery-skills
/plugin install delivery-skills@delivery-skills
```

The hook shows a reminder to run the project's full test gate when the agent runs `git push` to `testing`, `staging`,
`production`, `main` or `master`. It never blocks the push and needs `node` on your `PATH`.

Pick one way: installing both the skills and the plugin shows every skill twice.

</details>

---

## My skills

Everything in this table lives in this repo, and I maintain it.

| When | Skill | What it does |
|---|---|---|
| **Plan** | [`skills-router`](#skills-router) | Picks the checks for this task and maps every acceptance criterion to a test |
| **Build** | [`change-impact-review`](#change-impact-review) | Finds every place an edit, rename or delete touches, before and after |
| Build, any stack | [`date-kind-guard`](#date-kind-guard) | Stops dates shifting by a day between time zones |
| Build, .NET | [`controller-guide`](#controller-guide) | Audits and writes Web API controllers in the project's own style |
| Build, .NET | [`dotnet-backend-validation`](#dotnet-backend-validation) | Adds validators and finds requests with no validation |
| Build, .NET | [`dotnet-backend-testing`](#dotnet-backend-testing) | Writes unit tests and finds code with none |
| Build, frontend | [`frontend-form-validation`](#frontend-form-validation) | Audits Angular and React forms, and compares them with a .NET backend |
| Build, frontend | [`ui-responsive-audit`](#ui-responsive-audit) | Checks sizes, directions and themes in a real browser |
| Build, frontend | [`i18n-locale-sync`](#i18n-locale-sync) | Keeps every translation file complete |
| **Review** | [`review-all`](#review-all) | Runs the right reviews on the real diff and merges the findings |
| Review | [`git-commit`](#git-commit) | Writes a clean commit message and waits for your approval |
| **Before QA** | [`qa-rehearsal`](#qa-rehearsal) | Tries every criterion live, the way QA will |
| **Release** | [`migration-safety`](#migration-safety) | Stops an unapproved data change |
| Release | [`evidence-comment`](#evidence-comment) | Writes the comment that hands the story to QA |
| **Look back** | [`bug-prevention-rules`](#bug-prevention-rules) | Turns past bugs into rules that stop them |
| **Any time** | [`decision-register`](#decision-register) | Keeps every decision in one place, so nobody asks twice |
| Any time | [`arabic-tech-explainer`](#arabic-tech-explainer) | Explains English technical text in Arabic that reads cleanly |

```mermaid
flowchart LR
    A[Story starts] --> B[skills-router]
    B --> C[Build]
    C -->|editing existing code| D[change-impact-review]
    C --> E[review-all]
    E -. data-changing migration .-> M[migration-safety]
    E --> F[qa-rehearsal]
    F --> EV[evidence-comment]
    EV --> H[QA tests]
    H -->|past bugs| P[bug-prevention-rules]
```

---

## Skills I recommend

I did not write these. I recommend them because they are good and go well with mine. They are **not copied here**: each one
installs from its author's repo, so the credit stays with the author and you get their updates.

**For any agent**

| Skill | Author | Why | Install |
|---|---|---|---|
| [`clean-code-guard`, `test-guard`, `docs-guard`](https://github.com/amElnagdy/guard-skills) | amElnagdy | Catch the mistakes agents make in code, tests and docs. **Start here:** `review-all` runs them when they are installed | `npx skills add amElnagdy/guard-skills --skill clean-code-guard test-guard docs-guard --global` |
| [`delegate-skills`](https://github.com/amElnagdy/delegate-skills) | amElnagdy | Hand a coding task to another agent CLI, then review its diff yourself | `npx skills add amElnagdy/delegate-skills --global` |
| [`design-hillclimb`](https://github.com/amElnagdy/design-hillclimb) | amElnagdy | Other models score screenshots of a screen, and your agent improves it in rounds | `npx skills add amElnagdy/design-hillclimb --global` |
| [`systematic-debugging`](https://github.com/obra/superpowers) | obra | Find the root cause of a bug before fixing it | `npx skills add obra/superpowers --skill systematic-debugging --global` |
| [`ui-ux-pro-max`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | nextlevelbuilder | Searchable styles, palettes, font pairings and UX guidelines for UI work (its scripts need Python 3) | `npx skills add nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max --global` |
| [`graphify`](https://github.com/Graphify-Labs/graphify) | Graphify-Labs | Turn a codebase into a knowledge graph you can ask questions | With [uv](https://docs.astral.sh/uv/): `uv tool install graphifyy`, then `graphify install` (sets up Claude Code; add `--platform <name>` for another agent) |

`npx skills update --global` updates these too, except `graphify`: run `uv tool upgrade graphifyy`, then `graphify install`.

**Claude Code plugins**

| Plugin | Author | Why | Install |
|---|---|---|---|
| [`ponytail`](https://github.com/DietrichGebert/ponytail) | DietrichGebert | Keeps the agent to the smallest change that works | `/plugin marketplace add DietrichGebert/ponytail`<br>`/plugin install ponytail@ponytail` |
| [`arabic-bidi`](https://github.com/amElnagdy/claude-arabic-bidi) | amElnagdy | Makes mixed Arabic and English messages read right to left | `/plugin marketplace add amElnagdy/claude-arabic-bidi`<br>`/plugin install arabic-bidi@claude-arabic-bidi` |
| [`ux-ui-audit`](https://github.com/uxbyissa/ux-ui-audit) | uxbyissa | Measures contrast, tap targets and more on a live page, with Arabic and RTL checks | `/plugin marketplace add uxbyissa/ux-ui-audit`<br>`/plugin install ux-ui-audit@uxbyissa` |

Update these from `/plugin`.

---

## Skill details

### Delivery workflow

#### `qa-rehearsal`
Tests a finished story the way QA will. It reads each acceptance criterion literally, splits it into small claims
(every "or", every limit, every error key) and tries each one live on the test environment, including the edge cases QA
always tries: Arabic letter forms, a word typed from the middle, boundaries, paging, account states, two requests at once,
and the UI in a real browser in both directions and themes.

> **Try:** "Run a QA rehearsal on PROJ-123 before I move it to Ready To Test."
>
> **You get:** a table per story with every claim marked PASS, FAIL (with the smallest fix), NOT PRODUCIBLE (with the
> test that covers it) or AMBIGUOUS (with the question for the product owner), and correlation ids as evidence.
> Example claim: *"Search finds an item by a word typed from the middle of its name" → `q=lamp` → 10 results → PASS.*

#### `migration-safety`
Finds every database migration between the deployed branch and the tip and sorts each one into schema-only, can fail on
existing rows, or data-changing. For each data change it gives the table, the columns and a read-only COUNT per
environment, whether Down restores the data, what cannot be restored and the backup to take, then holds the release until
someone approves. Works with EF Core, Django, Rails, Flyway, Liquibase, Prisma, Laravel and raw SQL.

> **Try:** "Check the migrations between the deployed branch and this batch before we promote."
>
> **You get:** a table of every migration with its class, affected rows per environment, whether Down restores them and the
> backup step, plus a ready-to-send approval message for each data-changing one.

#### `evidence-comment`
Writes the comment that hands a story to QA: the build deployed, what changed per acceptance criterion, the live checks with
correlation ids, the tests by name, and a "decided behaviour and known limits" section citing the decisions, so QA does not
file them as bugs. It re-reads the story first, never comments on a Done story and shows you the text before posting.

> **Try:** "Write the evidence comment for PROJ-123 now that build 412 is on the test environment."
>
> **You get:** a ready-to-post comment in your tracker's format (Jira wiki markup or Markdown), waiting for your approval,
> with every check traceable to a correlation id or a test name.

#### `bug-prevention-rules`
Sorts every real bug of past sprints into root-cause classes and writes one checkable rule per class, with the bugs it
would have prevented and where it is enforced. Adds a glossary for the second language and a one-screen checklist before
QA. It extends the rules file a repo already has, and proposes `CLAUDE.md` lines without applying them.

> **Try:** "Turn last sprint's bugs into rules so they stop coming back."
>
> **You get:** the bug classes with their counts, the rules in the repo's docs by PR, the glossary conflicts and a proposal
> file for the lines that need your approval.

#### `decision-register`
Collects every product and technical decision from the tracker, files, specs and chat into one register, one row each with
its date, decider and source. Before merge, a separate agent checks at least 100 rows against their
sources, or every row when there are fewer.

> **Try:** "Collect all the decisions we made so we stop asking the product owner the same questions."
>
> **You get:** a register in the repo by PR, the contradictions with the ruling that wins, and a section saying what was
> read fully, what only partly, and how accurate the sample was.

### Review and planning

#### `skills-router`
Runs at the start of a story or bug and decides which skills apply, before any code is written. It changes no code.

> **Try:** "Start PROJ-124."
>
> **You get:** the skills to use while building, before committing and on the way to QA, and every acceptance criterion mapped
> to a named test.

#### `change-impact-review`
A before-and-after check for any edit, rename, delete or refactor. It searches the whole codebase first, and what it finds
sets the depth: one line for a change nothing else sees, up to every layer (database, backend, frontend, emails, PDFs,
translations, docs) for a price, a date or a permission.

> **Try:** "Rename the event date field everywhere."
>
> **You get:** every place the field appears, including copies hard-coded in emails or templates, changed together, with a
> final search proving nothing was missed.

#### `review-all`
A full review of the work just done: it reads the actual diff, picks the review skills that fit each kind of change, runs
them and merges the findings into one list.

> **Try:** "Review all before I commit."
>
> **You get:** one list of findings by severity, the skills that ran, and any that would have applied but are not installed.

#### `git-commit`
Writes a Conventional Commits message from the real diff (feat, fix, refactor...), proposes a split when the changes are
unrelated, and commits only after you approve. It never pushes.

> **Try:** "Commit this."
>
> **You get:** a ready message such as `fix(search): match a word typed from the middle of a stored word`, waiting for your yes.

### Backend (.NET)

#### `controller-guide`
Audits, writes or reviews ASP.NET Core Web API controllers (routes, binding sources, responses, layering) against the
project's own conventions. A bundled style guide fills in what the project does not settle.

> **Try:** "Audit my controllers."
>
> **You get:** a report per controller with each rule it breaks and the fix, safety problems first; or a new controller that
> looks like the ones you already have.

#### `dotnet-backend-validation`
Adds FluentValidation validators, or scans the backend for request models that have no validation. It detects the
project's layout (layered, clean architecture, vertical slices) and follows the validation mechanism already in use; a
project with none gets a small action filter that also runs async rules.

> **Try:** "Which requests have no validation?" or "Add a validator for CreateOrderRequest."
>
> **You get:** the list of unvalidated requests, or a validator wired into the project's existing pattern.

#### `dotnet-backend-testing`
Writes unit tests in the framework the project already has (NUnit with Moq when it has none), or scans for services, methods
and validators with no tests.

> **Try:** "Write tests for OrderService" or "What is missing test coverage?"
>
> **You get:** tests named `Method_Scenario_Expected` in Arrange / Act / Assert form, or a coverage gap list.

#### `date-kind-guard`
Works with any stack. Classifies a date or time field (calendar date, instant or wall-clock) and wires its storage, API, display and filters to
match, so a value never shifts by a day for users in another time zone.

> **Try:** "Add a check-in date to bookings."
>
> **You get:** the field's kind and the right handling on every layer, with the classic off-by-one-day traps avoided.

### Frontend

#### `frontend-form-validation`
Audits every form in an Angular or React app: which inputs are required, which validation each one has, what it is
missing, and where the frontend and a .NET backend disagree. Reports first, in your language, and applies fixes after your approval.

> **Try:** "Audit the forms against the backend validation."
>
> **You get:** a report ranked by severity, flagging fields checked only in the browser (a security gap), then the fixes in
> the project's own style.

#### `ui-responsive-audit`
Opens the UI in a real browser across phone, tablet and desktop sizes (short heights too), right-to-left and left-to-right,
light and dark, and checks in code that nothing overflows or breaks.

> **Try:** "Check the new dialog is responsive and works in Arabic."
>
> **You get:** a pass or fail per size, direction and theme, with the element that overflows and a screenshot.

#### `i18n-locale-sync`
Adds every new user-facing text to all locale files at once, checks every locale for missing keys, missing files, empty
values and lost placeholders, and finds strings hard-coded outside i18n.

> **Try:** "Add the labels for the new screen in English and Arabic."
>
> **You get:** the keys in every locale file, and a list of anything missing, empty or hard-coded.

### Communication

#### `arabic-tech-explainer`
Explains English technical material in Arabic (Egyptian by default, or the variety you write in) while keeping the English terms, numbers and code as they are,
rendered as a right-to-left page (an inline widget in the Claude apps, an HTML file in any other agent) so the mixed text
never scrambles.

> **Try:** "اشرح ده بالعربي" with a technical paragraph pasted.
>
> **You get:** a clean right-to-left explanation where every English term stays readable.

---

## Do they help?

I ran the same tasks with the skills and without them, on small example projects, and a second model judged the answers
against a list of expectations (Claude Sonnet for both, 27 December 2026).

| Skills | Runs per task | Expectations met with the skills | Without |
|---|---|---|---|
| `arabic-tech-explainer`, `dotnet-backend-validation`, `evidence-comment`, `migration-safety`, `skills-router` | 3 | 132 of 132 | 86 of 132 |
| The other 12 | 1 | 72 of 77 | 67 of 77 |

What made the difference: in all three runs without the skills, the agent did not hold a data-changing migration for approval,
did not map the acceptance criteria to named tests, and put an async rule where it fails with a 500.

Read the numbers with care:

- The five skills with three runs are the ones where an earlier run showed a difference. A few `skills-router` expectations
  ask for a skill by its name, which nobody can meet without the skills.
- For the other 12, a strong model did most of the work alone on these small, clean projects.
- The agent had no shell and no browser, so this measures what it decides and writes, not a live run.

You can [run them yourself](#evals).

---

## Maintaining this repo

### Updating and releases

`npx skills add` and `npx skills update` install the latest `production`, so `production` stays releasable: a change reaches it only
through a PR with green CI. In Claude Code, update the plugin from `/plugin`. Every change is listed in
[CHANGELOG.md](CHANGELOG.md), and releases are tagged `vMAJOR.MINOR.PATCH`.

Every push and pull request runs `node scripts/validate-skills.mjs` and `node scripts/validate-evals.mjs` (Node 20+), and
the tests of the scripts that ship inside the skills: `python -m unittest discover -s tests` (Python 3 with PyYAML) and
`node --test tests/*.test.mjs` (needs Chrome or Edge; set `CHROME_PATH` if it is not found). Pushing
a tag such as `v1.1.0` validates, packages the skills (`node scripts/package-skills.mjs`) and attaches the zips to the
GitHub release, for installing by hand: one per skill plus `delivery-skills-all.zip`.

### Evals

[`evals/evals.json`](evals/evals.json) holds behaviour checks for every skill: prompts that should and should not trigger
it, and cases with the expectations a judge model checks. Run a skill's cases after changing it:

```bash
node scripts/run-evals.mjs cases --tag git-commit --model sonnet --runs 1
```

This needs Claude Code and uses **your own account**: every case three times costs tens of dollars at API prices, so start
with one skill. CI does not run them. See [evals/README.md](evals/README.md).

### Contributing

- Only skills written for this repo go under `skills/`. Recommend someone else's skill with a link in
  [Skills I recommend](#skills-i-recommend); never copy it here.
- One folder per skill under `skills/`, with a `SKILL.md` whose front matter has `name` and `description`. The description is
  450 characters at most, or CI fails: say when to use the skill first.
- Keep project names, people, hosts and credentials out of every skill.
- Every skill must work on any project: no project, company, person or host names. CI checks `skills/`, `evals/`,
  README and CHANGELOG against a private deny-list kept outside this repo (the repository secret
  `DENY_LIST`, one term per line; locally `DENY_LIST_FILE=<path> node scripts/validate-skills.mjs`).
- Add or update the skill's cases in `evals/evals.json`.
- Add a `## vX.Y.Z` section to CHANGELOG.md, bump `.claude-plugin/plugin.json`, then tag `vX.Y.Z`.

## License

[MIT](LICENSE)
