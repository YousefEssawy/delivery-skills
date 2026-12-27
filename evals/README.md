# Evals

`evals.json` holds behaviour checks for every skill in `skills/`:

- `should_trigger` / `should_not_trigger`: prompts that should and should not make the agent load the skill.
- `cases`: a prompt, an optional `fixture` (a folder in `fixtures/` that becomes the agent's project) and the expectations,
  one claim each.

## Running them

You need Claude Code, signed in (on Windows, the native install). The runs use your own account, so start with one skill. A run of every case, three times,
costs tens of dollars at API prices:

```bash
node scripts/run-evals.mjs cases --tag git-commit --model sonnet --runs 1   # one skill
node scripts/run-evals.mjs cases --model sonnet --runs 3 -j 6     # every case
node scripts/run-evals.mjs triggers --model sonnet --runs 1 -j 6  # does each prompt load the right skill
```

`cases` runs each case with the skills and without them, so you see what a skill adds. The runner uses
`claude plugin eval`: each run starts in a clean home, without your personal instructions, settings or other plugins. The
agent can read and write files in its own copy of the fixture and has no shell, browser or network, so a case shows what
the agent decides and writes, not that a command works.

A judge model marks each expectation, and runs differ from one to the next. Read the answers before you trust a
difference of one run. A case that passed before a change and fails after it is a regression.

`node scripts/validate-evals.mjs` checks that every skill has a case and that every case is complete. CI runs it; CI does
not run the evals themselves.
