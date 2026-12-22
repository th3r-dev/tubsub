Move token validation into one auth middleware

Token validation was copied across the orders, payments and refunds controllers. It now lives in a single auth middleware.

This also fixes a bug where the refunds endpoint still accepted an expired token (#212).

No API changes.

## Tests

Adds 4 tests covering expired, missing, malformed and valid tokens.

Fixes #212
