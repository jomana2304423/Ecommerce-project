import uuid

from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError
from .catalog import KINDS


def choices(keys):
    return [(key, key.replace('_', ' ').title()) for key in keys.split()]


class Workflow(models.AbstractModel):
    _name = 'bay.workflow'
    _description = 'Controlled workflow'
    _initial = 'draft'
    _protected = {'state'}

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('state', self._initial) != self._initial:
                raise ValidationError('Start at the initial stage.')
            vals['state'] = self._initial
            for key in self._protected - {'state'}:
                vals[key] = False
        return super().create(vals_list)

    def write(self, vals):
        if self._protected.intersection(vals):
            raise AccessError('Use a workflow button.')
        return super().write(vals)

    def _step(self, allowed, target, **values):
        self.ensure_one()
        self.check_access('write')
        self.lock_for_update()
        if self.state not in allowed.split():
            raise ValidationError('Invalid transition.')
        return super(Workflow, self).write(dict(values, state=target))


class Submission(models.Model):
    _name = 'bay.submission'
    _inherit = 'bay.workflow'
    _description = 'Creator submission and rights agreement'
    _protected = {'state', 'reviewer_id', 'decision_at'}
    _order = 'id desc'

    name = fields.Char(required=True)
    reference = fields.Char(default=lambda self: 'BB-' + uuid.uuid4().hex[:12].upper(), readonly=True, copy=False)
    _unique = models.Constraint('UNIQUE(reference)', 'Duplicate reference.')
    partner_id = fields.Many2one('res.partner', required=True, ondelete='restrict')
    email = fields.Char(related='partner_id.email')
    phone = fields.Char(related='partner_id.phone')
    portfolio = fields.Char()
    category = fields.Selection(choices('script film'), required=True)
    kind = fields.Selection(KINDS, required=True)
    genre = fields.Char()
    synopsis = fields.Text(required=True)
    language = fields.Char(required=True)
    minutes = fields.Integer(required=True)
    seasons = fields.Integer()
    episodes = fields.Integer()
    style = fields.Char(string='AI visual style')
    vision = fields.Text(string='Creative direction, voice and resources')
    territories = fields.Char(string='Distribution request')
    consent = fields.Boolean()
    filename = fields.Char(required=True)
    work = fields.Binary(attachment=True, required=True)
    state = fields.Selection(choices('draft submitted review rights revision resubmitted rejected accepted agreement confirmed production ready published'), required=True, default='draft', copy=False)
    reviewer_id = fields.Many2one('res.users', readonly=True)
    assessment = fields.Text(string='Internal assessment')
    feedback = fields.Text(string='Feedback to creator')
    decision_at = fields.Datetime(readonly=True)
    rights = fields.Text(string='Signed rights and scope')
    contract = fields.Binary(attachment=True)
    start = fields.Date()
    end = fields.Date()
    rate = fields.Float(string='Creator percentage', default=30)
    original_rights = fields.Boolean(string='Originals designation permitted')
    projects = fields.One2many('bay.production', 'submission_id')
    titles = fields.One2many('bay.title', 'submission_id')
    _valid = models.Constraint('CHECK(rate BETWEEN 0 AND 100 AND (start IS NULL OR "end" IS NULL OR start <= "end"))', 'Invalid rate or agreement dates.')

    @api.constrains('category', 'kind', 'consent', 'minutes', 'seasons', 'episodes', 'style', 'work', 'filename')
    def _validate_work(self):
        for row in self.with_context(bin_size=False):
            if not row.consent or row.minutes <= 0 or (row.category == 'script' and not row.style):
                raise ValidationError('Consent, duration and script style are required.')
            if row.kind in ('series', 'show') and min(row.seasons, row.episodes) < 1:
                raise ValidationError('Provide season and episode counts.')
            data = row.work.content if row.work else b""
            script = row.category == 'script'
            if not (len(data) <= (8 if script else 40) * 1024**2 and (
                    row.filename.lower().endswith('.pdf') and data.startswith(b'%PDF-') and b'%%EOF' in data[-1024:]
                    if script else row.filename.lower().endswith('.mp4') and data[4:8] == b'ftyp')):
                raise ValidationError('Upload a PDF up to 8 MiB or finished MP4 up to 40 MiB.')

    def write(self, vals):
        for row in self:
            if {'reference', 'partner_id', 'category'} & vals.keys():
                raise AccessError('Submission ownership and type are permanent.')
            if row.state not in ('draft', 'revision') and vals.keys() - {
                    'feedback', 'assessment', 'rights', 'contract', 'start', 'end', 'rate', 'original_rights'}:
                raise ValidationError('Request revision before changing work.')
            if row.state in ('confirmed', 'production', 'ready', 'published') and vals.keys() - {'feedback', 'assessment'}:
                raise ValidationError('The signed terms are locked.')
        return super().write(vals)

    def _licensed(self):
        today = fields.Date.today()
        return bool(self.rights and self.with_context(bin_size=True).contract and self.start and self.end
                    and self.start <= today <= self.end)

    def _review(self, allowed, target):
        if target in ('accepted', 'rejected') and not (
                self.env.su or self.env.user.has_group('bingebay.group_admin')):
            raise AccessError('Only a BingeBay administrator can accept or reject submissions.')
        if self.env.user.partner_id == self.partner_id:
            raise AccessError('Creators cannot decide their own submission.')
        self._step(allowed, target, reviewer_id=self.env.uid, decision_at=fields.Datetime.now())

    def action_submit(self):
        self._step('draft revision', 'resubmitted' if self.state == 'revision' else 'submitted')

    def action_review(self):
        self._review('submitted resubmitted', 'review')

    def action_rights(self):
        if self.category != 'film':
            raise ValidationError('Only for films.')
        self._review('review', 'rights')

    def action_revision(self):
        if not (self.feedback or '').strip():
            raise ValidationError('Explain the changes.')
        self._review('review rights', 'revision')

    def action_reject(self):
        if not (self.feedback or '').strip():
            raise ValidationError('Give the creator a reason.')
        self._review('review rights', 'rejected')

    def action_accept(self):
        self._review('review' if self.category == 'script' else 'rights', 'accepted')

    def action_agreement(self):
        self._review('accepted', 'agreement')

    def action_sign(self):
        if not self._licensed():
            raise ValidationError('Attach the signed agreement, scope and current dates.')
        self._review('agreement', 'confirmed')

    def action_prepare(self):
        if not self._licensed():
            raise ValidationError('Check rights.')
        script = self.category == 'script'
        self._review('confirmed', 'production' if script else 'ready')
        if script:
            self.env['bay.production'].sudo().create({'submission_id': self.id})
        self.env['bay.title'].sudo().create({
            'name': self.name, 'submission_id': self.id, 'kind': self.kind, 'origin': self.category,
            'method': 'ai' if script else 'human', 'language': self.language, 'minutes': self.minutes,
            'synopsis': self.synopsis, 'media': False if script else self.with_context(bin_size=False).work,
        })

    def action_publish(self):
        title = self.sudo().titles
        if not self._licensed() or not title:
            raise ValidationError('Check title and rights.')
        episodic = self.kind in ('series', 'show')
        if not (any(e.published and e.with_context(bin_size=True).media for e in title.seasons.episodes)
                if episodic else title.with_context(bin_size=True).media):
            raise ValidationError('Add release media first.')
        self._review('production' if self.category == 'script' else 'ready', 'published')
        if self.category == 'script':
            self.sudo().projects._step('ready', 'published')
        title.write({'published': True, 'released': fields.Date.today()})


STAGES = 'planning storyboard assets scenes audio editing qa clearance ready'.split()


class Production(models.Model):
    _name = 'bay.production'
    _inherit = 'bay.workflow'
    _description = 'AI production'
    _initial = 'planning'
    _protected = {'state', 'previous'}
    submission_id = fields.Many2one('bay.submission', required=True, ondelete='restrict')
    _unique = models.Constraint('UNIQUE(submission_id)', 'One production per script.')
    name = fields.Char(related='submission_id.name')
    writer_id = fields.Many2one(related='submission_id.partner_id')
    style = fields.Char(related='submission_id.style')
    vision = fields.Text(related='submission_id.vision')
    producer_id = fields.Many2one('res.users')
    tools = fields.Text()
    notes = fields.Text()
    start = fields.Date()
    deadline = fields.Date()
    budget = fields.Float()
    costs = fields.One2many('bay.expense', 'production_id')
    actual = fields.Float(compute='_totals', compute_sudo=True)
    variance = fields.Float(compute='_totals', compute_sudo=True)
    state = fields.Selection(choices(' '.join(STAGES) + ' published hold canceled'), required=True, default='planning')
    previous = fields.Char()
    _valid = models.Constraint('CHECK(budget >= 0 AND start <= deadline)', 'Check dates and budget.')

    @api.depends('budget', 'costs.amount', 'costs.posted')
    def _totals(self):
        for row in self:
            row.actual = sum(row.costs.filtered('posted').mapped('amount'))
            row.variance = row.budget - row.actual

    def write(self, vals):
        if 'submission_id' in vals:
            raise AccessError('Production source cannot change.')
        return super().write(vals)

    def action_next(self):
        if self.state not in STAGES[:-1] or not self.submission_id.sudo()._licensed():
            raise ValidationError('Check production stage and rights.')
        self._step(self.state, STAGES[STAGES.index(self.state)+1])

    def action_hold(self):
        self._step(' '.join(STAGES), 'hold', previous=self.state)

    def action_resume(self):
        self._step('hold', self.previous, previous=False)

    def action_cancel(self):
        self._step(' '.join(STAGES) + ' hold', 'canceled')


class Sponsorship(models.Model):
    _name = 'bay.sponsor'
    _inherit = 'bay.workflow'
    _description = 'Sponsorship agreement'
    name = fields.Char(required=True, string='Public brand')
    partner_id = fields.Many2one('res.partner', required=True)
    production_id = fields.Many2one('bay.production')
    logo = fields.Image(max_width=400, max_height=200)
    public = fields.Boolean()
    placement = fields.Char(required=True)
    start = fields.Date(required=True)
    end = fields.Date(required=True)
    amount = fields.Float(required=True)
    received = fields.Float()
    state = fields.Selection(choices('draft review approved active completed'), default='draft', required=True)
    _valid = models.Constraint('CHECK(amount>0 AND received BETWEEN 0 AND amount AND start <= "end")', 'Invalid dates or amounts.')

    def write(self, vals):
        if any(s.state in ('approved', 'active', 'completed') for s in self) and vals.keys() - {'received', 'public'}:
            raise ValidationError('Approved terms are locked.')
        return super().write(vals)

    def action_next(self):
        steps = dict(draft='review', review='approved', approved='active', active='completed')
        if self.state not in steps or (self.state == 'approved' and fields.Date.today() > self.end):
            raise ValidationError('Closed or expired agreement.')
        if self.state == 'active' and self.end > fields.Date.today():
            raise ValidationError('Wait until the contract ends.')
        self._step(self.state, steps[self.state])

    @api.model
    def _live(self):
        today = fields.Date.today()
        return self.search([('state', '=', 'active'), ('public', '=', True), ('start', '<=', today), ('end', '>=', today)])
