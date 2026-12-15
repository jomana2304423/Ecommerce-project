# Environment

Use the existing ~/odoo checkout on branch 20.0. For another workstation clone https://github.com/fathy2028/odoo.git separately, check out 7e878c994556f4e8b237c45832718b0fae83d40a and use its Dockerfile and Compose project odoo20. Check git rev-parse HEAD before building. Keep the framework .env private. The project .env.example lists sample settings only. Choose a private password for a new deployment. Leave existing credentials unchanged.

The existing ~/odoo origin points at BingeBay. Keep upstream at the instructor repository and avoid pushing from that directory. A local safeguard is git -C ~/odoo config push.default nothing.

The bay wrapper reads addons_path from the instructor config and passes an absolute read-only bind through config/compose.yml. Docker merges the original ports 8069/8072, PostgreSQL 16 on db port 5432, db-data and odoo-data. The override passes an explicit server command, bypassing automatic database creation. On a clean machine provision the class database using the original instructor setup first. Use the existing VM without rebuilding.
