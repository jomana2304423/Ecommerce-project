# BingeBay on Docker

Run these commands in ~/BingeBay. The project uses the existing odoo20 stack. Its PostgreSQL database is ecom on this VM.

```bash
./docker/bay audit
./docker/bay deploy ecom
./docker/bay check
python3 setup/check_demo.py
```

Deployment pauses the web service, backs up the database and filestore, installs or upgrades BingeBay, and starts Odoo with the project's custom_addons mounted read-only. The classroom catalog is already installed here. Leave it in place. A fresh classroom database needs `./docker/bay demo ecom` once before checking sample content.

Open [BingeBay](http://localhost:8069/BingeBay). For troubleshooting run `./docker/bay logs --tail=80 odoo`. See [deployment](doc/guides/deployment.md) for tests, backups and restart procedures.
