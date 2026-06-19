from odoo import _, api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    terms_sale_config = fields.Boolean('Block Terms From Sale to Invoice',
                                       config_parameter='sale_invoice_seperate_terms_conditions.terms_sale_config'
                                       )

    sale_use_terms = fields.Boolean(
        string='Default Terms & Conditions',
        config_parameter='sale_invoice_seperate_terms_conditions.sale_use_terms')
    sale_terms = fields.Html(related='company_id.sale_terms', string=" Sales Terms & Conditions", readonly=False)
