from odoo import models, fields, api
from odoo.tools.mail import is_html_empty

class ResCompany(models.Model):
    _inherit = 'res.company'

    sale_terms = fields.Html(string="Sales Terms & Conditions")
