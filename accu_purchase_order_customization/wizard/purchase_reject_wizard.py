from odoo import models, fields

class PurchaseRejectWizard(models.TransientModel):
    _name = 'purchase.reject.wizard'
    _description = 'Reject Purchase Order'

    reason = fields.Text(string="Reason", required=True)
    line_id = fields.Many2one('purchase.approval.line')

    def action_reject_confirm(self):
        # Update the status and reason on the approval line
        self.line_id.write({
            'status': 'rejected',
            'reason': self.reason
        })
        
        # #  Notify via Chatter 
        # self.line_id.order_id.message_post(
        #     body=f"Order rejected by {self.line_id.user_id.name}.<br/><b>Reason:</b> {self.reason}",
        #     partner_ids=[self.line_id.order_id.user_id.partner_id.id] if self.line_id.order_id.user_id else []
        # )

        # Trigger the actual Email to the Buyer 
        template = self.env.ref('accu_purchase_order_customization.email_template_purchase_rejection', raise_if_not_found=False)
        if template:
            #  pass the rejection reason 
            email_values = {
                        'email_to': self.line_id.order_id.user_id.email,
                    }
            
            template.with_context(rejection_reason=self.reason).sudo().send_mail(
                self.line_id.order_id.id, 
                force_send=True,
                email_values=email_values
            )

      
        return {'type': 'ir.actions.client', 'tag': 'reload'}