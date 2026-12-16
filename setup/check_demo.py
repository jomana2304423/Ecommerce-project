"""Read-only classroom checks. Run after installing bingebay_demo."""
import re
from http.client import HTTPConnection
from urllib.parse import urlsplit
from urllib.request import urlopen

def page(path):
    with urlopen('http://localhost:8069/BingeBay' + path, timeout=20) as response:
        return response.read().decode()

def cards(path):
    html = page(path)
    ids = re.findall(r'<a (?=[^>]*class="bb-card")[^>]*href="/BingeBay/title/(\d+)"', html)
    if not ids or 'No titles here yet' in html:
        raise SystemExit(f'FAIL /BingeBay{path} returned no catalog cards')
    print(f'/BingeBay{path} displayed {len(ids)} cards')
    return ids

catalog = cards('')
orbit = cards('?q=Orbit%20of%20Dust')
assert len(orbit) == 1 and orbit[0] in catalog
assert set(cards('?kind=series')) <= set(catalog)
detail = page('/title/' + orbit[0])
assert 'Orbit of Dust / rent' in detail and 'Orbit of Dust / buy' in detail
assert '/BingeBay/media/' not in detail
plans = page('/plans')
for tier in ('Discovery', 'All Access'):
    for cycle in ('month', 'year'):
        assert f'{tier} / {cycle}' in plans
print('Movie offers, anonymous player visibility and four plans checked')

# Inspect the initial response without following redirects or reading media.

for path in ('/me', '/submit/script', '/submit/film', '/media/' + orbit[0] + '/0'):
    client = HTTPConnection('localhost', 8069, timeout=20)
    try:
        client.request('GET', '/BingeBay' + path)
        response = client.getresponse()
        target = urlsplit(response.getheader('Location', ''))
        if response.status not in (302, 303) or target.path != '/web/login':
            raise SystemExit(f'FAIL /BingeBay{path} expected login redirect, got {response.status} {target.path}')
        print(f'/BingeBay{path} anonymous HTTP {response.status} to login')
    finally:
        client.close()

# Old bookmarks must keep their destination and query after the URL change.
for suffix in ('?kind=series', '/title/' + orbit[0]):
    client = HTTPConnection('localhost', 8069, timeout=20)
    try:
        client.request('GET', '/bay' + suffix)
        response = client.getresponse()
        target = urlsplit(response.getheader('Location', ''))
        expected = urlsplit('/BingeBay' + suffix)
        assert response.status == 301 and (target.path, target.query) == (expected.path, expected.query)
    finally:
        client.close()
print('Legacy catalog and title redirects checked')
