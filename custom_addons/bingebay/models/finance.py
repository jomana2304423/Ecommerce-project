from collections import Counter, defaultdict
from datetime import datetime, time, timedelta

from dateutil.relativedelta import relativedelta
from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError
from .studio import choices
from .policy import results


class Expense(models.Model):
    _name = 'bay.expense'
    _description = 'Management expense in company currency'
    name = fields.Char(required=True)
    date = fields.Date(default=fields.Date.today, required=True)
    category = fields.Selection(choices('production hosting salaries licensing marketing processing software administration tax'), required=True)
    amount = fields.Float(required=True)
    production_id = fields.Many2one('bay.production', ondelete='restrict')
    posted = fields.Boolean()
    _valid = models.Constraint("CHECK(amount > 0 AND ((category='production') = (production_id IS NOT NULL)))",
                               'Use positive amounts and link production costs only to a project.')

    @api.model
    def dashboard(self, start=None, end=None):
        """UTC dates are inclusive in the UI. Service intervals are half-open."""
        if not self.env.user.has_group('bingebay.finance'):
            raise AccessError('Finance only.')
        today = fields.Date.today()
        start = fields.Date.to_date(start) if start else today.replace(day=1)
        end = fields.Date.to_date(end) if end else today
        if not start <= end <= today:
            raise ValidationError('Choose a period ending today or earlier.')
        lo = datetime.combine(start, time.min)
        hi = min(datetime.combine(end + timedelta(days=1), time.min), fields.Datetime.now())
        env = self.sudo().env

        def period(field):
            return [(field, '>=', lo), (field, '<', hi)]

        def share(a, b, left=lo, right=hi):
            return max(0, (min(b, right) - max(a, left)).total_seconds()) / (b-a).total_seconds()

        def distribution(model, key, domain):
            return {f'{model[4:].title()} · {k}': n for k, n in env[model]._read_group(domain, [key], ['__count'])}

        grants = env['bay.pass'].search([('revoked', '=', False)])
        sales = grants.filtered(lambda g: lo <= g.create_date < hi)
        direct = sales.filtered('title_id')
        plans = grants.filtered(lambda g: g.kind in ('month', 'year'))
        subs = sum(p.revenue * share(p.start, p.end) for p in plans)
        sponsors = env['bay.sponsor'].search([('state', 'in', ['active', 'completed']),
                                              ('start', '<=', end), ('end', '>=', start)])
        ads = sum(s.amount * share(datetime.combine(s.start, time.min),
                                    datetime.combine(s.end + timedelta(days=1), time.min)) for s in sponsors)
        intervals = [(p.start, p.end, p.revenue) for p in plans if p.start < hi and p.end > lo]
        intervals.extend((datetime.combine(s.start, time.min),
                          datetime.combine(s.end + timedelta(days=1), time.min), s.amount) for s in sponsors)
        purchases = sum(g.revenue for g in direct if g.kind == 'buy')
        rentals = sum(g.revenue for g in direct if g.kind == 'rent')
        total = subs + purchases + rentals + ads
        royalties = env['bay.royalty'].search([('pass_id', 'in', direct.ids), ('reversed', '=', False)])
        fees = sum(royalties.mapped('amount'))
        costs = dict(self._read_group([('posted', '=', True), ('date', '>=', start), ('date', '<=', end)],
                                      ['category'], ['amount:sum']))
        tax = costs.pop('tax', 0)
        expenses = sum(costs.values()) + fees
        profit, net, margin = results(total, expenses, tax)
        carts = env['sale.order'].search(period('bay_abandoned'))
        recovered = grants.filtered(lambda p: p.line_id.order_id in carts and p.create_date < hi)
        count = len(recovered.line_id.order_id)
        open_carts = carts.filtered(lambda c: c.state == 'draft')
        currency = env.company.currency_id
        potential = sum(c.currency_id._convert(c.amount_untaxed, currency, env.company, end) for c in open_carts)
        top = defaultdict(Counter)
        for p in sales:
            key = (p.line_id.product_id.display_name, p.title_id.name or 'Plan')
            top[key].update({'units': 1, p.kind: 1, 'value': p.revenue})
        active = plans.filtered(lambda p: p.start <= hi < p.end)
        projects = env['bay.production'].search([])
        metrics = {
            'Subscription revenue': subs, 'Purchases': purchases, 'Rentals': rentals,
            'Advertising': ads, 'Total revenue': total, 'Creator royalties': fees,
            'Production expenses': costs.get('production', 0), 'Expenses before tax': expenses,
            'Profit before tax': profit, 'Tax': tax, 'Net income': net, 'Margin %': margin,
            'Paid lines · net value': sum(sales.mapped('revenue')),
            'Sponsor balance · overlapping contracts': sum(s.amount-s.received for s in sponsors),
            'Abandoned cohort': len(carts), 'Still open': len(open_carts), 'Potential value': potential,
            'Recovered carts': count, 'Recovery %': count*100/len(carts) if carts else 0,
            'Recovered net sales': sum(recovered.mapped('revenue')),
            'Total subscribers through period': len(plans.filtered(lambda p: p.create_date < hi).partner_id),
            'Current · Originals': env['bay.title'].search_count([('published', '=', True), ('original', '=', True)]),
            'Current · production actuals': sum(projects.mapped('actual')),
            'Sponsored productions': len(sponsors.production_id),
            'Sponsorship agreements': len(sponsors),
            **distribution('bay.title', 'method', [('published', '=', True)]),
            **distribution('bay.title', 'origin', [('published', '=', True)]),
            'Active subscribers': len(active.partner_id), 'Active subscriptions': len(active),
            'Monthly active': len(active.filtered(lambda p: p.kind == 'month')),
            'Yearly active': len(active.filtered(lambda p: p.kind == 'year')),
            'Expired subscriptions': sum(p.end <= hi for p in plans),
            'Renewals sold': len(sales.filtered('renewal')),
            'Active rentals': sum(p.kind == 'rent' and p.start <= hi < p.end for p in grants),
            'Expired rentals': sum(p.kind == 'rent' and p.end <= hi for p in grants),
            'Current · production budgets': sum(projects.mapped('budget')),
            'Current · budget remaining': sum(projects.mapped('variance')),
            'Current · public sponsorships': len(env['bay.sponsor']._live()),
            **distribution('bay.production', 'state', []),
            **distribution('bay.submission', 'state', period('create_date')),
            **distribution('bay.submission', 'category', period('create_date')),
            **distribution('bay.title', 'kind', [('published', '=', True)]),
        }
        # Clip each month to the requested UTC interval. Avoid one query per month.
        monthly_costs = dict(self._read_group([
            ('posted', '=', True), ('date', '>=', start), ('date', '<=', end)
        ], ['date:month'], ['amount:sum']))
        monthly_sales = Counter()
        for grant in direct:
            monthly_sales[grant.create_date.date().replace(day=1)] += grant.revenue
        for fee in royalties:
            key = fee.pass_id.create_date.date().replace(day=1)
            monthly_costs[key] = monthly_costs.get(key, 0) + fee.amount
        trend = []
        month = start.replace(day=1)
        while month <= end:
            following = month + relativedelta(months=1)
            left = max(lo, datetime.combine(month, time.min))
            right = min(hi, datetime.combine(following, time.min))
            earned = monthly_sales[month]
            for a, b, amount in intervals:
                earned += amount * share(a, b, left, right)
            spent = monthly_costs.get(month, 0)
            trend.append([month.strftime('%Y-%m'), round(earned, 2), round(spent, 2), round(earned-spent, 2)])
            month = following
        return {'trend': trend, 'peak': max([1] + [max(row[1:3]) for row in trend]),
                'mix': [['Subscriptions', round(subs, 2)], ['Direct sales', round(purchases+rentals, 2)],
                        ['Advertising', round(ads, 2)]], 'total': max(total, 0.01),
                'currency': currency.name, 'metrics': [[key, round(val, 2)] for key, val in metrics.items()],
                'top': [[product, title, v['units'], v['buy'], v['rent'], round(v['value'], 2)]
                        for (product, title), v in sorted(top.items(), key=lambda pair: -pair[1]['units'])[:10]]}
