from odoo import models, fields, api
from odoo.exceptions import UserError 

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    state = fields.Selection(
        selection_add=[('to_approve', 'Waiting Approval'), ('purchase', 'Purchase Order')], 
        ondelete={'to_approve': 'cascade'}
    )
    approval_line_ids = fields.One2many('purchase.approval.line', 'order_id', string="Approvals")
    created_by = fields.Many2one('res.users', string="Created By", default=lambda self: self.env.user)
    verified_by = fields.Many2one('res.users', string="Verified By")
    approved_by = fields.Many2one('res.users', string="Approved By")

    @api.onchange('partner_id')
    def _onchange_partner_id_approvers(self):
        if self.state in ['draft', 'sent']:
            approver_param = self.env['ir.config_parameter'].sudo().get_param('accu_purchase.purchase_approver_ids')
            if approver_param:
                approver_ids = [int(id.strip()) for id in approver_param.split(',') if id.strip()]
                lines = [(5, 0, 0)] 
                for index, uid in enumerate(approver_ids):
                    user = self.env['res.users'].browse(uid)
                    if user.exists():
                        lines.append((0, 0, {
                            'user_id': uid, 
                            'sequence': (index + 1) * 10,
                            'status': 'pending'
                        }))
                self.approval_line_ids = lines

    def action_confirm_customer(self):
        if not self.approval_line_ids:
            self._onchange_partner_id_approvers()

        if self.approval_line_ids:
            # Check for missing emails to prevent blank "To" fields in emails
            missing_email_users = self.approval_line_ids.filtered(lambda l: not l.user_id.email).mapped('user_id.name')
            if missing_email_users:
                raise UserError(
                    "The following approvers are missing email addresses: \n\n %s \n\n "
                    "Please update their user profiles before confirming." % ", ".join(missing_email_users)
                )

            self.write({'state': 'to_approve'})
            self.notify_approver()
        else:
            return self.button_confirm()

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})
        self.approval_line_ids.write({'status': 'pending', 'reason': False}) 
        self.message_post(body="Order reset to Draft. Approvals reset.")

    def notify_approver(self):
        #Sends email to the CURRENT pending approver in the sequence.
        if any(l.status == 'rejected' for l in self.approval_line_ids):
            return

        pending_lines = self.approval_line_ids.filtered(lambda l: l.status == 'pending').sorted('sequence')
        if pending_lines:
            next_line = pending_lines[0]
            if next_line.user_id.email:
                template = self.env.ref('accu_purchase_order_customization.email_template_purchase_approval', raise_if_not_found=False)
                if template:
                    #  define the recipient to override any Template errors
                    email_values = {
                        'email_to': next_line.user_id.email,
                        'recipient_ids': [(4, next_line.user_id.partner_id.id)]
                    }
                    template.sudo().send_mail(
                        next_line.id, 
                        force_send=True, 
                        email_values=email_values
                    )
class PurchaseApprovalLine(models.Model):
    _name = 'purchase.approval.line'
    _description = 'Purchase Approval Line'
    _order = 'sequence, id' 

    sequence = fields.Integer(string="Sequence", default=10)
    order_id = fields.Many2one('purchase.order', ondelete='cascade')
    user_id = fields.Many2one('res.users', string="Approver")
    status = fields.Selection([
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], default='pending')
    reason = fields.Text(string="Reject Reason")

    def action_approve(self):
        if self.user_id != self.env.user:
            raise UserError(f"Access Denied: Only {self.user_id.name} can approve this!")
        
        previous_lines = self.order_id.approval_line_ids.filtered(lambda l: l.sequence < self.sequence)
        if any(line.status != 'approved' for line in previous_lines):
            raise UserError("Sequence Error: Previous approvers have not finished.")
            
        self.write({'status': 'approved'})
        self.order_id.message_post(body=f"Approved by {self.env.user.name}.")
        
        if all(line.status == 'approved' for line in self.order_id.approval_line_ids):
            # Finally confirm moves the state to 'purchase' automatically
            self.order_id.button_confirm()
            return {'type': 'ir.actions.client', 'tag': 'reload'}
        else:
            self.order_id.notify_approver()

    def action_reject_wizard(self):
        if self.user_id != self.env.user:
            raise UserError(f"Access Denied: Only {self.user_id.name} can reject this!")
        return {
            'name': 'Reject Reason',
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_line_id': self.id}
        }