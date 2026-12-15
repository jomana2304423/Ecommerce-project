from datetime import timedelta

from odoo import Command, fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase
from odoo.tools import BinaryBytes


class TestBay(TransactionCase):
    def setUp(self):
        super().setUp()
        self.creator = self.env['res.partner'].create({'name': 'Test creator'})
        self.today = fields.Date.today()
        self.pdf = BinaryBytes(b'%PDF-1.4\n%%EOF')

    def submission(self, **kwargs):
        data = dict(name='Test script', partner_id=self.creator.id, category='script',
                    kind='movie', minutes=10, synopsis='A journey', language='Arabic',
                    style='Illustrated', consent=True, filename='work.pdf', work=self.pdf)
        return self.env['bay.submission'].create({**data, **kwargs})

    def test_revision_and_production(self):
        row = self.submission()
        with self.assertRaises(AccessError):
            row.write({'state': 'published'})
        row.action_submit()
        row.action_review()
        with self.assertRaises(ValidationError):
            row.action_revision()
        row.feedback = 'Expand the ending'
        row.action_revision()
        row.action_submit()
        row.action_review()
        row.action_accept()
        row.action_agreement()
        with self.assertRaises(ValidationError):
            row.action_sign()
        row.write(dict(start=self.today, end=self.today, contract=self.pdf, rights='Test'))
        row.action_sign()
        row.action_prepare()
        self.assertEqual(row.projects.writer_id, self.creator)
        self.assertEqual(row.titles.method, 'ai')
        with self.assertRaises(ValidationError):
            row.action_prepare()
        with self.assertRaises(ValidationError):
            row.action_publish()

    def test_ownership(self):
        row = self.submission(partner_id=self.env.user.partner_id.id)
        row.action_submit()
        with self.assertRaises(AccessError):
            row.action_review()
        with self.assertRaises(AccessError):
            row.with_user(self.env.ref('base.public_user')).read(['work'])

    def test_invalid_upload(self):
        with self.assertRaises(ValidationError):
            self.submission(work=BinaryBytes(b'wrong'))

    def test_film_rights(self):
        row = self.submission(category='film', filename='test.mp4', work=BinaryBytes(b'0000ftypisom'))
        row.action_submit()
        row.action_review()
        with self.assertRaises(ValidationError):
            row.action_accept()
        row.action_rights()
        row.action_accept()
        self.assertEqual(row.state, 'accepted')

    def test_sponsor(self):
        partner = self.env['bay.sponsor'].create(dict(name='Sponsor', partner_id=self.creator.id,
            start=self.today, end=self.today + timedelta(days=1), amount=100, placement='Home', public=True))
        self.assertNotIn(partner, partner._live())
        for _ in range(3):
            partner.action_next()
        self.assertIn(partner, partner._live())
        partner.public = False
        self.assertNotIn(partner, partner._live())

    def test_dashboard(self):
        model = self.env['bay.expense'].with_user(self.env.ref('base.user_admin'))
        with self.assertRaises(AccessError):
            model.with_user(self.env.ref('base.public_user')).dashboard()
        with self.assertRaises(ValidationError):
            model.dashboard(self.today, self.today - timedelta(days=1))
        before = dict(model.dashboard()['metrics'])
        model.create(dict(name='Test', category='hosting', amount=20, posted=True))
        after = dict(model.dashboard()['metrics'])
        self.assertAlmostEqual(before['Net income'] - after['Net income'], 20, delta=0.02)

    def offer(self, kind, title):
        product = self.env['product.product'].create({
            'name': 'Test ' + kind, 'type': 'service', 'list_price': 100,
            'is_published': True, 'invoice_policy': 'order',
        })
        values = {'kind': kind, 'product_id': product.id}
        if kind in ('month', 'year'):
            values['included'] = [Command.set(title.ids)]
        else:
            values['title_id'] = title.id
        return self.env['bay.offer'].create(values)

    def checkout(self, offer):
        # Isolate delivery from provider requests and outgoing order emails.
        order = self.env['sale.order'].create({
            'partner_id': self.creator.id,
            'order_line': [Command.create({
                'product_id': offer.product_id.id, 'product_uom_qty': 1, 'price_unit': 100,
            })],
        })
        order.action_confirm()
        tx = self.env['payment.transaction'].create({
            'provider_id': self.env.ref('payment.payment_provider_demo').id,
            'payment_method_id': self.env.ref('payment_demo.payment_method_demo').id,
            'operation': 'online_direct', 'partner_id': order.partner_id.id,
            'amount': order.amount_total, 'currency_id': order.currency_id.id,
            'sale_order_ids': [Command.set(order.ids)],
        })
        return order, tx

    def complete_demo_payment(self, tx):
        # TransactionCase rolls back synthetic Demo payments and refunds.
        self.assertEqual(tx.provider_code, 'demo')
        tx.with_context(payment_safe_write=True)._set_done()
        self.assertEqual(tx.state, 'done')

    def deliver(self, order, tx):
        passes = self.env['bay.pass'].sudo()
        passes._deliver(order, tx)
        return passes.search([('line_id.order_id', '=', order.id)])

    def test_rental_access(self):
        title = self.env['bay.title'].create(dict(name='Rental', synopsis='Test', published=True))
        order, tx = self.checkout(self.offer('rent', title))
        self.assertFalse(self.deliver(order, tx))
        self.complete_demo_payment(tx)
        grant = self.deliver(order, tx)
        self.assertEqual(grant.end - grant.start, timedelta(hours=48))
        self.assertTrue(title._allowed(self.creator))
        self.assertFalse(title._allowed(self.env.user.partner_id))
        title.published = False
        self.assertFalse(title._allowed(self.creator))
        title.published = True
        grant.write({'start': grant.start - timedelta(days=2), 'end': fields.Datetime.now()})
        self.assertFalse(title._allowed(self.creator))

    def test_plan_renewal(self):
        titles = self.env['bay.title'].create([
            dict(name=name, synopsis='Test', published=True) for name in ('Included', 'Excluded')
        ])
        plan = self.offer('month', titles[0])
        order, tx = self.checkout(plan)
        self.complete_demo_payment(tx)
        first = self.deliver(order, tx)
        self.assertTrue(titles[0]._allowed(self.creator))
        self.assertFalse(titles[1]._allowed(self.creator))
        order, tx = self.checkout(plan)
        self.complete_demo_payment(tx)
        second = self.deliver(order, tx)
        self.assertTrue(second.renewal)
        self.assertEqual(second.start, first.end)
        self.assertNotIn(second, second._library(self.creator))

    def test_purchase_royalty_and_refund(self):
        film = self.submission(category='film', filename='sample.mp4',
                               work=BinaryBytes(b'0000ftypisom'), partner_id=self.env['res.partner'].create(
                                   {'name': 'Film maker'}).id, rights='Distribution', contract=self.pdf,
                               start=self.today, end=self.today, rate=30)
        film.action_submit()
        film.action_review()
        film.action_rights()
        film.action_accept()
        film.action_agreement()
        film.action_sign()
        film.action_prepare()
        film.action_publish()
        order, tx = self.checkout(self.offer('buy', film.titles))
        self.complete_demo_payment(tx)
        grant = self.deliver(order, tx)
        self.assertEqual(len(grant), 1)
        self.assertFalse(grant.end)
        self.assertEqual(self.deliver(order, tx), grant)
        fee = self.env['bay.royalty'].search([('pass_id', '=', grant.id)])
        self.assertEqual(len(fee), 1)
        self.assertEqual(fee.partner_id, film.partner_id)
        self.assertEqual(fee.amount, order.company_id.currency_id.round(grant.revenue * .30))
        refund = tx._create_child_transaction(tx.amount, is_refund=True)
        self.complete_demo_payment(refund)
        self.deliver(order, refund)
        self.assertTrue(fee.reversed)
        self.assertTrue(grant.revoked)
        self.assertFalse(film.titles._allowed(self.creator))
