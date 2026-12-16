# Classroom upgrade, December 16, 2026 (Cairo)

Operator terminal output from ./bay test ecom confirmed registry reload for bingebay and bingebay_demo, 76 modules loaded, and 0 failures and 0 errors across 6 post-tests (0.43s, 317 queries). The six methods covered dashboard, film rights, invalid uploads, ownership, revision through AI project creation and sponsors. The optional markdown2 warning did not block the suite.

After restart, ./bay check reported 200 for catalog, plans and Creator Hub. scripts/check_demo.py returned 7 catalog cards, 1 Orbit of Dust result and 1 series. Movie offers, anonymous player visibility and four plan names passed. This supersedes the empty catalog result in live-http.txt. These checks predate the additional commerce tests.

## Expanded suite at 37f3639

The first nine-test run stopped three commerce tests at the payment write guard. The test-only correction scoped payment_safe_write to simulated Demo transitions. The operator's subsequent ./bay test ecom log on December 15 at 22:14:02 UTC reported 9 post-tests in 0.91 seconds, 794 queries, 0 failed and 0 errors. The final result counts nine test methods. The adjacent statistics line lists 11, which is not the final test count.

The three additional methods covered rental expiry and isolation, plan renewal and excluded titles, and a purchase with duplicate delivery prevention, creator share and full refund reversal. They directly invoke ViewingPass._deliver with Demo transaction records. A browser payment and the provider callback remain separate checks.

See post-upgrade-http.txt for the subsequent live site and anonymous redirect checks.
