"""Low-memory source checks. No Odoo server or database required."""
import ast
import csv
import re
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

# Check the method as well as the path: a POST-only endpoint is not a page.
bay = root / 'bingebay'
routes = set()
for controller in ('controllers', 'admin'):
    tree = ast.parse((bay / (controller + '.py')).read_text())
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or getattr(node.func, 'attr', '') != 'route':
            continue
        paths = ast.literal_eval(node.args[0])
        verbs = next((ast.literal_eval(k.value) for k in node.keywords if k.arg == 'methods'), ['GET'])
        for path in ([paths] if isinstance(paths, str) else paths):
            for verb in verbs:
                routes.add((verb, re.sub(r'<int:\w+>', '[0-9]+', path)))

checked = set()
for view in ('site', 'admin'):
    for node in ET.parse(bay / 'views' / (view + '.xml')).iter():
        for key, value in node.attrib.items():
            if key not in ('href', 'action', 't-attf-href', 't-attf-action', 't-attf-src'):
                continue
            if not value.startswith(('/BingeBay', '/admin')):
                continue
            path = re.split('[?#]', value)[0]
            for category in ('script', 'film'):
                target = path.replace('{{work_type}}', category).replace('{{work.category}}', category)
                target = re.sub(r'{{.*?}}', '1', target)
                link = (node.get('method', 'GET').upper(), target)
                assert any(verb == link[0] and re.fullmatch(pattern, target)
                           for verb, pattern in routes), (view, link)
                checked.add(link)
print(len(checked), 'distinct BingeBay template destinations checked')
