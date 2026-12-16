from odoo import api, fields, models
from odoo.exceptions import ValidationError

KINDS = [('movie', 'Movie'), ('series', 'Series'), ('show', 'Show'), ('short', 'Short film'),
         ('documentary', 'Documentary'), ('animation', 'Animation'), ('cartoon', 'Cartoon')]
OFFERS = [('buy', 'Purchase'), ('rent', 'Rental'), ('month', 'Monthly'), ('year', 'Yearly')]


class Genre(models.Model):
    _name = 'bay.genre'
    _description = 'Genre'
    name = fields.Char(required=True)
    _unique = models.Constraint('UNIQUE(name)', 'Genre already exists.')


class Title(models.Model):
    _name = 'bay.title'
    _description = 'Streaming title'
    _order = 'featured desc, id desc'

    name = fields.Char(required=True)
    kind = fields.Selection(KINDS, required=True, default='movie')
    genres = fields.Many2many('bay.genre')
    synopsis = fields.Text(required=True)
    language = fields.Char(default='English')
    rating = fields.Char()
    minutes = fields.Integer()
    released = fields.Date()
    poster = fields.Image(max_width=1200, max_height=1800)
    media = fields.Binary(attachment=True, string='Private MP4')
    featured = fields.Boolean()
    original = fields.Boolean()
    method = fields.Selection([('ai', 'AI generated'), ('human', 'Traditional'), ('mixed', 'Mixed')], default='human', required=True)
    origin = fields.Selection([('house', 'In house'), ('licensed', 'Licensed'), ('film', 'Independent'), ('script', 'Writer')], default='house', required=True)
    submission_id = fields.Many2one('bay.submission', ondelete='restrict', copy=False)
    seasons = fields.One2many('bay.season', 'title_id')
    offers = fields.One2many('bay.offer', 'title_id')
    published = fields.Boolean(copy=False)
    _unique = models.Constraint('UNIQUE(submission_id)', 'Already linked to a title.')

    @api.constrains('submission_id', 'origin', 'published', 'method', 'original', 'minutes')
    def _validate_release(self):
        for title in self:
            source = title.submission_id.sudo()
            if (source.category or False) != (title.origin if title.origin in ('film', 'script') else False):
                raise ValidationError('Match the submission and origin.')
            if title.minutes < 0 or (title.origin == 'script' and title.method != 'ai'):
                raise ValidationError('Check duration and script production method.')
            if source and title.published and not title._available():
                raise ValidationError('Release from the submission with valid rights first.')

    def write(self, vals):
        if 'submission_id' in vals and any(t.submission_id and t.submission_id.id != vals['submission_id'] for t in self):
            raise ValidationError('A submission link is permanent.')
        return super().write(vals)

    def _available(self):
        self.ensure_one()
        source = self.submission_id.sudo()
        return self.published and (not source or (
            source.state == 'published' and source._licensed() and
            (not self.original or source.original_rights)))

    @api.model
    def _catalog(self, domain=None):
        return self.search([('published', '=', True)] + (domain or [])).filtered(lambda title: title._available())

    def _allowed(self, partner):
        self.ensure_one()
        return bool(partner and self._available() and self.env['bay.pass']._library(partner).filtered(
            lambda p: p.title_id == self or self in p.included))


class Season(models.Model):
    _name = 'bay.season'
    _description = 'Season'
    _order = 'number'
    name = fields.Char(required=True)
    title_id = fields.Many2one('bay.title', required=True, ondelete='cascade')
    number = fields.Integer(required=True, default=1)
    episodes = fields.One2many('bay.episode', 'season_id')
    _unique = models.Constraint('UNIQUE(title_id,number)', 'Duplicate season.')
    _positive = models.Constraint('CHECK(number>0)', 'Enter a positive season number.')


class Episode(models.Model):
    _name = 'bay.episode'
    _description = 'Episode'
    _order = 'season_id,number'
    name = fields.Char(required=True)
    season_id = fields.Many2one('bay.season', required=True, ondelete='cascade')
    number = fields.Integer(required=True, default=1)
    media = fields.Binary(attachment=True)
    published = fields.Boolean()
    _unique = models.Constraint('UNIQUE(season_id,number)', 'Duplicate episode.')
    _positive = models.Constraint('CHECK(number>0)', 'Enter a positive episode number.')


class Offer(models.Model):
    _name = 'bay.offer'
    _description = 'Digital offer'
    _rec_name = 'product_id'

    product_id = fields.Many2one('product.product', required=True, ondelete='restrict', domain="[('type','=','service')]")
    kind = fields.Selection(OFFERS, required=True)
    title_id = fields.Many2one('bay.title', ondelete='restrict')
    included = fields.Many2many('bay.title')
    hours = fields.Integer(default=48)
    benefits = fields.Text()
    _unique = models.Constraint('UNIQUE(product_id)', 'Use a distinct product per offer.')

    @api.constrains('kind', 'title_id', 'included', 'hours', 'product_id')
    def _validate(self):
        for item in self:
            plan = item.kind in ('month', 'year')
            if (item.product_id.type != 'service' or bool(item.included) != plan
                    or bool(item.title_id) == plan or (item.kind == 'rent' and item.hours <= 0)):
                raise ValidationError('Use a service, a plan catalog OR one title, and positive rental hours.')

    def _sellable(self):
        p = self.product_id
        return (p.active and p.sale_ok and p.website_published and p.type == 'service'
                and (self.title_id._available() if self.title_id else any(t._available() for t in self.included)))


class Favorite(models.Model):
    _name = 'bay.favorite'
    _description = 'Watchlist entry'
    _rec_name = 'title_id'
    partner_id = fields.Many2one('res.partner', required=True, ondelete='cascade')
    title_id = fields.Many2one('bay.title', required=True, ondelete='cascade')
    _unique = models.Constraint('UNIQUE(partner_id,title_id)', 'Already saved.')


class Play(models.Model):
    _name = 'bay.play'
    _description = 'Playback start reported by the website'
    _rec_name = 'title_id'
    _order = 'id desc'

    partner_id = fields.Many2one('res.partner', required=True, index=True, ondelete='cascade')
    title_id = fields.Many2one('bay.title', required=True, ondelete='cascade')
    episode_id = fields.Many2one('bay.episode', ondelete='cascade')
    episode_name = fields.Char(related="episode_id.name")
