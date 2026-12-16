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

## 2026-12-16 | Nine Odoo tests passed
- Operator reran ./bay test ecom on 37f3639. Both addons upgraded and the final result showed zero failures and zero errors for nine post-tests. The simulated transaction fix worked.
- Extended scripts/check_demo.py to verify anonymous login redirects for private pages and the sample video. Next run the live checks and retain evidence.
- ./bay check and python3 scripts/check_demo.py passed after restart. Seven cards and four plans rendered. Anonymous library, submission forms and video redirected to login. Saved docs/evidence/post-upgrade-http.txt and updated evidence/upgrade.md, testing.md and phase2_requirements.md. python3 scripts/check.py, python3 scripts/test_policy.py -v and git diff --check passed.
- Next verify signed-in checkout for Orbit of Dust with the Demo provider, then open /bay/me and test playback. Browser login, actual provider callback, creator form submissions, OWL rendering, cart recovery and private attachment persistence remain open. No further upgrade needed for these checks.

## Website branding and project cleanup
- Moved documentation into docs/design and docs/guides. Removed the lab mapping and grading matrix, generated bytecode caches and the empty host .codex directory. README now indexes the project. Retained Odoo manifests, optional demo media and historical evidence.
- Updated controllers, site template, setup data, manifest, migration, bay and scripts/check_demo.py for /BingeBay. Old GET links redirect. The upgrade migrates only the original /bay website and menu values. Added navy desktop/mobile navigation and footer styling in static/src/site.css.
- Next validate the source, migration and route handling. Live upgrade requires interactive sudo.
- Removed the empty project .agents directory on the host and verified both .agents and .codex absent. Ignored both in Git. No agents directory without the dot was present.
- Verified Odoo 20 migration imports against odoo/api/__init__.py. Used api.SUPERUSER_ID. Simulated migration tests preserved customized URLs, and simulated redirects preserved paths and query strings. README links, template paths, CSS brace balance, bash -n bay, scripts/check.py, four policy tests and Git whitespace checks passed. Added live legacy redirect checks to scripts/check_demo.py.
- Next run ./bay deploy ecom && python3 scripts/check_demo.py in an interactive terminal. Inspect /BingeBay on mobile and desktop after a hard refresh. The updated branding has not yet been verified in a browser.

## Screenshot folder view
- Compared both screenshots with ~/odoo. Added scripts/link_layout.py and documented it in docs/guides/environment_setup.md. Created ~/BingeBay-Odoo as a separate local view, leaving both repository roots intact.
- Ran python3 scripts/link_layout.py twice. Both runs verified all 9 folder and 14 file names. Verified the BingeBay addon and Odoo core links resolve to their original directories. No live deployment changes. Next use ~/BingeBay for the pending branded website upgrade.

## Standalone Odoo archive
- Inspected ~/odoo.zip (62,556 entries) and verified that the Dockerfile, Compose file, Odoo config and entrypoint matched the local instructor checkout. The archive contains a private .env and .git history. Neither is needed for the standalone copy.
- Added scripts/package_odoo.py and started python3 scripts/package_odoo.py ~/odoo.zip ~/BingeBay-Standalone. The package uses isolated Compose identity, source image, database, loopback ports 8169 and 8172, and generates private passwords at first startup. The existing project and ecom stack remain separate.
- Next check the archive, configuration and file permissions without starting a second stack.
- Packaging completed. ~/BingeBay-Standalone.zip is 275 MiB. All 59,978 ZIP entries passed CRC validation, both addon trees matched the repository byte for byte, and comparing filenames with the original showed no unexpected omissions. The extracted ~/BingeBay-Standalone folder has all five custom addons.
- Validated docker compose config using temporary placeholder values, both shell scripts with bash -n, and the Dockerfile's chmod step for the non-executable source entrypoint. Four policy tests and structural checks passed. No build, database initialization or live browser test of this isolated copy was performed. Next, if running the copy, use bash docker/start.sh from ~/BingeBay-Standalone on a machine with sufficient memory. It creates a separate database rather than migrating ecom.

## Existing BingeBay repository integrated in place
- Kept both BingeBay addons and all earlier changes. Restored 50,985 missing framework files locally from ~/odoo.zip using setup/prepare.py. Git ignores those sources. Removed the superseded standalone packager and folder-link generator from this project. No duplicate stack or sibling project was created in this step.
- Consolidated docs into doc, including this progress log, and scripts into setup. Moved bay to docker/bay. Added the root docker-compose.yml, DOCKER.md and config/odoo.conf. Updated README, guides and exclusions. Older log entries describe the paths in use at the time.
- Verified the host layout and docker compose config with the existing private environment. Project odoo20, ecom, 8069/8072, db-data and odoo-data resolve correctly. All five addons now share one mount on the next deploy. The previous stack is unchanged until deployment. Interactive sudo is unavailable in the agent session.
- Next validate source, launcher, exact layout, ignored framework files and documentation links. Deploy with ./docker/bay deploy ecom, then run python3 setup/check_demo.py.
- bash -n docker/bay, bash -n docker/entrypoint.sh, python3 -B setup/check.py (69 core and 61 demo IDs), python3 -B setup/test_policy.py -v (four passed), README and setup links, exact visible root layout and git diff --check passed. The nine Odoo tests were last run before the branding and folder changes.

## Script page and backend investigation
- Live GET /web/health?db_server_status=1 returned pass and db_server_status true. /odoo and /BingeBay/submit/script redirect anonymous visitors to login. The login form retained the script destination. ./docker/bay check and python3 -B setup/check_demo.py passed including seven titles and legacy redirects.
- Updated controllers.py and views/site.xml to provide explicit form defaults, retain values on validation errors, restrict revisions to the current partner and handle PDF names with non-Latin characters. No signed-in failure trace available yet. Added action paths in views/backend.xml. Next implement restricted /admin history and moderation, then exercise a submission through HttpCase.

## BingeBay administration
- Added admin.py, views/admin.xml, the BingeBay Administrator group and enforced final decisions in models/studio.py. The main /admin page has a queue, account lookup, private file download and POST-only review decisions. Rights checks are mandatory for film acceptance. Admins cannot decide their own work.
- Updated models/catalog.py, commerce.py, security rules, frontend assets and templates for account history and playback starts. Only authorized playback starts reported by the new browser listener are recorded. No earlier viewing history is available.
- Added tests/test_admin.py with portal-to-reviewer submission and denial cases. Extended docker/bay verify ecom for one maintenance window with backup, upgrade, tests, restart and live checks. Next run the local checks, then verify the live upgrade from a terminal with sudo.
- bash -n docker/bay, python3 -B setup/check.py (71 BingeBay and 61 demo XML IDs), four policy tests, QWeb expression syntax and git diff --check passed. Explicitly render the new submission revision as the string 0 and handle blank revision values. Docker still requires interactive sudo. The new admin routes and two additional HTTP tests have not run on ecom. Exact next command from ~/BingeBay is ./docker/bay verify ecom.

## Signed-in 404 investigation
- Screenshot showed Mitchell Admin signed in on /BingeBay/submit/script with a 404. Live guest requests returned 404 for /admin, 303 for /BingeBay/submit/script and even /BingeBay/submit/unknown. The live Creator Hub lacked the updated sign-in message. This indicates the old controller and template remain active. Noninteractive sudo access to Docker logs was denied.
- Split the script and film routes into literal paths and restricted revision lookup to explicitly supplied IDs. Added a signed-in main-admin HTTP regression test covering all three pages. docker/bay now checks controller and template hashes inside the running container after deployment.
- Next run ./docker/bay verify ecom in the operator terminal. Check the Odoo test result and mount confirmation. The live fix remains unverified.

## Site-wide 404 audit
- Live anonymous HTTP checks found /admin, /admin?tab=users and /bingebay returning 404. Seven title pages, five catalog filters, plans, Creator Hub, shop and contact loaded. Both submission URLs required login. PostgreSQL health passed. sudo -n docker ps requires interactive authentication.
- Updated controllers.py for lowercase bookmarks and views/site.xml plus static/src/site.css so guests sign in and return to a readable title or plans page, never a POST-only cart or watchlist action.
- Next expand the live route audit and authenticated HTTP coverage, then run local validation and check deployment availability.

### Route coverage and verification
- Expanded setup/check_demo.py to collect failures across public pages, filters, titles, login gates, database health and legacy links. The pre-upgrade run reported 13 HTTP 404 responses (five admin URLs and eight lowercase URLs) and eight missing guest sign-in links. All seven title pages and six genre filters returned 200. Added three additional format filters after this run.
- Added portal navigation, watchlist, admin tabs, user history and short-film revision/acceptance HTTP tests in custom_addons/bingebay/tests/test_admin.py. Updated views/site.xml to avoid requesting unavailable media. setup/check.py now compares template targets with route methods.
- bash -n docker/bay, python3 -B setup/check.py (71 core IDs, 61 demo IDs, 19 distinct template destinations), python3 -B setup/test_policy.py -v (four passed) and git diff --check passed. The route check initially treated a valid episode 0 as a mismatch; fixed the integer matcher.
- ./docker/bay verify ecom stopped at sudo authentication before any services, database or volumes changed. Docker socket access denied without sudo. Signed-in tests, container file hashes and updated live pages remain unverified.
- Next run ./docker/bay verify ecom from ~/BingeBay in an interactive Ubuntu terminal. Confirm Odoo test results, mounted file hashes, public checks and signed-in /admin and /BingeBay/submit/script.

### Live verification complete
- Operator ran ./docker/bay verify ecom. Backup checked, all 14 Odoo tests passed including authenticated navigation, script approval, short-film revision and admin access controls. Mounted admin and submission files matched the project.
- Fixed the sole false failure in setup/check_demo.py: /admin/ requires login directly like /admin, not a 301 first.
- Reran python3 -B setup/check_demo.py against localhost. Public routes, seven titles, protected redirects, aliases and PostgreSQL health passed. No service restart needed. No remaining blockers or next steps for the reported 404s.
