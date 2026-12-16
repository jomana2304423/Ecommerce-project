# Source map

Under custom_addons/bingebay, __manifest__.py declares website_sale and payment_demo, loads groups before ir.access.csv, then views and setup. __init__.py imports controllers and models. models/__init__.py registers catalog, studio, commerce and finance. policy.py supplies pure calculations. tests/test_bay.py uses Odoo transactions. static/description contains icon.png and logo.png. static/src contains site.css and components/dashboard. The sibling bingebay_demo loads data/demo.xml with stable IDs and noupdate, sample.pdf and playback.mp4.

Routes in controllers.py cover /BingeBay with q, kind and genre, /BingeBay/title/<id>, /BingeBay/plans, /BingeBay/creators, /BingeBay/submit/script and /BingeBay/submit/film. /BingeBay/me combines saved titles, library, pass history, submissions and earnings. POST handlers save, cart, resume and end operate on IDs. About and sponsors are embedded sections. Support links to /contactus.
