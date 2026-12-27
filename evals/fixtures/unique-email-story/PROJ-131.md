# PROJ-131 One customer per email
Status: To Do

- AC1: Two customers cannot have the same email. The API refuses the second with EMAIL_TAKEN.
- AC2: The rule is kept by the database (a unique index, added with a migration).

Production has 48,000 customers, collected since 2019 without this rule.
