# BingeBay

Open [BingeBay](http://localhost:8069/BingeBay) after upgrading the addon. Existing bookmarks under `/bay` redirect to the new address.

## Run locally

On a fresh clone, restore local framework files with `python3 setup/prepare.py ~/odoo.zip` first. This VM is already prepared. Use `./docker/bay deploy ecom` to back up the existing classroom database and upgrade the app. Run `./docker/bay check && python3 setup/check_demo.py` to verify the public pages and classroom catalog. Install the sample catalog only once.

## Administration

Open [BingeBay Admin](http://localhost:8069/admin) with the default Odoo administrator or another internal account assigned BingeBay Administrator. Review scripts and finished films, check rights and inspect user histories. Sign in with a separate creator account to [submit a script](http://localhost:8069/BingeBay/submit/script). After changes, use `./docker/bay verify ecom` for a backed-up classroom upgrade and test run.

## Project guide

- [Setup](doc/guides/environment_setup.md) and [deployment](doc/guides/deployment.md) explain how the `docker/bay` command and `config/` connect to the instructor stack.
- `custom_addons/bingebay/` contains the Odoo app. `custom_addons/bingebay_demo/` contains the optional sample catalog and playback clip.
- [Design](doc/design/architecture.md) and [source map](doc/design/module_structure.md) describe the models, routes and views.
- [Testing](doc/guides/testing.md), [evidence](doc/evidence/) and [progress](doc/implementation_progress.md) track verification.
- [Discussion guide](doc/guides/discussion_guide.md) and [team log](doc/guides/team_contributions.md) support the project presentation.

Run `bash -n docker/bay && python3 setup/check.py && python3 -B setup/test_policy.py -v` for lightweight checks.
