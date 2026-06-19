from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class AccountMoveRequestApprovalWizard(models.TransientModel):
    _name = "account.move.request.approval.wizard"
    _description = "Vendor Bill Request Approval Wizard"

    move_id = fields.Many2one("account.move", string="Move", required=True, readonly=True)
    allowed_approver_ids = fields.Many2many(
        "res.users",
        compute="_compute_allowed_approver_ids",
        string="Allowed Approvers",
    )
    approver_id = fields.Many2one(
        "res.users",
        string="Approver",
        domain="[('id', 'in', allowed_approver_ids)]",
    )

    def _get_configured_approvers(self, company):
        user_ids = self.env["ir.config_parameter"].sudo().get_param(
            f"accu_accounting_customizations.accounting_approval_user_ids.{company.id}",
            "",
        )
        ids_list = [int(user_id) for user_id in user_ids.split(",") if user_id]
        return self.env["res.users"].browse(ids_list)

    def _send_approval_email(self, move, user):
        if not user.partner_id.email:
            return
        base_url = self.env["ir.config_parameter"].sudo().get_param("web.base.url")
        record_url = f"{base_url}/web#id={move.id}&model=account.move&view_type=form"
        body_html = _(
            "<p>Approval is requested for <strong>%s</strong>.</p>"
            "<p><a href=\"%s\" class=\"btn btn-primary\" style=\"display:inline-block; padding:10px 18px;color:#ffffff; text-decoration:none; border-radius:4px;\">Open Record</a></p>"
        ) % (move.display_name, record_url)
        mail_values = {
            "subject": _("Approval Request - %s") % move.display_name,
            "body_html": body_html,
            "email_to": user.partner_id.email,
            "recipient_ids": [(6, 0, [user.partner_id.id])],
        }
        self.env["mail.mail"].sudo().create(mail_values).send()

    @api.depends("move_id")
    def _compute_allowed_approver_ids(self):
        for wizard in self:
            wizard.allowed_approver_ids = wizard._get_configured_approvers(wizard.move_id.company_id)

    def action_request_approval(self):
        self.ensure_one()
        if not self.approver_id:
            raise ValidationError(_("Please select an approver."))
        self.move_id.approval_line_ids = [
            (0, 0, {"approver_id": self.approver_id.id, "approval_status": "draft"})
        ]
        self.move_id.state = "waiting_approval"
        self._send_approval_email(self.move_id, self.approver_id)
        return {"type": "ir.actions.client", "tag": "reload"}


class AccountMoveRejectApprovalWizard(models.TransientModel):
    _name = "account.move.reject.approval.wizard"
    _description = "Reject Approval Wizard"

    move_id = fields.Many2one("account.move", string="Record", required=True, readonly=True)
    reason = fields.Text(string="Rejected Reason", required=True)

    def action_confirm_rejection(self):
        self.ensure_one()
        return self.move_id.action_reject_request(self.reason)
