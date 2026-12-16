"""Low-memory source checks. No Odoo server or database required."""
import ast
import csv
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path(__file__).resolve().parents[1] / 'custom_addons'
for addon in sorted(root.glob('bingebay*')):
    manifest = ast.literal_eval((addon / '__manifest__.py').read_text())
    for path in manifest['data']:
        assert (addon / path).is_file(), path
    for bundle in manifest.get('assets', {}).values():
        for pattern in bundle:
            assert list(root.glob(pattern)), pattern
    methods = set()
    for path in addon.rglob('*.py'):
        tree = ast.parse(path.read_text())
        methods.update(n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))
    ids = set()
    for path in addon.rglob('*.xml'):
        for node in ET.parse(path).iter():
            if node.tag in ('record','menuitem','template'):
                key = node.attrib['id']
                assert key not in ids, key
                ids.add(key)
            if node.get('file'):
                assert (root / node.get('file')).stat().st_size
            if node.tag == 'button' and node.get('type') == 'object':
                assert node.get('name') in methods, node.attrib
    for path in addon.rglob('ir.access.csv'):
        with path.open() as handle:
            for row in csv.DictReader(handle):
                assert row['group_id/id'].split('.')[-1] in ids
                assert row['operation'] and set(row['operation']) <= set('crud')
    print(addon.name, len(ids), 'XML IDs checked')
