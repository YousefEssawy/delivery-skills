---
name: controller-guide
description: >-
  Write, audit or review ASP.NET Core Web API controllers so they match the project's own conventions, with a
  bundled guide for what the project does not settle. Use BEFORE writing a new controller or endpoint, and for
  "audit my controllers", "review this controller", "controller style", "افحص الكنترولرز", "اكتب كنترولر جديد",
  "راجع الكنترولر ده". The default is a read-only audit.
---

# Controller Guide

Audits and writes ASP.NET Core Web API controllers so that they all look and behave the same way.

## Which rule wins

For each rule, take the first source that settles it:

1. **The project's written rules:** `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING`, `.editorconfig`, a standards doc.
2. **What the project's controllers do:** the pattern that a clear majority of them follow.
3. **The bundled guide,** `references/controller-code-style-guide.md`: for a new project, or where the controllers
   disagree with each other and nothing written settles it.

A project that uses REST routes and file-scoped namespaces everywhere is consistent, and gets no finding for it.

**Safety rules are the exception.** Report these even when every controller breaks them:

- The acting user comes from the authenticated request (the JWT subject or the project's current-user service), never
  from an id in the body or the query.
- An endpoint that changes data is not open to anonymous callers, unless that is clearly its purpose (sign-in, sign-up,
  a webhook with its own check).
- A `catch` does not hide an error behind a success response.

## Calibrate (always first)

1. Read the project's written rules, if any.
2. Find every controller (`**/*Controller.cs`) and read 3 to 5 of them, the largest and the newest included.
3. Read the startup code (`Program.cs`) for a global authorization policy, filters and error handling: a controller without
   `[Authorize]` is not open when a fallback policy covers it.
4. Read the bundled guide.
5. Write down the baseline, one line per item with its source (written rule, majority, or guide):
   route style and prefix, namespace style, class naming, base controller, how the current user is read, binding
   attributes, `CancellationToken` position, response type and `[ProducesResponseType]`, error handling, validation, delete
   style, injected services, folders.

If you calibrated from a sample, say so.

## Mode 1: audit (default)

Use this mode unless the user asks to write or change a controller. **Change nothing.**

1. Calibrate, and check each controller against the baseline and the safety rules.
2. Report with `references/audit-report-template.md`:
   - the baseline and where each item comes from;
   - the controller by rule matrix;
   - what needs changing: file, line, rule, concrete fix;
   - conflicts between controllers, with the choice you recommend;
   - the order of work: safety first, then consistency, then cosmetics.
3. Ask whether to apply all, some or none.

Where the project settled a rule differently from the guide, mention it at most once, as information.

## Mode 2: write or edit

1. Calibrate; one nearby controller is enough when the project is clearly consistent.
2. Write the controller in the project's style. For anything the project does not settle, use the guide and say so.
3. Build the project (`dotnet build`) and show the result.

If a route changes, look for its callers: an endpoints file (`api-url.ts`, `endpoints.*`, `*ApiClient*`) here or in a sibling
repo, an API collection, tests. The change is complete only when both sides match.
