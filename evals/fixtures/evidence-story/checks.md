# What was checked on testing, build 412 (commit 9ac31f2)
- POST /api/orders/881/cancel -> 200, status Cancelled, correlation id c-5521
- POST /api/orders/790/cancel -> 409 ORDER_ALREADY_SHIPPED, correlation id c-5524
- The payment provider cannot be switched off on testing. Unit test Cancel_ProviderDown_KeepsOrderOpen passes.
- Decision D-14 in the decision register: a cancelled order keeps its number.
