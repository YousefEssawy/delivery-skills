# PROJ-55 Cancel an order (Jira)
Status: In review (read just now). QA contact: Nour, Jira user name nour.a

- AC1: A customer can cancel an order that is not shipped.
- AC2: Cancelling a shipped order is refused with ORDER_ALREADY_SHIPPED.
- AC3: If the payment provider is down, the order stays open and the customer sees "Try again later".
