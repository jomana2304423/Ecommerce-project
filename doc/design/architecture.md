# Architecture

The browser renders website.layout and QWeb from views/site.xml and the backend OWL action. Controllers validate user input. ORM models own decisions and persistence. PostgreSQL holds records and links, while Odoo manages attachments through the filestore. This three-tier design uses one Odoo database. In MVC terms the models enforce policy, controllers select records and views display them.

A POST to /BingeBay/cart/<offer> adds a service product. Native website_sale handles /shop/cart, checkout, payment and confirmation. Payment._post_process calls the upstream sale logic before delivery. A later /BingeBay/media/<title>/<episode> request checks the logged-in partner and publication again. Use episode 0 for a standalone movie.
