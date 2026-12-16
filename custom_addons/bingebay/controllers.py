from werkzeug.exceptions import NotFound
from werkzeug.utils import secure_filename

from odoo import http, fields
from odoo.http import request
from odoo.exceptions import ValidationError
from odoo.tools import BinaryBytes
from odoo.addons.website_sale.models.website import CART_SESSION_CACHE_KEY
from .models.catalog import KINDS


class Bay(http.Controller):
    """No portal ACL on the underlying models. Resolve ownership before rendering."""

    def _mine(self, model):
        return self.env['bay.' + model].sudo().search([('partner_id', '=', self.env.user.partner_id.id)])

    def _title(self, ident):
        title = self.env['bay.title'].sudo()._catalog([('id', '=', ident)])
        if not title:
            raise NotFound()
        return title

    def _render(self, page, **values):
        values.update(kinds=KINDS, page=page, money=self.env.company.currency_id.name)
        return request.render('bingebay.site', values)

    @http.route(['/bay', '/bay/<path:rest>', '/bingebay', '/bingebay/<path:rest>'], auth='public', website=True,
                methods=['GET'], sitemap=False)
    def legacy_url(self, rest='', **kwargs):
        """Keep existing bookmarks and query strings working."""
        from urllib.parse import quote
        target = '/BingeBay' + ('/' + quote(rest) if rest else '')
        query = request.httprequest.query_string.decode('ascii', errors='ignore')
        return request.redirect(target + ('?' + query if query else ''), code=301)

    @http.route('/BingeBay', auth='public', website=True)
    def catalog(self, q='', kind='', genre='', **kw):
        domain = [('name', 'ilike', q[:100])] if q else []
        if kind == 'original':
            domain.append(('original', '=', True))
        elif kind:
            domain.append(('kind', '=', kind))
        if genre.isdigit():
            domain.append(('genres', 'in', [int(genre)]))
        titles = self.env['bay.title'].sudo()._catalog(domain)
        return self._render('catalog', titles=titles, q=q, kind=kind, genre=genre,
                            genres=self.env['bay.genre'].sudo().search([]),
                            sponsors=self.env['bay.sponsor'].sudo()._live())

    @http.route('/BingeBay/title/<int:ident>', auth='public', website=True)
    def title(self, ident, **kw):
        title = self._title(ident)
        user = self.env.user
        return self._render('detail', title=title.name, current_title=title, offers=title.offers.filtered(lambda offer: offer._sellable()),
                            saved=not user._is_public() and title in self._mine('favorite').title_id,
                            allowed=not user._is_public() and title._allowed(user.partner_id))

    @http.route('/BingeBay/plans', auth='public', website=True)
    def plans(self, **kw):
        offers = self.env['bay.offer'].sudo().search([('kind', 'in', ['month', 'year'])]).filtered(lambda offer: offer._sellable())
        return self._render('plans', offers=offers)

    @http.route(['/BingeBay/cart/<int:ident>', '/bay/cart/<int:ident>'], auth='user', website=True, methods=['POST'])
    def cart(self, ident, **kw):
        offer = self.env['bay.offer'].sudo().browse(ident).exists()
        if not offer or not offer._sellable() or not offer.product_id._is_add_to_cart_allowed():
            raise NotFound()
        cart = request.cart or self.env.website._create_cart()
        cart._check_not_partially_paid()
        if offer.product_id not in cart.order_line.product_id:
            cart._cart_add(offer.product_id.id, 1)
        return request.redirect('/shop/cart')

    @http.route(['/BingeBay/save/<int:ident>', '/bay/save/<int:ident>'], auth='user', website=True, methods=['POST'])
    def save(self, ident, **kw):
        title = self._title(ident)
        entry = self._mine('favorite').filtered(lambda f: f.title_id == title)
        if entry:
            entry.unlink()
        else:
            self.env['bay.favorite'].sudo().create({'partner_id': self.env.user.partner_id.id, 'title_id': ident})
        return request.redirect('/BingeBay/title/%s' % ident)

    @http.route('/BingeBay/me', auth='user', website=True)
    def account(self, **kw):
        who = self.env.user.partner_id
        passes = self.env['bay.pass'].sudo()._library(who)
        carts = self.env['sale.order'].sudo().search([('partner_id', '=', who.id),
            ('website_id', '=', self.env.website.id), ('state', '=', 'draft'), ('bay_abandoned', '!=', False)])
        return self._render('me', library=(passes.title_id | passes.included).filtered(lambda title: title._available()),
            saved=self._mine('favorite').title_id.filtered(lambda title: title._available()), grants=self._mine('pass'),
            works=self._mine('submission'), earnings=self._mine('royalty'), carts=carts, now=fields.Datetime.now())

    @http.route(['/BingeBay/resume/<int:ident>', '/bay/resume/<int:ident>'], auth='user', website=True, methods=['POST'])
    def resume(self, ident, **kw):
        cart = self.env['sale.order'].sudo().browse(ident).exists()
        if (not cart or cart.partner_id != self.env.user.partner_id or not cart.bay_abandoned
                or cart.website_id != self.env.website or cart.state != 'draft' or cart._is_partially_paid()
                or cart.get_portal_last_transaction().state in ('pending', 'authorized', 'done')):
            raise NotFound()
        request.session[CART_SESSION_CACHE_KEY] = cart.id
        request.session['website_sale_cart_quantity'] = cart.cart_quantity
        return request.redirect('/shop/cart')

    @http.route(['/BingeBay/end/<int:ident>', '/bay/end/<int:ident>'], auth='user', website=True, methods=['POST'])
    def cancel(self, ident, **kw):
        grant = self._mine('pass').filtered(lambda g: g.id == ident and g.kind in ('month', 'year'))
        if not grant:
            raise NotFound()
        grant.canceled = True
        return request.redirect('/BingeBay/me')

    def _playable(self, ident, episode):
        title = self._title(ident)
        if not title._allowed(self.env.user.partner_id):
            raise NotFound()
        item = title
        if episode:
            item = title.seasons.episodes.filtered(lambda e: e.id == episode and e.published)
        elif title.kind in ('series', 'show'):
            raise NotFound()
        if not item or not item.with_context(bin_size=True).media:
            raise NotFound()
        return item

    @http.route('/BingeBay/playing/<int:ident>/<int:episode>', auth='user', website=True,
                methods=['POST'], sitemap=False)
    def playing(self, ident, episode, **kw):
        self._playable(ident, episode)
        partner = self.env.user.partner_id
        plays = self.env['bay.play'].sudo()
        recent = plays.search_count([
            ('partner_id', '=', partner.id), ('title_id', '=', ident),
            ('episode_id', '=', episode or False),
            ('create_date', '>=', fields.Datetime.subtract(fields.Datetime.now(), minutes=5)),
        ], limit=1)
        if not recent:
            plays.create({'partner_id': partner.id, 'title_id': ident, 'episode_id': episode or False})
        return request.make_response('', status=204)

    @http.route('/BingeBay/media/<int:ident>/<int:episode>', auth='user', website=True)
    def media(self, ident, episode, **kw):
        item = self._playable(ident, episode)
        stream = self.env['ir.binary'].sudo()._get_stream_from(item, 'media', filename='video.mp4', mimetype='video/mp4')
        response = stream.get_response(as_attachment=False)
        response.headers['Cache-Control'] = 'private, no-store'
        return response

    @http.route('/BingeBay/creators', auth='public', website=True)
    def hub(self, **kw):
        return self._render('hub')

    @http.route('/BingeBay/submit/script', auth='user', website=True,
                methods=['GET', 'POST'], sitemap=False)
    def submit_script(self, **kw):
        return self._submission_form('script')

    @http.route('/BingeBay/submit/film', auth='user', website=True,
                methods=['GET', 'POST'], sitemap=False)
    def submit_film(self, **kw):
        return self._submission_form('film')

    def _submission_form(self, category):
        # New submissions have no revision. Only a supplied ID requires an owner lookup.
        incoming = request.httprequest
        source = incoming.form if incoming.method == 'POST' else incoming.args
        revision = source.get('revision') or '0'
        if len(revision) > 10 or not revision.isascii() or not revision.isdecimal():
            raise NotFound()
        revision_id = int(revision)
        if revision_id > 2147483647:
            raise NotFound()
        partner = self.env.user.partner_id
        submissions = self.env['bay.submission'].sudo()
        prior = submissions.browse()
        if revision_id:
            prior = submissions.search([
                ('id', '=', revision_id), ('partner_id', '=', partner.id),
                ('category', '=', category), ('state', '=', 'revision'),
            ], limit=1)
            if not prior:
                raise NotFound()

        keys = ('name', 'kind', 'genre', 'synopsis', 'language', 'portfolio',
                'minutes', 'seasons', 'episodes', 'style', 'vision', 'territories')
        values = {key: (prior[key] or '') if prior else '' for key in keys}
        error = ''
        if request.httprequest.method == 'POST':
            # Use only submitted form fields. Never accept ownership or review fields.
            form = request.httprequest.form
            values = {key: form.get(key, '').strip()[:5000] for key in keys}
            upload = request.httprequest.files.get('work')
            try:
                if not upload or values['kind'] not in dict(KINDS) or not form.get('consent'):
                    raise ValidationError('Select a format, attach your work and confirm your permission.')
                if not all(values[key] for key in ('name', 'language', 'synopsis')):
                    raise ValidationError('Enter a title, language and synopsis.')
                vals = dict(values)
                for key in ('minutes', 'seasons', 'episodes'):
                    vals[key] = int(values[key] or 0)
                    if not 0 <= vals[key] <= 100000:
                        raise ValueError()
                if vals['kind'] in ('series', 'show') and min(vals['seasons'], vals['episodes']) < 1:
                    raise ValidationError('Enter the number of seasons and episodes.')
                limit = (8 if category == 'script' else 40) * 1024**2
                data = upload.read(limit + 1)
                if not data or len(data) > limit:
                    raise ValidationError('Choose a non-empty file within the displayed size limit.')
                filename = secure_filename(upload.filename)
                extension = '.pdf' if category == 'script' else '.mp4'
                # Preserve the extension when sanitizing a non-Latin filename.
                if upload.filename.lower().endswith(extension) and not filename.lower().endswith(extension):
                    filename = 'submission' + extension
                vals.update(filename=filename, consent=True, work=BinaryBytes(data))
                with self.env.cr.savepoint():
                    if prior:
                        prior.write(vals)
                        row = prior
                    else:
                        row = submissions.create(dict(vals, category=category, partner_id=partner.id))
                    row.action_submit()
                return request.redirect('/BingeBay/me#works')
            except (ValidationError, ValueError) as exc:
                error = str(exc) if isinstance(exc, ValidationError) else 'Check numeric fields.'
        return self._render('submit', work_type=category, revision_id=revision_id,
                            submission_values=values, submission_error=error)
