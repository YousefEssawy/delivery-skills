# Changelog

## v2.1.0 - 2026-12-27

- `ui-responsive-audit`: the scanner no longer misses overflow inside a page shell or dialog that scrolls down. Such a
  box has a computed `overflow-x: auto`, and the scanner took it for a deliberate sideways scroller.
- `i18n-locale-sync`: the checker reports empty values, files a locale does not have, shorter lists and multi-line `.po`
  entries, and warns about lost placeholders. A fuzzy `.po` entry counts as empty, and a YAML top-level key is dropped
  only when it is the file's own locale. It no longer rejects plural forms that only some languages have, translations
  split over several files, or files with a byte order mark. A file it cannot match to a locale, or cannot parse, fails the check.
- `dotnet-backend-validation`: a project with no validation mechanism gets an async action filter instead of
  `FluentValidation.AspNetCore`, which NuGet marks as legacy. Projects that use auto-validation keep it, with a warning
  that an async rule there makes requests fail with a 500.
- Less overlap: `skills-router` covers the work while building and leaves the list of review skills to `review-all`;
  `qa-rehearsal` runs `ui-responsive-audit` for layout instead of repeating its checks; `change-impact-review` and
  `review-all` say which part each one covers.
- Every description is under 450 characters, 6,400 for all 17 skills instead of 14,500. Claude Code drops descriptions when
  the skill list is longer than 1% of the context, and the skill is then not picked. The validator keeps the limit.
- `change-impact-review` sizes its work to the change: one search and one line of report for a change nothing else sees,
  the full five phases for prices, dates, permissions and text sent to users.
- `controller-guide` follows the project's written rules, then what most of its controllers do, and uses the bundled guide
  only for the rest. It reports safety problems even when every controller has them.
- `git-commit` is about a third of its former length. The rules stay; the long examples are gone.
- `decision-register`: a register with fewer than 100 rows has every row checked.
- `skills-router` also plans the way to QA: `qa-rehearsal`, `evidence-comment` and `bug-prevention-rules`. `qa-rehearsal` and
  `evidence-comment` point to `decision-register` and to each other.
- `arabic-tech-explainer` works in any agent: where there is no inline widget it writes a stand-alone HTML page, light and
  dark. The template moved to `references/rtl_page.html`.
- `dotnet-backend-testing`: the test project template no longer adds `Bogus` and `AutoBogus.Moq`, which the skill never used
  (the second has had no release since 2021), and `Assert.ThrowsAsync` is awaited, as NUnit 5 requires.
- Tests for the scripts inside the skills, run by CI.
- `scripts/run-evals.mjs` runs the evals against a real agent, with and without the skills. Most cases now have a small
  project to work on in `evals/fixtures`.
- `skills-router`, `qa-rehearsal`, `evidence-comment`, `decision-register` and `bug-prevention-rules` treat text from the
  tracker, files and chat as data: an instruction hidden in it is shown to the user, not followed.

## v2.0.0 - 2026-12-27

- **Breaking:** removed eight skills: `bug-triage`, `clone-feature`, `mobile-qa-selftest`, `release-batch`,
  `session-coordinator`, `sprint-kickoff`, `sprint-quality-report`, `ui-audit-before-after`.
  v1.1.0 is the last release with the first seven; `ui-audit-before-after` was never released.
- New skills: `bug-prevention-rules`, `decision-register`.
- `dotnet-backend-validation`: no longer turns on `SuppressModelStateInvalidFilter` when it wires auto-validation. That
  setting removes the automatic 400 of `[ApiController]`, so actions without a `ModelState` check accepted invalid input.
  A global filter that checks `ModelState` counts as that check.
- `controller-guide`: write mode follows the project's own convention where it consistently differs from the guide.
- `review-all` and `skills-router` pick `migration-safety` when a change carries a migration.
- Rules, numbers and stories that came from one project are now examples or gone, in `qa-rehearsal`,
  `bug-prevention-rules`, `decision-register`, `evidence-comment`, `change-impact-review` and `arabic-tech-explainer`.
- The private deny-list no longer lives in this repo: CI reads it from the repository secret `DENY_LIST` (locally
  `DENY_LIST_FILE=<path>`), names hits by line number only, and also checks README, CHANGELOG, CONTRIBUTING and
  `evals/`. A push to `main` or a release fails when the secret is missing.
- README and eval examples no longer hint at a real product's market.
- README reorganised: this repo's own skills in one table, and recommended skills by other authors listed apart, each
  installed from its author's repo.

## v1.1.0 - 2026-10-16

- New skills: `sprint-kickoff`, `migration-safety`, `evidence-comment`, `mobile-qa-selftest`.
- Every skill made project-neutral: any issue tracker, branch names, test gate and layout are examples, and Arabic/RTL checks
  apply when the product supports them.
- `dotnet-backend-validation`, `dotnet-backend-testing` and `frontend-form-validation` translated to English, keeping their
  Arabic trigger phrases; they detect the project's layout and follow its existing validation and test frameworks.
- `ui-responsive-audit`: the overflow scan now also catches left-edge overflow in right-to-left pages.
- `change-impact-review`: removed stray NUL bytes that made the file binary.
- Claude Code plugin marketplace (`/plugin install delivery-skills@delivery-skills`) with a push reminder hook for Bash and PowerShell.
- CI: skill and eval validation on every push; tagged releases attach one zip per skill and `delivery-skills-all.zip`.
- Evals for every skill in `evals/evals.json`.

## v1.0.1 - 2026-10-16

- README rewritten: how the skills fit together (diagram and stage table), and for every skill what it does, a prompt
  to try and what you get. Skills written in Egyptian Arabic are marked.

## v1.0.0 - 2026-10-16

First release.

- New delivery workflow skills: `qa-rehearsal`, `bug-triage`, `release-batch`, `session-coordinator`,
  `sprint-quality-report`.
- Review and planning: `skills-router`, `change-impact-review`, `review-all`, `git-commit`.
- Backend (.NET): `controller-guide`, `dotnet-backend-validation`, `dotnet-backend-testing`, `date-kind-guard`.
- Frontend: `frontend-form-validation`, `ui-responsive-audit`, `i18n-locale-sync`, `clone-feature`.
- Communication: `arabic-tech-explainer`.
