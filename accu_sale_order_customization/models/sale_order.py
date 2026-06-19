from odoo import models, api, _
from odoo.exceptions import ValidationError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):
        
        for order in self:
            # Check if the project_id field is empty
            if not order.project_id:
                raise ValidationError(_("You must select a Project before confirming the quotation!"))
        
        # If it passes the check, proceed with the normal confirm action
        return super(SaleOrder, self).action_confirm()