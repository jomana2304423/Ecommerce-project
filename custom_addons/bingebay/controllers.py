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

    @http.route(['/bay', '/bay/<path:rest>'], auth='public', website=True,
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

    @http.route('/BingeBay/media/<int:ident>/<int:episode>', auth='user', website=True)
    def media(self, ident, episode, **kw):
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
        stream = self.env['ir.binary'].sudo()._get_stream_from(item, 'media', filename='video.mp4', mimetype='video/mp4')
        response = stream.get_response(as_attachment=False)
        response.headers['Cache-Control'] = 'private, no-store'
        return response

    @http.route('/BingeBay/creators', auth='public', website=True)
    def hub(self, **kw):
        return self._render('hub')

    @http.route('/BingeBay/submit/<string:category>', auth='user', website=True, methods=['GET', 'POST'])
    def submit(self, category, revision='0', **post):
        if category not in ('script', 'film') or not revision.isdigit():
            raise NotFound()
        prior = self._mine('submission').filtered(lambda s: s.id == int(revision) and
                                                 s.category == category and s.state == 'revision')
        if int(revision) and not prior:
            raise NotFound()
        error = ''
        if request.httprequest.method == 'POST':
            try:
                upload = request.httprequest.files.get('work')
                if not upload or post.get('kind') not in dict(KINDS) or not post.get('consent'):
                    raise ValidationError('Select a format, attach your work and confirm your permission.')
                vals = {k: (post.get(k) or '').strip()[:5000] for k in
                        ('name', 'kind', 'genre', 'synopsis', 'language', 'style', 'vision', 'territories', 'portfolio')}
                if not all(vals[k] for k in ('name', 'language', 'synopsis')):
                    raise ValidationError('Enter a title, language and synopsis.')
                vals.update({k: int(post.get(k) or 0) for k in ('minutes', 'seasons', 'episodes')})
                if any(not 0 <= vals[k] <= 100000 for k in ('minutes', 'seasons', 'episodes')):
                    raise ValueError()
                vals.update(filename=secure_filename(upload.filename) or 'work', consent=True,
                            work=BinaryBytes(upload.read((8 if category == 'script' else 40) * 1024**2 + 1)))
                if not vals['work']:
                    raise ValidationError('File is empty.')
                with self.env.cr.savepoint():
                    if prior:
                        prior.write(vals)
                        row = prior
                    else:
                        row = self.env['bay.submission'].sudo().create(dict(vals, category=category,
                            partner_id=self.env.user.partner_id.id))
                    row.action_submit()
                return request.redirect('/BingeBay/me#works')
            except (ValidationError, ValueError) as exc:
                error = str(exc) if isinstance(exc, ValidationError) else 'Check numeric fields.'
        return self._render('submit', category=category, prior=prior, error=error)
