{
    "name": "BingeBay Management",
    "version": "20.0.1.2.0",
    "license": "LGPL-3",
    "author": "BingeBay",
    "depends": ["website_sale", "payment_demo"],
    "application": True,
    "data": ["security/groups.xml", "security/ir.access.csv", "views/backend.xml",
             "views/site.xml", "views/admin.xml", "data/setup.xml"],
    "assets": {
        "web.assets_frontend": ["bingebay/static/src/site.css", "bingebay/static/src/playback.js"],
        "web.assets_backend": ["bingebay/static/src/components/dashboard/*"],
    },
}
