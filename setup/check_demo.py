"""Sequential read-only checks for the classroom site, without a login cookie."""
import json
import re
from http.client import HTTPConnection, HTTPException
from urllib.parse import urlsplit

failures = []


def check(ok, message):
    if not ok:
        failures.append(message)
        print('FAIL', message)


def page(path, redirect=None, codes=(200,)):
    client = HTTPConnection('localhost', 8069, timeout=20)
    try:
        client.request('GET', path)
        response = client.getresponse()
        target = urlsplit(response.getheader('Location', ''))
        result = f'{path} HTTP {response.status}'
        if redirect:
            result += ' → ' + target.path
        ok = response.status in codes
        if redirect:
            ok = ok and target.path == urlsplit(redirect).path
            if 301 in codes:
                ok = ok and target.query == urlsplit(redirect).query
        check(ok, result + ' expected ' + (redirect or '200'))
        if ok:
            print(result)
        if ok and not redirect:
            return response.read().decode()
    except (OSError, HTTPException, UnicodeError) as exc:
        check(False, f'{path}: {exc}')
    finally:
        client.close()
    return ''


def cards(body):
    return re.findall(r'<a (?=[^>]*class="bb-card")[^>]*href="/BingeBay/title/(\d+)"', body)


try:
    health = json.loads(page('/web/health?db_server_status=1'))
    check(health.get('status') == 'pass' and health.get('db_server_status'), 'PostgreSQL health')
except ValueError:
    check(False, 'Invalid Odoo health response')

for path in ('/', '/shop', '/shop/cart', '/contactus', '/web/login', '/web/signup'):
    page(path)
page('/shop/checkout', '/shop', (302, 303))

home = page('/BingeBay')
catalog = set(cards(home))
check(catalog, 'Empty catalog')
orbit = cards(page('/BingeBay?q=Orbit%20of%20Dust'))
check(len(orbit) == 1 and orbit[0] in catalog, 'Orbit of Dust search')
for kind in ('movie', 'series', 'show', 'short', 'original', 'documentary', 'animation', 'cartoon'):
    found = cards(page('/BingeBay?kind=' + kind))
    check(set(found) <= catalog and (kind != 'series' or found), 'Filter ' + kind)
for genre in sorted(set(re.findall(r'<option[^>]*value="(\d+)"', home))):
    page('/BingeBay?genre=' + genre)
for ident in sorted(catalog):
    path = '/BingeBay/title/' + ident
    detail = page(path)
    check('/BingeBay/media/' not in detail, 'Guest player exposed on ' + path)
    check('/web/login?redirect=' + path in detail, 'Missing guest sign-in on ' + path)
    if ident in orbit:
        for kind in ('rent', 'buy'):
            check('Orbit of Dust / ' + kind in detail, 'Missing offer ' + kind)
plans = page('/BingeBay/plans')
check('/web/login?redirect=/BingeBay/plans' in plans, 'Missing plans sign-in')
for tier in ('Discovery', 'All Access'):
    for cycle in ('month', 'year'):
        check(f'{tier} / {cycle}' in plans, f'Missing {tier} / {cycle}')
hub = page('/BingeBay/creators')
for kind in ('script', 'film'):
    check('/BingeBay/submit/' + kind in hub, 'Missing Creator Hub link ' + kind)

sample = orbit[0] if orbit else '1'
for path in ('/my', '/BingeBay/me', '/BingeBay/submit/script', '/BingeBay/submit/film',
             '/BingeBay/media/' + sample + '/0', '/admin', '/admin/', '/admin?tab=users',
             '/admin/users/1', '/admin/review/1', '/admin/review/1/file'):
    page(path, '/web/login', (302, 303))
for prefix in ('/bay', '/bingebay'):
    for suffix in ('', '?kind=series', '/title/' + sample, '/plans', '/creators',
                   '/submit/script', '/submit/film', '/me'):
        page(prefix + suffix, '/BingeBay' + suffix, (301,))
page('/BingeBay/', '/BingeBay', (301,))

if failures:
    raise SystemExit(f'{len(failures)} checks failed. See FAIL lines above.')
print(f'Public routes, {len(catalog)} titles, login gates, redirects and database health passed.')
