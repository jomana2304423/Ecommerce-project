# Environment

Work in ~/BingeBay. The framework sources, packaging materials and three instructor addons are present locally and ignored by Git. The repository tracks the BingeBay addons, project configuration, documentation and checks. The instructor framework revision used on this VM is 7e878c994556f4e8b237c45832718b0fae83d40a from the 20.0 branch of https://github.com/fathy2028/odoo.git.

## Restoring a fresh checkout

1. Provision the instructor environment in ~/odoo with a private .env and config/odoo.conf. Use the existing classroom database if it is already provisioned. Keep the original credentials private.
2. From ~/BingeBay run `python3 setup/prepare.py ~/odoo.zip` with the trusted class archive. It reads the odoo/ prefix and only fills missing framework files. It skips private settings, VCS history, generated caches and the BingeBay addons.
3. Run `./docker/bay audit`. Check the database name and existing volumes before following [deployment](deployment.md).

## Runtime

The root docker-compose.yml uses PostgreSQL 16 and odoo-ecom:20.0. The docker/bay launcher reads the private settings from ~/odoo (override with ODOO_ROOT). The repository's config/odoo.conf supplies build defaults. At runtime the private configuration is mounted at /etc/odoo/odoo.conf. The existing odoo20_db-data and odoo20_odoo-data volumes hold the database and filestore. No second stack is needed.

All five addons share the local custom_addons directory. The instructor addons here are snapshots from the archive. Later edits to ~/odoo/custom_addons do not sync automatically. Keep BingeBay work in custom_addons/bingebay and custom_addons/bingebay_demo. Never push from ~/odoo.
