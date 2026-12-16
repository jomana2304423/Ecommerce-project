"""Restore only missing instructor sources from odoo.zip without replacing project code."""
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import re
import shutil
import stat
import sys

root = Path(__file__).resolve().parents[1]
archive = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / 'odoo.zip'
folders = {'addons', 'odoo', 'debian', 'skills', 'setup', 'doc'}
files = set('CONTRIBUTING.md COPYRIGHT Dockerfile LICENSE MANIFEST.in odoo-bin requirements.txt ruff.toml SECURITY.md setup.cfg setup.py .dockerignore'.split())
excluded = re.compile(r'^\.?(codex|agents)(\.|$)', re.I)
count = 0
with ZipFile(archive) as source:
    for entry in source.infolist():
        name = PurePosixPath(entry.filename)
        if not name.parts or name.parts[0] != 'odoo' or '..' in name.parts:
            raise ValueError(name)
        rel = name.relative_to('odoo')
        if not rel.parts or entry.is_dir():
            continue
        if any(excluded.match(p) or p in {'.git', '.env', '.aws', '__pycache__'} for p in rel.parts):
            continue
        if rel.suffix in ('.pyc', '.pyo') or stat.S_ISLNK(entry.external_attr >> 16):
            continue
        instructor = rel.parts[0] == 'custom_addons' and len(rel.parts) > 1 and rel.parts[1] in {'app_one','fathy','real_estate'}
        if not (instructor or rel.parts[0] in folders or str(rel) in files or str(rel) == 'docker/entrypoint.sh'):
            continue
        dest = root / rel
        if dest.exists():
            continue
        if not dest.resolve().is_relative_to(root):
            raise ValueError(rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with source.open(entry) as src, dest.open('xb') as out:
            shutil.copyfileobj(src, out, 256 * 1024)
        if entry.external_attr >> 16 & 0o111 or str(rel) in ('odoo-bin','docker/entrypoint.sh'):
            dest.chmod(0o755)
        count += 1
print(f'Restored {count} missing framework files')
