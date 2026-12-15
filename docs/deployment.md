# Operator instructions

From ~/BingeBay use an interactive Ubuntu terminal. Run ./bay audit and check the database list, service names and volumes. If several databases exist verify the active one via the Odoo database selector. ecom is the configured example. Substitute the actual name. Check the current website before installation. data/setup.xml changes the default site's homepage, logo, favicon and account requirement once. Preserve the old values in the backup.

```bash
./bay audit
./bay backup ecom
./bay install ecom
./bay audit
./bay logs --tail=80 odoo
curl -I http://localhost:8069/bay
```

For classroom fixtures use ./bay demo ecom once. After edits use ./bay upgrade ecom then ./bay test ecom on a classroom database. Each command waits for its own one-off container with the web service stopped and restores Odoo on exit. Avoid concurrent runs. If interrupted, inspect ./bay ps -a and ensure no upgrade is running before ./bay up -d. Use ./bay restart odoo for a normal restart, ./bay stop to pause services, ./bay up -d to resume and ./bay build odoo only for a changed framework image. Never remove the volumes.

Check the backup folder printed under HOME for database.dump and files.tar. Keep them together outside Git. Verify restoration in an isolated environment before relying on it. A Git checkout contains neither database records nor private uploads.

## Single maintenance command

After the audit use `./bay deploy ecom` in place of separate backup and installation commands. It stops only Odoo, checks the archive listings and ecom filestore, chooses install or upgrade based on module state, brings Odoo up with the override and probes three URLs. Expect HTTP 200 on all three. Listing archives does not test a restore. This command excludes sample data and the test suite.

Use `./bay check` without sudo to recheck the public routes after startup. It retries connection resets. On the current VM the core installation succeeded and the empty catalog is ready for `./bay demo ecom`.
