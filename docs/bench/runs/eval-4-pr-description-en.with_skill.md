Move token validation into one auth middleware

The orders, payments and refunds controllers each had a copy of the token validation. That check now lives in one auth middleware.

This also fixes a bug where the refunds endpoint still accepted an expired token (#212).

Adds 4 tests for expired, missing, malformed and valid tokens. No API changes.
