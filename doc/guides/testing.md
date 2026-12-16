# Runtime tests and evidence checklist

Nine Odoo tests and public page checks passed (doc/evidence/upgrade.md and doc/evidence/post-upgrade-http.txt). Full acceptance runs are pending. Capture screenshots under doc/evidence with the test number and date. Redact personal data, tokens and credentials. Use classroom accounts A and B plus a separate staff reviewer. Disable outgoing email delivery and use only Demo payment in test mode.

1. Follow deployment.md. Save audit output, install log, effective addons path and the default website branding. Confirm both modules installed after optional sample setup. Run ./docker/bay test ecom and save the summary. Check console and server logs for errors.
2. Open /BingeBay on mobile and desktop. Inspect favicon, home, Originals and CSS. Search Orbit, filter genre, open details, save, reload /BingeBay/me and remove. Add a rental, verify quantity and total, remove and add again. Capture cart and checkout.
3. Try failed then successful Demo payments. Compare confirmation, order line and Access. Check one grant per paid line. Play, pause and seek. Repeat with purchase and both plan terms. Try excluded title, another account, unpublished episode and expired rental. Use a short classroom rental and wait through its end. Check manual renewal, cancellation, refund and library removal.
4. Submit an invalid file then a real sample PDF at /BingeBay/submit/script. Compare reference in /BingeBay/me and Creator Hub. Show grouped tabs, conditional seasons, pending and changes filters and grouping. Request revision, resubmit, accept and attach a sample agreement. Try rejection without feedback and self-review. User B must not see A's work or private file.
5. Prepare the AI project, check duplicate and premature release denial, enter budget and posted cost, advance through QA and publish with authorized media. Repeat with /BingeBay/submit/film and rights review. Link a paid offer to the released film. Purchase and verify one royalty at the signed rate. Check earnings and reversal.
6. Capture sponsor approval, activation, public placement and hiding. Post a hosting expense and compare net income with financial_model.md.
7. Leave a signed-in website cart past the configured delay plus the 15-minute tracking interval. Check Dashboard counts. Use /BingeBay/me Resume cart and pay. Refresh for the same date range. Confirm one recovered order, revenue and recovered count divided by captured count. Compare top product units with paid lines. Check empty period, invalid dates, browser console and finance restrictions.
8. Record a new submission reference and download its sample file as staff. Run ./docker/bay restart odoo and check both. Run ./docker/bay upgrade ecom and repeat. Compare checksums and counts. Verify no duplicate menus or fixtures.

After classroom installation and each upgrade, run `./docker/bay check && python3 setup/check_demo.py`. The second command checks rendered cards, exact movie search, series filtering, offers and plans. It requires the original classroom title and plan names.

## Admin verification

Run `./docker/bay verify ecom` on the classroom database. This includes the database backup, module upgrade, Odoo tests and the public checks. The HTTP tests create temporary accounts and transactions, which roll back after the tests.

Sign in at /admin as the main Odoo administrator. Use a separate creator account for /BingeBay/submit/script. Submit a PDF and compare the reference under My submissions with the review queue. Start review, then accept, request changes or reject. A reason is required for changes or rejection. Use Short films to check an MP4 submission and confirm rights before accepting. Use Open full record to handle agreements and publication.

Under User history, look up the creator by name or email. Check submitted works, paid access, current watchlist and the latest 100 browser-reported playback starts. The player reports a start once per player load and the server ignores repeat starts for the same episode within five minutes. These events do not establish watch duration. A portal user must not see this page or open private review downloads.
