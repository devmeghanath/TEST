from odoo import _, api, fields, models
from odoo.tools import (
    is_html_empty,

)

from odoo.tools.mail import html_keep_url


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _create_invoices(self, grouped=False, final=False, date=None):
        # Call the parent method to create invoices
        account_invoice = super(SaleOrder, self)._create_invoices(grouped, final, date)

        block_sale_terms = self.env['ir.config_parameter'].sudo().get_param(
            'sale_invoice_seperate_terms_conditions.terms_sale_config'
        )
        if block_sale_terms:
            for invoice in account_invoice:  # Use 'account_invoice' (singular) to iterate
                # Ensure the invoice has valid move_type, partner_id, and company_id
                if invoice.is_sale_document(include_receipts=True):
                    # Call the `_compute_narration` method of the `account.move` model
                    invoice._compute_narration()

        return account_invoice

    @api.depends('partner_id')
    def _compute_note(self):
        # Call the original method using super
        super(SaleOrder, self)._compute_note()

        sale_use_terms = self.env['ir.config_parameter'].sudo().get_param(
            'sale_invoice_seperate_terms_conditions.sale_use_terms'
        )
        if not sale_use_terms:
            return
        for order in self:
            order = order.with_company(order.company_id)
            order.note = order.env.company.sale_terms
