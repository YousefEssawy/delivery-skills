# Bugs closed in sprint 14
| Key | Title | Comments |
|---|---|---|
| PROJ-201 | Birthday shows one day early in New York | Dev: new Date(...).toISOString() on a date. Fixed. |
| PROJ-202 | French shows the key "cart.empty" | Dev: the key was added to English only. Fixed. |
| PROJ-203 | Arabic shows the key "order.cancelled" | Dev: missing in ar.json. Fixed. |
| PROJ-204 | Cancelled orders are in the report | PO: works as designed, cancelled orders belong in the report. Closed, not a bug. |
| PROJ-205 | Due date is one day late in reports | Dev: the filter compared UTC with local time. Fixed. |
| PROJ-206 | A customer can open the order of another customer by its id | Dev: the owner check was missing. Fixed. |
