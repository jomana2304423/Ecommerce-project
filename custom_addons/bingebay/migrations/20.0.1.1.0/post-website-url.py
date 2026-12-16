"""Update only the original URLs on sites installed before the rebrand."""
from odoo import api


def migrate(cr, version):
    env = api.Environment(cr, api.SUPERUSER_ID, {})
    website = env.ref('base.default_website')
    if website.homepage_url == '/bay':
        website.homepage_url = '/BingeBay'
    menu = env.ref('bingebay.browse', raise_if_not_found=False)
    if menu and menu.url == '/bay':
        menu.url = '/BingeBay'
