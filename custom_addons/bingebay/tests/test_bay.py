from datetime import timedelta

from odoo import fields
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
