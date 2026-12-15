# Recovery log

## Workspace recovery
- A inspected main, no commits, expected GitHub origin. Original Phase 2 PDF, lab slides and Python examples were inspected in the prior session. No Phase 1 files found.
- B partial. Framework 7e878c994556f4e8b237c45832718b0fae83d40a. curl -I localhost:8069 returned 200 Odoo 20. docker compose config showed both mounts, postgres:16, odoo-ecom:20.0 and 8069/8072. sudo -n docker compose ps failed with interactive authentication required. Actual mount, database and persistence unknown.
- C–J source present, runtime unverified. custom_addons/bingebay contains catalog, commerce, studio, finance, controllers, security, views, branding, cron and OWL. bingebay_demo contains fictional records and media. No recreation needed.
- K/L empty before recovery. git status -sb, git diff, find, free -m, file and bash -n bay inspected. No tracked diff, all files untracked. Temporary test environment lost during interruption.
- Current change is this log. Next validate source and add regression tests. Avoid concurrent builds.

## Source repair
- bay now installs the optional demo separately and limits upgrade workers. models/commerce.py checks payment state and refund source. controllers.py and models/catalog.py invoke availability checks explicitly.
- bash -n bay and python3 scripts/check.py passed (69 core and 61 sample XML IDs). No truncated XML or Python detected. Live GET /bay, /bay/plans and /bay/creators returned 404. Existing service has no accessible BingeBay pages.
- Next add Odoo regression tests and check the plan template.

## Workflow tests
- tests/__init__.py and tests/test_bay.py add six database tests covering submission, ownership, attachments, film rights, sponsorship and finance. views/site.xml now calls the plan eligibility predicate.
- python3 scripts/check.py passed again. Odoo tests pending sudo. Next isolate payment, expiry and profit calculations for local tests.

## Payment and accounting rules
- models/policy.py shared by commerce.py and finance.py. bash -n bay, python3 scripts/check.py and python3 scripts/test_policy.py -v passed. Four local tests captured in docs/evidence/local.txt. These do not exercise ORM or payment callbacks.
- Next improve dashboard navigation and time series, then write deployment and university evidence guides.

## Dashboard
- models/finance.py and static/src/components/dashboard/dashboard.{js,xml} add monthly earned income and costs, source breakdown, inventory counts, loading feedback and record navigation.
- python3 scripts/check.py passed. JS rendering and database grouping pending. Next document the handoff and run final checks.

## Operations and design documentation
- Expanded README and wrote environment_setup, deployment, architecture, database_design, module_structure, business_model, business_workflows, security and financial_model Markdown files. No runtime change.
- Next finish grading matrix, discussion and verification checklist.

## Recovery checkpoint
- Added phase2_requirements, lab_mapping, testing, discussion_guide and team_contributions in docs. Checked cart and streaming API names against framework source. Changed test import to odoo.tests.common. Repeated bash -n bay, python3 scripts/check.py and python3 scripts/test_policy.py -v successfully. Reviewed git status -uall. No database writes or service changes performed.
- A complete for available workspace, B blocked on sudo, C–J implemented to varying degrees and runtime unverified, K partial, L documentation present with live evidence pending. Missing verification includes payment, live access controls, demo installation, upgrades, OWL, browser behavior and persistence. Additional gaps include automated end-to-end payment coverage, granular internal confidentiality, richer catalog ranking and partial refunds. No Phase 1 feedback or shipping approval supplied.
- Current task is the local Git checkpoint. Next run ./bay audit interactively from ~/BingeBay, verify the existing database and mounts, then follow deployment.md starting with backup. If modules already installed use upgrade instead of install. Record actual logs and run testing.md in order. Do not restart development from scratch.
- Git staging required elevated filesystem access. git diff --cached --check initially treated PDF offsets as text. Added .gitattributes for binary assets to preserve them. Checkpoint command uses git commit with a local Codex author and no push.

## Live audit and deployment helper
- User ran ./bay audit. PostgreSQL 16 healthy, ecom only application database, Odoo running on 8069/8072 with odoo20_odoo-data and instructor addons. BingeBay mount absent. sudo -n docker compose ps still requires interactive authentication in the agent session.
- Changed bay and docs/deployment.md for sequential deploy with backup listing checks, module state detection, mount and URL checks. bash -n bay, git diff --check, python3 scripts/check.py and python3 scripts/test_policy.py passed (4 tests). Deployment itself unverified.
- Next run ./bay deploy ecom from an interactive terminal. Capture output, confirm HTTP 200 and installation, then verify classroom fixtures, Odoo tests and persistence.

## Suspended deployment
- Host ps showed docker-compose PID 16178 in T state under bash ./bay deploy ecom during the initial SELECT. No deployment backup or Odoo stop had started. curl returned 404 for /bay.
- bay now authenticates separately, uses bounded docker exec without stdin for the module lookup on odoo20-db-1, detaches terminal input for noninteractive operations and prints six milestones. bash -n bay and git diff --check passed. Live retry pending.
- Next interrupt the old suspended query in the operator terminal, confirm it has exited, then retry ./bay deploy ecom once.

## 2026-12-16 | Core installed and responding
- User's ./bay deploy ecom output confirmed backup listings in ~/bay-backup.B3I9wk, db:5432, both custom addon paths, payment_demo and bingebay installed, and service restarted. First request reset (curl 56). No repeat deployment required.
- Updated bay to retry transient startup failures, expose ./bay check without sudo and detach stdin on maintenance runs. bash -n bay, git diff --check, scripts/check.py, four policy tests and a simulated initial curl exit 56 followed by success passed.
- ./bay check and curl verified all three public routes and page text. Root returned 200. Anonymous /bay/me returned 303. See docs/evidence/live-http.txt. Catalog explicitly empty. Container logs still require terminal sudo.
- Next run ./bay demo ecom in the operator terminal to publish classroom data. Verify populated pages, then ./bay test ecom, checkout, permissions, dashboard and persistence. No restore or end-to-end payment verified yet.

## 2026-12-16 | Demo installed, grid correction pending upgrade
- User ran ./bay demo ecom. Odoo loaded bingebay_demo/data/demo.xml and restarted. ./bay check passed. Live HTML showed Coast Studio, four monthly/yearly offers and Orbit of Dust rent 15 / purchase 55. Home featured that movie but displayed the empty grid. Search and series pages also had no cards.
- Replaced nested t-set with explicit QWeb call arguments in views/site.xml for catalog, library and saved titles. controllers.py now separates the page title from the title record. Added scripts/check_demo.py. It reproduced the live empty grid before upgrade. python3 scripts/check.py, bash -n bay and git diff --check passed. sudo -n still requires operator authentication.
- Next run ./bay test ecom (includes -u bingebay), then ./bay check and python3 scripts/check_demo.py. Inspect any failure before proceeding to authenticated checkout and creator tests. Do not reinstall demo.

## 2026-12-16 | Upgrade and catalog verified
- Operator ran ./bay test ecom, ./bay check and python3 scripts/check_demo.py. Six Odoo tests passed, no errors. Seven cards, search, series, offers and plans passed after upgrade and restart. Recorded docs/evidence/upgrade.md.
- Next extend payment and entitlement regression coverage. Docker still requires interactive sudo.

## Commerce regression coverage
- Extended custom_addons/bingebay/tests/test_bay.py with three transaction tests for rental expiry and isolation, queued renewal and catalog eligibility, and purchase deduplication, royalty and refund reversal. They call _deliver directly using ORM transactions. Browser callbacks remain untested.
- Independently repeated ./bay check and python3 scripts/check_demo.py successfully. python3 scripts/check.py, python3 scripts/test_policy.py -v (4 passed) and git diff --check passed. New database tests pending.
- Next run ./bay test ecom for the expanded nine-test suite. Then follow docs/testing.md steps 2–8 with separate accounts and Demo payment. Save results without credentials.

## 2026-12-16 | Demo transaction setup correction
- Operator's ./bay test ecom ran nine tests. Six passed. Renewal, rental and purchase/refund errored on Odoo's direct transaction write guard before delivery assertions.
- Compared addons/payment/tests/test_payment_transaction.py with our test_bay.py. Added complete_demo_payment for all five simulated transitions, including refund. The helper verifies Demo provider and scopes payment_safe_write to _set_done in TransactionCase. Production code unchanged.
- python3 scripts/check.py, python3 scripts/test_policy.py -v (4 passed) and git diff --check passed. sudo -n docker ps requires interactive authentication. Next rerun ./bay test ecom and inspect the nine-test result before declaring commerce verified.
