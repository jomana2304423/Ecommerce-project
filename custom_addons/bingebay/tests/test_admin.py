from lxml import html

from odoo.tests.common import HttpCase, new_test_user


class TestAdmin(HttpCase):
    """Transactional requests through the real routes with no external services."""

    def setUp(self):
        super().setUp()
        self.writer = new_test_user(
            self.env, login='bay-writer@example.com', groups='base.group_portal',
            context={'no_reset_password': True, 'tracking_disable': True})
        self.authenticate(self.writer.login, self.writer.login)

    def form_token(self, path, selector):
        response = self.url_open(path)
        self.assertEqual(response.status_code, 200)
        tree = html.fromstring(response.content)
        tokens = tree.xpath(selector + '//input[@name="csrf_token"]/@value')
        self.assertTrue(tokens, f'Missing form at {path}')
        return tokens[0]

    def test_admin_and_creator_pages_as_main_admin(self):
        admin = self.env.ref('base.user_admin')
        self.authenticate(admin.login, 'admin')
        queue = self.url_open('/admin', allow_redirects=False)
        self.assertEqual(queue.status_code, 200)
        self.assertIn('BingeBay Admin', queue.text)
        for kind in ('script', 'film'):
            path = '/BingeBay/submit/' + kind
            page = self.url_open(path, allow_redirects=False)
            self.assertEqual(page.status_code, 200, path)
            form = html.fromstring(page.content).xpath('//form[@action="%s"]' % path)
            self.assertEqual(len(form), 1)
            self.assertEqual(form[0].get('enctype'), 'multipart/form-data')

    def test_script_from_portal_to_admin(self):
        path = '/BingeBay/submit/script'
        token = self.form_token(path, '//form[@class="bb-work"]')
        data = dict(csrf_token=token, name='Portal test script', revision='0',
                    kind='short', language='Arabic', synopsis='A letter arrives.',
                    style='Illustrated', minutes='5', consent='on',
                    state='accepted', partner_id='1')
        response = self.url_open(path, data=data, files={
            'work': ('قصة.pdf', b'%PDF-1.4\n%%EOF', 'application/pdf')
        }, allow_redirects=False)
        self.assertEqual(response.status_code, 303)
        self.assertIn('/BingeBay/me', response.headers['Location'])
        self.env.invalidate_all()
        row = self.env['bay.submission'].search([('partner_id', '=', self.writer.partner_id.id)])
        self.assertEqual(len(row), 1)
        self.assertEqual(row.state, 'submitted')
        self.assertTrue(row.work.content.startswith(b'%PDF-'))
        self.assertIn(row.reference, self.url_open('/BingeBay/me').text)
        admin = self.env.ref('base.user_admin')
        self.authenticate(admin.login, 'admin')
        self.assertIn(row.name, self.url_open('/admin?q=Portal').text)
        history = self.url_open(f'/admin/users/{self.writer.partner_id.id}')
        self.assertEqual(history.status_code, 200)
        self.assertIn(row.name, history.text)
        route = f'/admin/review/{row.id}'
        self.assertTrue(self.url_open(route + '/file').content.startswith(b'%PDF-'))
        for decision, state in [('review', 'review'), ('accept', 'accepted')]:
            token = self.form_token(route, '//form[@class="bb-panel"]')
            result = self.url_open(route, data=dict(csrf_token=token, decision=decision),
                                   allow_redirects=False)
            self.assertEqual(result.status_code, 303)
            row.invalidate_recordset()
            self.assertEqual(row.state, state)
        self.assertEqual(row.reviewer_id, admin)

    def test_portal_denied_admin(self):
        for path in ('/admin', f'/admin/users/{self.writer.partner_id.id}', '/admin/review/1/file'):
            self.assertEqual(self.url_open(path, allow_redirects=False).status_code, 403)

    def test_signed_in_navigation(self):
        title = self.env['bay.title'].create(dict(name='Navigation test', synopsis='Test', published=True))
        detail = f'/BingeBay/title/{title.id}'
        for path in ('/BingeBay', detail, '/BingeBay/plans', '/BingeBay/creators',
                     '/BingeBay/submit/script', '/BingeBay/submit/film', '/BingeBay/me',
                     '/shop/cart', '/my'):
            with self.subTest(path=path):
                response = self.url_open(path, allow_redirects=False)
                self.assertEqual(response.status_code, 200, path)
                tree = html.fromstring(response.content)
                self.assertFalse(tree.xpath('//a[@href="/admin"]'))
                if path == '/BingeBay/me':
                    for anchor in ('saved', 'works', 'earnings'):
                        self.assertTrue(tree.xpath('//*[@id=$anchor]', anchor=anchor))
                if '/submit/' in path:
                    self.assertTrue(tree.xpath('//form[@action=$path]', path=path))

        token = self.form_token(detail, f'//form[@action="/BingeBay/save/{title.id}"]')
        saved = self.url_open(f'/BingeBay/save/{title.id}', data={'csrf_token': token})
        self.assertEqual(saved.status_code, 200)
        self.assertIn('Remove from watchlist', saved.text)
        self.assertIn(detail, self.url_open('/BingeBay/me').text)
        admin = self.env.ref('base.user_admin')
        self.authenticate(admin.login, 'admin')
        for tab in ('queue', 'scripts', 'shorts', 'films', 'accepted', 'all', 'users'):
            with self.subTest(tab=tab):
                response = self.url_open('/admin?tab=' + tab, allow_redirects=False)
                self.assertEqual(response.status_code, 200)
                self.assertIn('BingeBay Admin', response.text)
        history = self.url_open(f'/admin/users/{self.writer.partner_id.id}')
        self.assertEqual(history.status_code, 200)
        self.assertIn(title.name, history.text)

    def test_short_film_revision_link(self):
        path = '/BingeBay/submit/film'
        data = dict(name='Test short film', kind='short', language='Arabic',
                    synopsis='A letter arrives.', minutes='5', consent='on')
        for revision in (False, True):
            form_path = path
            if revision:
                form_path += f'?revision={row.id}'
                self.assertIn(form_path, self.url_open('/BingeBay/me').text)
                data['revision'] = str(row.id)
            data['csrf_token'] = self.form_token(form_path, '//form[@class="bb-work"]')
            result = self.url_open(path, data=data, files={
                'work': ('short.mp4', b'0000ftypisom', 'video/mp4')
            }, allow_redirects=False)
            self.assertEqual(result.status_code, 303)
            self.env.invalidate_all()
            row = self.env['bay.submission'].search([('partner_id', '=', self.writer.partner_id.id)])
            self.assertEqual(len(row), 1)
            self.assertEqual(row.state, 'resubmitted' if revision else 'submitted')
            admin = self.env.ref('base.user_admin')
            self.authenticate(admin.login, 'admin')
            route = f'/admin/review/{row.id}'
            self.assertIn(route, self.url_open('/admin?tab=shorts&q=Test').text)
            for action in (('review', 'rights', 'accept') if revision else ('review', 'revision')):
                token = self.form_token(route, '//form[@class="bb-panel"]')
                result = self.url_open(route, data=dict(csrf_token=token, decision=action,
                                       feedback='Check ending'), allow_redirects=False)
                self.assertEqual(result.status_code, 303)
            row.invalidate_recordset()
            self.assertEqual(row.state, 'accepted' if revision else 'revision')
            self.authenticate(self.writer.login, self.writer.login)
