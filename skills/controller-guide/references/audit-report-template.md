# Controller Audit Report — `<project / area>`

> Read-only audit. Nothing was modified. Each rule comes from the project first, and from the bundled
> guide only where the project does not settle it.

## Baseline
| Aspect | This project | Source (written rule / majority, n of m / guide) |
|---|---|---|
| Route style and prefix | `<e.g. REST, api/v{version:apiVersion}/orders>` | |
| Namespace style | | |
| Class naming | | |
| Base controller | | |
| Current user read from | | |
| `[ProducesResponseType]` | | |
| Delete style | | |
| Error handling and validation | | |
| Injected services | | |

## Safety findings
| File | Line | Problem | Fix |
|---|---|---|---|
| `<none, or one row each>` | | | |

## Compliance matrix
Legend: ✅ compliant · 🟡 partial · ❌ violation · — n/a

| Controller | Namespace | Class name | Base | Routes | Binding | Token placement | Current user | Errors | Validation | Fields | One per file |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `XController.cs` | | | | | | | | | | | |
| `YController.cs` | | | | | | | | | | | |

## What's already covered (do NOT change)
- `<rule>` — followed correctly across `<N>` controllers.

## What needs changing
| File | Line | Rule violated | Suggested fix |
|---|---|---|---|
| `XController.cs` | `L42` | `<rule>` | `<concrete fix>` |

## Internal conflicts (controllers disagree with each other)
- `<e.g. X uses action-named routes; Y uses REST nesting — pick one>`

## Priority
1. **Safety**: `<…>`
2. **Consistency** (a controller that differs from the baseline): `<…>`
3. **Cosmetic** (field naming, attribute order): `<…>`

## Interface-sync
- Route changes proposed? `<yes/no>` — if yes, sync `<api-url.ts / endpoints.* / *ApiClient*>`.

---
**Next step:** apply **all** / **some** / **none** of the above?
