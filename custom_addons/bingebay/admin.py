"""Staff pages use the logged-in user's ORM permissions throughout."""
from urllib.parse import urlencode

from werkzeug.exceptions import Forbidden, NotFound

from odoo import fields, http
from odoo.exceptions import AccessError, ValidationError
from odoo.http import request


class Admin(http.Controller):
    def _authorize(self):
        if not self.env.user.has_group('bingebay.group_admin') or not self.env.user._is_internal():
            raise Forbidden()

    def _page(self, section, **values):
        response = request.render('bingebay.admin', dict(values, section=section))
        response.headers['Cache-Control'] = 'private, no-store'
        return response

    def _submission(self, ident):
        self._authorize()
        row = self.env['bay.submission'].search([('id', '=', ident)], limit=1)
        if not row:
            raise NotFound()
        return row

    @http.route('/admin', auth='user', website=True, sitemap=False, methods=['GET'])
    def index(self, tab='queue', q='', offset='0', **kw):
        self._authorize()
        q = q.strip()[:100]
        if not offset.isdecimal() or len(offset) > 7:
            raise NotFound()
        offset = int(offset)
        pending = [('state', 'in', ['submitted', 'resubmitted', 'review', 'rights'])]
        filters = {
            'queue': pending, 'scripts': [('category', '=', 'script')],
            'films': [('category', '=', 'film')], 'shorts': [('category', '=', 'film'), ('kind', '=', 'short')],
            'accepted': [('state', 'in', ['accepted', 'agreement', 'confirmed', 'production', 'ready', 'published'])],
            'all': [], 'users': [],
        }
        if tab not in filters:
            raise NotFound()
        submissions = self.env['bay.submission']
        if tab == 'users':
            model = self.env['res.partner']
            domain = [('user_ids', '!=', False)]
            if q:
                domain += ['|', ('name', 'ilike', q), ('email', 'ilike', q)]
        else:
            model = submissions
            domain = list(filters[tab])
            if q:
                domain += ['|', '|', ('name', 'ilike', q), ('reference', 'ilike', q),
                           ('partner_id.name', 'ilike', q)]
        rows = model.search(domain, offset=offset, limit=26, order='id desc')

        def link(start):
            return '/admin?' + urlencode(dict(tab=tab, q=q, offset=start))

        return self._page('index', rows=rows[:25], tab=tab, query_text=q,
                          pending=submissions.search_count(pending),
                          previous_url=link(max(0, offset-25)) if offset else '',
                          next_url=link(offset+25) if len(rows) > 25 else '')

    @http.route('/admin/users/<int:ident>', auth='user', website=True, sitemap=False, methods=['GET'])
    def history(self, ident, **kw):
        self._authorize()
        partner = self.env['res.partner'].search([('id', '=', ident)], limit=1)
        if not partner:
            raise NotFound()
        domain = [('partner_id', '=', ident)]
        works = self.env['bay.submission'].search(domain, order='id desc')
        if not partner.user_ids and not works:
            raise NotFound()
        return self._page('history', customer=partner, works=works,
                          grants=self.env['bay.pass'].search(domain, order='id desc'),
                          favorites=self.env['bay.favorite'].search(domain, order='id desc'),
                          plays=self.env['bay.play'].search(domain, order='id desc', limit=100),
                          now=fields.Datetime.now())

    @http.route('/admin/review/<int:ident>', auth='user', website=True, sitemap=False,
                methods=['GET', 'POST'])
    def review(self, ident, **kw):
        row = self._submission(ident)
        message = ''
        if request.httprequest.method == 'POST':
            data = request.httprequest.form
            actions = {'review': row.action_review, 'rights': row.action_rights,
                       'accept': row.action_accept, 'reject': row.action_reject,
                       'revision': row.action_revision}
            choice = data.get('decision')
            if choice not in actions:
                raise NotFound()
            feedback = data.get('feedback', '').strip()[:4000]
            try:
                with self.env.cr.savepoint():
                    row.lock_for_update()
                    if row.partner_id == self.env.user.partner_id:
                        raise AccessError('You cannot review your own work.')
                    if choice in ('reject', 'revision') and not feedback:
                        raise ValidationError('Enter a reason for the creator.')
                    if choice in ('accept', 'reject', 'revision'):
                        row.write({'feedback': feedback})
                    actions[choice]()
                return request.redirect('/admin/review/%d' % row.id)
            except (ValidationError, AccessError) as exc:
                message = str(exc)
        return self._page('review', work=row, review_error=message)

    @http.route('/admin/review/<int:ident>/file', auth='user', website=True,
                sitemap=False, methods=['GET'])
    def download(self, ident, **kw):
        row = self._submission(ident)
        stream = self.env['ir.binary']._get_stream_from(row, 'work', filename=row.filename,
                                                        mimetype='application/octet-stream')
        response = stream.get_response(as_attachment=True)
        response.headers['Cache-Control'] = 'private, no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response
