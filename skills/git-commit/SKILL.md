---
name: git-commit
description: >-
  Write a Conventional Commits message from the actual diff, split unrelated changes, and commit only after the
  user approves. Use whenever the user wants to commit or wants a commit message: "commit this", "commit my
  changes", "write a commit message", "اعمل كومت", "كومت التغييرات", "اكتبلي رسالة كومت". Never pushes.
---

# Git Commit

Turn the current changes into a clean Conventional Commits message, show it, and commit **only after the user
approves**. A commit writes to the project's history in the user's name, so the last word is theirs every time.

## 1. Inspect (read-only)

Start with the map: `git status`, `git diff --staged --stat`, `git diff --stat`, `git log --oneline -5`. Then read the diff
itself (`git diff --staged`, `git diff`). With dozens of files, never read it in one go: group the files by concern and read
one group at a time (`git diff -- <paths>`). Read untracked files directly; they are not in the diff.

**The repo's own style wins.** If `git log` shows an established convention (scopes, casing, issue keys), follow it
over the defaults here.

## 2. Decide what goes in

- **Something is staged:** commit the staged set only, and say what is left out.
- **Nothing is staged:** propose which files go in, and stage them by name after approval. Never `git add -A` over
  unrelated changes: that is how debug edits get into history.
- **Mid-merge or mid-rebase:** say so and let the user decide.
- **No changes:** say so and stop.

## 3. Classify from the diff

Types: `feat`, `fix`, `refactor`, `perf`, `docs` (code comments included), `test`, `style` (formatting only), `build`
(dependencies and packaging too), `ci`, `chore` (upkeep that fits nowhere else), `revert`. Take the type from the
**diff**, not from the user's words: "small cleanup" that changes behaviour is a `fix` or a `feat`, and `refactor` means no
behaviour change at all. When one coherent change touches several areas, use its main purpose.

## 4. Split when it helps

Split when the diff mixes unrelated concerns, or is so large (dozens of files) that nobody could review it as one
commit. Do it without being asked:

- Group by feature or fix first, then by type, then by module. A refactor is its own
  commit, never mixed into a feature.
- Order: refactors and shared code, then features and fixes, then tests, then docs and chores.
- Each commit stands on its own, and builds and passes its tests where possible. Files that form one change stay together; 3 to 8 commits is usual for a big change.

## 5. Write the message

```
type(scope): short imperative subject

Why the change was needed, wrapped at about 72 columns.
- one bullet per related change

BREAKING CHANGE: what broke and how to migrate
Closes #123
```

- Subject: imperative ("add", not "added"), lowercase, no full stop, 50 characters ideal and 72 at most. Name the
  change, not the files. Scope only when it adds something.
- Body: the **why**; the diff shows the what. A trivial commit needs no body.
- A breaking change gets the footer above, or `type!:`.
- Issue keys only from the user, the branch name or the repo's convention. Never invent one.
- English only, whatever language the user writes in. No emoji.
- No `Co-Authored-By` and no "Generated with" line, unless the project's or the user's instructions require one.

## 6. Show it and stop

Show the full message, or the numbered plan when splitting, and **wait for a clear yes** (in any language: "go",
"تمام", "اعملها"). If the user asks for a change, revise and show it again.

```
Proposed 2 commits:

1. fix(cart): reject negative quantities at checkout
   files: src/cart/quantity.ts, src/cart/checkout.ts
2. docs: document the CART_MAX variable
   files: README.md, .env.example
```

## 7. Commit

Stage each commit's files by name and pass the message with a heredoc (`git commit -F - <<'EOF'`) to keep its line breaks.
Then report the new subjects from `git log`.

- **Never push.** That is a separate request. This skill only inspects, stages and commits.
- If a hook fails, show its output. Never use `--no-verify` unless the user asks for it.
- No `reset --hard`, `clean`, discarding `checkout`, force push, or amending a pushed commit, unless the user asks for it.
