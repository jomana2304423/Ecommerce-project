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
