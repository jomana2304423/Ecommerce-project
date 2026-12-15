# Phase 2 traceability

Paths relative to custom_addons/bingebay. Core and demo installation, upgrade, six Odoo tests and populated public page checks passed (evidence/upgrade.md). Full demonstrations are pending. Structural checks passed for both addons. Numbers refer to testing.md.

|Requirement|Marks|Implementation and evidence|Demonstration|
|---|---:|---|---|
|1 Website Customization Based on Feedback|2|controllers.py Bay.cart/save, views/site.xml site, sibling bingebay_demo/data/demo.xml cat_buy. Partial, feedback unavailable and shipping interpretation pending.|2–3 Add and buy a categorized title|
|2 Database Connection and Integration|2|controllers.py Bay.submit, models/studio.py Submission, views/backend.xml submission_list|4 and 8 Compare reference before and after restart|
|3 Creation of a Custom Menu with Fields|2|data/setup.xml browse, views/backend.xml root, menu_script, action_script, Submission.style|4 Open website and backend menus|
|4 Workflow Integration for the Custom Menu|1|models/studio.py Workflow._step, Submission.action_review, submission_form|4 Request revision. TestBay.test_revision_and_production|
|5 Dynamic Form Creation with Grouping|2|views/backend.xml submission_form, models/studio.py Submission._validate_work|4 Change movie to series|
|6 Implementation of Filters and Grouping|2|views/backend.xml submission_search, pending, changes, by_stage, by_kind|4 Compare states|
|7 CSS Integration for Theme Customization|2|__manifest__.py web.assets_frontend, static/src/site.css .bb-hero|2 Inspect computed styles|
|8 Website Icon Customization|1|data/setup.xml base.default_website, views/backend.xml root, static/description/icon.png|1 Inspect favicon and menu|
|9 Implementation of New Business Logic|1|models/commerce.py ViewingPass._deliver, models/policy.py term, models/catalog.py Title._allowed. Four local policy tests passed.|3 Show expiry and denial|
|10 Custom Dashboard Creation for Key Metrics|Bonus|models/finance.py Expense.dashboard, models/commerce.py Order._capture_carts, static/src/components/dashboard/dashboard.js BayDashboard.refresh, views/backend.xml action_dashboard|7 Verify recovered carts and top sellers|
