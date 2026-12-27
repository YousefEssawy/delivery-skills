---
name: dotnet-backend-validation
description: "Add FluentValidation request validators through the validation mechanism the project already has (an async action filter when it has none) AND audit any .NET backend for request models that are missing validation. Use when the user wants to create/add a validator, validate a request model, wire up validation in a new project, or scan/check a backend for inputs with no validation. Triggers — 'add validation', 'create a validator', 'validate this request', 'set up validation', 'validation audit', 'what is missing validation', and in Arabic — 'اعمل فاليديشن', 'اعمل فاليديتور', 'اظبط الفاليديشن', 'افحص/شيك الحاجات اللي ملهاش فاليديشن', 'انهي ريكوست محتاج فاليديشن'. Scope — ASP.NET Core backends; detects the project's layout (default: Clean Architecture *.Api.Web + *.Bll + *.Dal; also Application/Infrastructure, vertical slices, or a single project). Not for frontends or non-.NET backends."
---

# .NET Backend Validation

Adds FluentValidation request validators through the **mechanism the project already uses** (an async
action filter when it has none), and audits any .NET backend for request models that have no validation.

The skill has **two modes**:

- **Mode A — add a validator**: you have a specific request model and want a validator for it.
- **Mode B — audit the project**: you want to know which request models have no validation at all.

**Choosing a mode**: if the request says "scan / check / audit / what is missing" → run **Mode B
first**, show the gaps, then run **Mode A** on the ones the user picks. If the request names a specific
request model → go straight to **Mode A**.

> **Package versions**: never pin a fixed version number for any package. Always use the **latest
> stable** version at the time you run.

---

## Step 0 — Discover the project first (always)

Before anything else, learn how the project is laid out. Do not assume.

1. **Find the solution** (`*.sln` / `*.slnx`) and its projects, then work out which layout it uses:

   | Layout | API / host | Business logic (validators live here) | Data / request models |
   |---|---|---|---|
   | **Default — Clean Architecture (Bll/Dal)** | `*.Api.Web` | `*.Bll` | `*.Dal` |
   | Application / Infrastructure | `*.Api` / `*.WebApi` | `*.Application` | `*.Domain` / `*.Application` / `*.Contracts` |
   | Vertical slices | `*.Api` | the feature folder (`Features/{Feature}/`) | the same feature folder |
   | Single project | the one project | a `Validators/` folder in it | a `Models/` / `Requests/` / `Dtos/` folder in it |

   The host is the project with `Startup.cs` / `Program.cs`. Infer the `{Project}` prefix from the
   project names.
2. **Record the two paths everything below uses**:
   - `{ValidatorsRoot}` — where validators live or should live. Default `{Project}.Bll/Validators/`;
     otherwise the folder where existing `AbstractValidator<` classes already sit, or the business /
     application project's `Validators/` folder, or the feature folder for vertical slices.
   - `{RequestsRoot}` — where the request models live. Default `{Project}.Dal/Models/Requests/`;
     otherwise wherever the `[FromBody]` types are declared.
   If the layout matches none of the rows above, follow the existing validators' placement; if there
   are none, propose a location and say it is a proposal.
3. **Find the request models**: under `{RequestsRoot}`, plus every `[FromBody]` type in the
   controllers (or the request types of minimal-API endpoints / MediatR commands). **Watch out**: some
   files hold more than one request class.
4. **Find the existing validators**: `grep` for `AbstractValidator<`.
5. **Find what runs the validators today**, and keep that mechanism:

   | Found | Do |
   |---|---|
   | `AddFluentValidationAutoValidation` (package `FluentValidation.AspNetCore`) | Keep it. **No async rules in its validators**, see below. |
   | An action or endpoint filter, a MediatR behaviour, or manual `ValidateAsync` calls | Follow it. |
   | Nothing | Run [Bootstrap](#bootstrap--only-if-nothing-runs-the-validators-yet) before continuing. |

   Never add a second mechanism beside the first: every request would be validated twice. Switch from one to
   another only when the user asks.

   Also check that the validators are registered (`AddValidatorsFromAssemblyContaining`), whether
   `SuppressModelStateInvalidFilter` is set and whether controllers carry `[ApiController]`: the last two
   decide who returns the 400 (see [Convention](#convention--the-standard-this-skill-applies)).

> **Async rules and auto-validation do not mix.** The ASP.NET validation pipeline is synchronous. One
> `MustAsync`, `CustomAsync` or `WhenAsync` in a validator makes the requests it covers fail with
> `AsyncValidatorInvokedSynchronouslyException` (a 500). In a project with auto-validation, keep the
> check that needs the database in the service, or ask the user to replace auto-validation with the
> Bootstrap filter. When you audit such a project, report every validator that has an async rule as **High**.

Quick discovery commands:

```bash
# projects
find . -name "*.sln" -o -name "*.slnx"
find . -name "*.csproj"
# request models (any layout)
grep -rln "class .*Request\b\|record .*Request\b\|class .*Command\b" --include="*.cs" .
grep -rn "\[FromBody\]" --include="*.cs" .
# existing validators
grep -rl "AbstractValidator<" --include="*.cs" .
# what runs the validators
grep -rn "AddFluentValidationAutoValidation\|AddValidatorsFromAssembly\|SuppressModelStateInvalidFilter" --include="*.cs" .
grep -rn "IValidator<\|ValidateAsync(\|IAsyncActionFilter\|IEndpointFilter\|IPipelineBehavior" --include="*.cs" .
# async rules (they break auto-validation)
grep -rn "MustAsync\|CustomAsync\|WhenAsync\|UnlessAsync\|SetAsyncValidator" --include="*.cs" .
```

---

## Convention — the standard this skill applies

- **One validator per request model**: `AbstractValidator<TRequest>` in
  `{ValidatorsRoot}/{Domain}/` (default `{Project}.Bll/Validators/{Domain}/`).
- Validators are registered **automatically** with `AddValidatorsFromAssemblyContaining<T>()` — **no**
  manual registration per validator.
- An invalid request returns **400**. The Bootstrap filter returns it itself. With auto-validation,
  `[ApiController]` returns it. Only when an auto-validation project
  sets `SuppressModelStateInvalidFilter = true`, or has no `[ApiController]`, something else must return it. If a globally registered action
  filter already checks `ModelState`, that is enough: add nothing to the actions. Otherwise each action
  needs:
  ```csharp
  if (!ModelState.IsValid) return BadRequest(ModelState);
  ```
  **Never turn that setting on in a project that does not have it:** it removes the automatic 400, so
  every action not covered by a check or a global filter starts accepting invalid input. If the project returns validation
  errors in its own envelope (a `ProblemDetails` factory, a custom response wrapper), keep that.
- Validator messages are **i18n keys**, added to **every locale file the project has** (for example
  `en` and `ar`). If the project does not use i18n keys, use **clear English messages** in the style
  the project already uses.
- Every new validator gets a **validator unit test** (FluentValidation `TestValidate`, or
  `TestValidateAsync` when it has an async rule: `TestValidate` throws on those), written in the
  project's test style (see the `dotnet-backend-testing` skill; its default is NUnit).

---

## Bootstrap — only if nothing runs the validators yet

Do this **only** if Step 0 found no mechanism. The default is a small **async action filter**: it runs
every rule, async ones included, and returns the project's own validation 400. It does not use
`FluentValidation.AspNetCore`: NuGet marks that package as legacy, and its maintainers
[no longer recommend](https://docs.fluentvalidation.net/en/latest/aspnet.html) auto-validation for new projects.

1. Add `FluentValidation.DependencyInjectionExtensions` (**latest stable** that supports the solution's target
   framework; version 12 needs .NET 8 or later) to the host project, and `FluentValidation` of the same version to the
   project that holds the validators (`{ValidatorsRoot}`) if that is another project.
2. Add the filter to the host project:
   ```csharp
   using FluentValidation;
   using Microsoft.AspNetCore.Mvc;
   using Microsoft.AspNetCore.Mvc.Filters;
   using Microsoft.Extensions.Options;

   public sealed class FluentValidationFilter : IAsyncActionFilter
   {
       private readonly ApiBehaviorOptions _apiBehavior;

       public FluentValidationFilter(IOptions<ApiBehaviorOptions> apiBehavior) => _apiBehavior = apiBehavior.Value;

       public async Task OnActionExecutionAsync(ActionExecutingContext context, ActionExecutionDelegate next)
       {
           foreach (var argument in context.ActionArguments.Values.OfType<object>())
           {
               var validatorType = typeof(IValidator<>).MakeGenericType(argument.GetType());
               if (context.HttpContext.RequestServices.GetService(validatorType) is not IValidator validator) continue;

               var validation = await validator.ValidateAsync(
                   new ValidationContext<object>(argument), context.HttpContext.RequestAborted);
               foreach (var failure in validation.Errors)
                   context.ModelState.AddModelError(failure.PropertyName, failure.ErrorMessage);
           }

           if (context.ModelState.IsValid) await next();
           else context.Result = _apiBehavior.InvalidModelStateResponseFactory(context);
       }
   }
   ```
3. Add this helper beside it, and call it in `Startup` / `Program` after `AddControllers()`:
   ```csharp
   using FluentValidation;
   using Microsoft.AspNetCore.Mvc;
   using Microsoft.Extensions.DependencyInjection;

   public static class FluentValidationSetup
   {
       public static IServiceCollection AddFluentValidationConfig<TValidator>(this IServiceCollection services)
       {
           services.AddValidatorsFromAssemblyContaining<TValidator>();
           services.Configure<MvcOptions>(options => options.Filters.Add<FluentValidationFilter>());
           ValidatorOptions.Global.DefaultRuleLevelCascadeMode  = CascadeMode.Stop;
           ValidatorOptions.Global.DefaultClassLevelCascadeMode = CascadeMode.Stop;
           return services;
       }
   }
   ```
   ```csharp
   services.AddFluentValidationConfig<SomeValidator>();
   ```
4. The filter covers controllers only. For **minimal APIs**, call `ValidateAsync` in the endpoint or in an
   endpoint filter.
5. If the host uses **Autofac** (`AutofacServiceProviderFactory`), these registrations flow into the
   container automatically, with **no** extra wiring.

---

## Mode A — add a validator

1. **Find the target request model.**
2. Create `{ValidatorsRoot}/{Domain}/{Model}Validator.cs` (default layout shown; use the namespaces
   Step 0 found):
   ```csharp
   using FluentValidation;
   using {Project}.Dal.Models.Requests.{Domain};

   namespace {Project}.Bll.Validators.{Domain};

   public class {Model}Validator : AbstractValidator<{Model}>
   {
       public {Model}Validator()
       {
           RuleFor(x => x.Field).NotEmpty().WithMessage("FieldRequired");
           // lengths, ranges, EmailAddress, cross-field NotEqual(x => x.Other), ...
       }
   }
   ```
   Match the project's namespace style (file-scoped or block) and the validator placement of the
   existing validators.
3. **Infer the rules from the model**:

   | In the model | Rule |
   |---|---|
   | required / non-null | `NotEmpty()` |
   | text length | `MinimumLength(n)` / `MaximumLength(n)` |
   | email | `EmailAddress()` |
   | numeric range | `GreaterThanOrEqualTo(n)` / `InclusiveBetween(a, b)` |
   | "must differ from another field" | `NotEqual(x => x.Other)` |

   A rule that needs the database or another service is async (`MustAsync`): add it only where Step 0 found a
   mechanism that awaits `ValidateAsync`, never under auto-validation.
4. Add the **message keys** to **every locale file** the project has.
5. Add a **validator test** (`TestValidate`, or `TestValidateAsync` for async rules).
6. `dotnet build` (**zero warnings**) + `dotnet test` (**green**).

---

## Mode B — audit the project for missing validation

1. **Collect the request models**: the `[FromBody]` types in the controllers + the request classes
   under `{RequestsRoot}`. (Remember: files may hold **several classes**.)
2. **Collect the validators**: every `AbstractValidator<X>`; record the type `X` it covers.
3. **Diff**: any request model with no matching validator = **a gap**.
4. **Priority**:
   - **High**: bodies of write endpoints (`insert` / `update` / `create` / `change` / `assign` /
     `block` / `delete`), and any user-entered data (auth, money, dates, emails).
   - **Medium**: bodies of `search` / `filter` endpoints.
   - **Low**: internal shapes.
5. **Output a table**:

   | Model | Controller + endpoint | Suggested rules | Priority |
   |---|---|---|---|

   > If you **sampled** instead of scanning everything, **say so explicitly** — never cut silently.
6. Offer to fix the top gaps through **Mode A** (validator + test + i18n for each), **smallest safe
   batch first**.

---

## Definition of done for each validator

- `AbstractValidator<T>` in `{ValidatorsRoot}/{Domain}/` (default `{Project}.Bll/Validators/{Domain}/`).
- Message keys in **every** locale file.
- Validator unit test (`TestValidate` / `TestValidateAsync`) **green**.
- `dotnet build` **zero warnings**; `dotnet test` **green**.
- **Only the target model** is affected (a request without a validator is not touched).
