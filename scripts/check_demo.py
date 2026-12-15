"""Read-only classroom checks. Run after installing bingebay_demo."""
import re
from urllib.request import urlopen

def page(path):
    with urlopen('http://localhost:8069/bay' + path, timeout=20) as response:
        return response.read().decode()

def cards(path):
    html = page(path)
    ids = re.findall(r'<a (?=[^>]*class="bb-card")[^>]*href="/bay/title/(\d+)"', html)
    if not ids or 'No titles here yet' in html:
        raise SystemExit(f'FAIL /bay{path} returned no catalog cards')
    print(f'/bay{path} displayed {len(ids)} cards')
    return ids

catalog = cards('')
orbit = cards('?q=Orbit%20of%20Dust')
assert len(orbit) == 1 and orbit[0] in catalog
assert set(cards('?kind=series')) <= set(catalog)
detail = page('/title/' + orbit[0])
assert 'Orbit of Dust / rent' in detail and 'Orbit of Dust / buy' in detail
assert '/bay/media/' not in detail
plans = page('/plans')
for tier in ('Discovery', 'All Access'):
    for cycle in ('month', 'year'):
        assert f'{tier} / {cycle}' in plans
print('Movie offers, anonymous player visibility and four plans checked')
