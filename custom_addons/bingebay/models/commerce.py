from .policy import paid, term
from odoo import api, fields, models, Command
from odoo.exceptions import ValidationError
from .catalog import OFFERS


class ViewingPass(models.Model):
    _name = 'bay.pass'
    _description = 'Paid viewing entitlement'
    _rec_name = 'line_id'
    _order = 'start desc'

    partner_id = fields.Many2one('res.partner', required=True, index=True, ondelete='restrict')
    line_id = fields.Many2one('sale.order.line', required=True, ondelete='restrict')
    order_name = fields.Char(related="line_id.order_id.name")
    offer_name = fields.Char(related="line_id.product_id.name")
    transaction_id = fields.Many2one('payment.transaction', required=True, ondelete='restrict')
    kind = fields.Selection(OFFERS, required=True)
    title_id = fields.Many2one('bay.title', ondelete='restrict')
    included = fields.Many2many('bay.title')
    start = fields.Datetime(required=True)
    end = fields.Datetime()
    revoked = fields.Boolean()
    canceled = fields.Boolean(string='Ending at term')
    revenue = fields.Float()
    renewal = fields.Boolean()
    _unique = models.Constraint('UNIQUE(line_id)', 'Line already delivered.')

    @api.model
    def _library(self, partner):
        now = fields.Datetime.now()
        return self.search([('partner_id', '=', partner.id), ('revoked', '=', False),
                            ('start', '<=', now), '|', ('end', '=', False), ('end', '>', now)])

    def _revoke(self):
        self.write({'revoked': True})
        self.env['bay.royalty'].search([('pass_id', 'in', self.ids)]).write({'reversed': True})

    def action_revoke(self):
        self.check_access('read')
        if not self.env.user.has_group('bingebay.finance'):
            raise ValidationError('Finance only.')
        self.sudo()._revoke()

    @api.model
    def _deliver(self, order, tx):
        """Snapshot access and net line value once, even on repeated post-processing."""
        if tx.state != "done":
            return
        order.lock_for_update()
        if tx.operation == 'refund':
            if order not in tx.source_transaction_id.sale_order_ids:
                return
            self.search([('line_id.order_id', '=', order.id)])._revoke()
            return
        if (tx.currency_id != order.currency_id
                or not paid(tx.state, order.state, order.amount_total, tx.currency_id.compare_amounts(tx.amount, order.amount_total))
                or tx.sale_order_ids != order or tx.operation == 'validation'
                or any(c.state == 'done' and c.operation == 'refund' for c in tx.child_transaction_ids)):
            return
        now = fields.Datetime.now()
        for line in order.order_line.filtered('product_id'):
            offer = self.env['bay.offer'].search([('product_id', '=', line.product_id.id)])
            if not offer or self.search_count([('line_id', '=', line.id)]):
                continue
            if not offer._sellable() or line.product_uom_qty != 1 or line.price_subtotal <= 0:
                continue
            prior = self.browse()
            if offer.kind in ('month', 'year'):
                prior = self.search([('partner_id', '=', order.partner_id.id), ('revoked', '=', False),
                                     ('line_id.product_id', '=', line.product_id.id)], order='end desc', limit=1)
            renewal = bool(prior)
            start, end = term(offer.kind, now, offer.hours, prior.end)
            company = order.company_id
            revenue = order.currency_id._convert(line.price_subtotal, company.currency_id, company, now.date())
            grant = self.create(dict(partner_id=order.partner_id.id, line_id=line.id, transaction_id=tx.id,
                                     kind=offer.kind, title_id=offer.title_id.id, included=[Command.set(offer.included.ids)],
                                     start=start, end=end, renewal=renewal, revenue=revenue))
            agreement = offer.title_id.submission_id
            if agreement and agreement._licensed():
                self.env['bay.royalty'].create(dict(pass_id=grant.id, agreement_id=agreement.id,
                    rate=agreement.rate, amount=company.currency_id.round(revenue * agreement.rate / 100)))


class Payment(models.Model):
    _inherit = 'payment.transaction'

    def _post_process(self):
        result = super()._post_process()
        for tx in self.sudo().filtered(lambda t: t.state == 'done'):
            orders = tx.source_transaction_id.sale_order_ids if tx.operation == 'refund' else tx.sale_order_ids
            for order in orders:
                self.env['bay.pass'].sudo()._deliver(order, tx)
        return result


class Order(models.Model):
    _inherit = 'sale.order'
    bay_abandoned = fields.Datetime(copy=False, groups='bingebay.finance')

    def _action_cancel(self):
        result = super()._action_cancel()
        self.env['bay.pass'].sudo().search([('line_id.order_id', 'in', self.ids)])._revoke()
        return result

    @api.model
    def _capture_carts(self):
        products = self.env['bay.offer'].search([]).product_id
        carts = self.search([('is_abandoned_cart', '=', True), ('bay_abandoned', '=', False),
                             ('order_line.product_id', 'in', products.ids)])
        if carts:
            carts.write({'bay_abandoned': fields.Datetime.now()})

    def _is_cart_ready_for_payment(self):

        for line in self.order_line:
            offer = self.env['bay.offer'].sudo().search([('product_id', '=', line.product_id.id)])
            if offer and (line.product_uom_qty != 1 or not offer._sellable() or line.price_subtotal <= 0):
                self._add_alert("warning", "Choose one available, paid pass per offer.")
                return False
        return super()._is_cart_ready_for_payment()


class Royalty(models.Model):
    _name = 'bay.royalty'
    _description = 'Creator settlement'
    _rec_name = 'agreement_id'
    pass_id = fields.Many2one('bay.pass', required=True, ondelete='restrict')
    agreement_id = fields.Many2one('bay.submission', required=True, ondelete='restrict')
    partner_id = fields.Many2one(related='agreement_id.partner_id', store=True)
    revenue = fields.Float(related='pass_id.revenue')
    rate = fields.Float(required=True)
    amount = fields.Float(required=True)
    reversed = fields.Boolean()
    settlement = fields.Char(string='Settlement reference')
    _unique = models.Constraint('UNIQUE(pass_id)', 'Royalty already accrued.')

    def write(self, vals):
        if not self.env.su and vals.keys() - {'settlement'}:
            raise ValidationError('Only record a settlement reference.')
        return super().write(vals)
