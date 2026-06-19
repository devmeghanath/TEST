from odoo import _, api, fields, models
from datetime import timedelta
from odoo.exceptions import ValidationError
from lxml import etree

APPROVAL_MOVE_TYPES = ("out_receipt", "in_receipt")

class AccountMove(models.Model):
    _inherit = 'account.move'


    # invoice_approved_date = fields.Date(string='Invoice Approved Date',)
    post_datetime = fields.Datetime(string='Posted Datetime', copy=False)
    # is_editing_restricted = fields.Boolean(string='Is Editing Restricted', default=False,
    #                                        compute='_compute_is_editing_restricted')
    is_editing_blocked = fields.Boolean(string='Is Editing Blocked', default=False,
                                        compute='_compute_is_editing_blocked')

    # purchase bill received date
    purchase_bill_received_date = fields.Datetime(string='Purchase Bill Received Date', )
    is_booking_restricted = fields.Boolean(string='Is Booking Restricted', default=False,
                                           compute='_compute_is_booking_restricted')


    is_editing_restricted_for_user = fields.Boolean(
        string="Editing Restricted for Current User",
        compute='_compute_is_editing_restricted_for_user',
        compute_sudo=False,  # CRITICAL: must run as current user, not sudo
    )

    @api.depends('is_editing_blocked')
    def _compute_is_editing_restricted_for_user(self):
        is_approver = self.env.user.has_group(
            'accu_accounting_customizations.group_accounting_restriction_approval'
        )
        for move in self:
            move.is_editing_restricted_for_user = (
                move.is_editing_blocked and not is_approver
            )
    

    def _compute_is_booking_restricted(self):
        # after 24 hours of purchase_bill_received_date then set is_booking_restricted to True
        for invoice in self:
            if invoice.purchase_bill_received_date and fields.Datetime.now() - invoice.purchase_bill_received_date > timedelta(
                    hours=24) and invoice.move_type in ('in_invoice', 'in_refund') and invoice.state != 'posted':
                invoice.is_booking_restricted = True
            else:
                invoice.is_booking_restricted = False

    def _compute_is_editing_blocked(self):
        for invoice in self:
            # blocking true if 1 week after post_datetime and invoice.move_type in ('entry')
            if invoice.post_datetime and fields.Datetime.now() - invoice.post_datetime > timedelta(
                    weeks=1) and invoice.state == 'posted':
                invoice.is_editing_blocked = True
            else:
                invoice.is_editing_blocked = False


    def action_post(self):
        for invoice in self:
            if invoice._is_approval_document() and invoice.state == 'waiting_approval' and not self.env.context.get(
                    'bypass_approval_post'):
                raise ValidationError(_("This record is waiting for approval."))
        res = super(AccountMove, self).action_post()
        for invoice in self:
            if invoice.move_type in ('in_invoice', 'in_refund', 'in_receipt'):
                if invoice.is_booking_restricted and not self.env.user.has_group('accu_accounting_customizations.group_accounting_restriction_approval'):
                    raise ValidationError(
                        "You cannot book this invoice as more than 24 hours have passed since purchase bill received date! only Restricted Transactions Approver can book this invoice")
            invoice.post_datetime = fields.Datetime.now()
        return res

    def button_draft(self):
        for rec in self:
            #if editing blocked only the Restricted Transactions Approver can move the invoice to draft
            if rec.is_editing_blocked and not self.env.user.has_group('accu_accounting_customizations.group_accounting_restriction_approval'):
                raise ValidationError("You cannot move this invoice to draft as it is edited and more than 1 week have passed since posting! only Restricted Transactions Approver can move this invoice to draft")

            if rec.approval_line_ids and rec.state == 'rejected':
                rec.approval_line_ids.unlink()
                rec.write({'state': 'draft'})
                return True
            else:
                if rec.approval_line_ids:
                    rec.approval_line_ids.unlink()
                return super(AccountMove, self).button_draft()


    def _get_view(self, view_id=None, view_type='form', **options):
        arch, view = super()._get_view(view_id=view_id, view_type=view_type, **options)

        if view_type == 'form':
            # Step 1: Ensure is_editing_restricted_for_user is in the arch
            # Check if it's already declared somewhere in the view
            existing_field = arch.xpath("//field[@name='is_editing_restricted_for_user']")
            if not existing_field:
                # Inject it as invisible into the first <sheet> or <form>
                sheet = arch.xpath("//sheet") or arch.xpath("//form")
                if sheet:
                    field_node = etree.Element('field')
                    field_node.set('name', 'is_editing_restricted_for_user')
                    field_node.set('invisible', '1')
                    sheet[0].insert(0, field_node)

            # Step 2: Apply readonly to all fields
            for node in arch.xpath("//field[@name!='is_editing_restricted_for_user']"):
                if node.xpath("ancestor::field"):
                    # Skip fields that are inside other fields (e.g. inline list/form views)
                    continue
                existing = node.get('readonly', '')
                if existing and existing != '0':
                    node.set('readonly', f"({existing}) or is_editing_restricted_for_user")
                else:
                    node.set('readonly', "is_editing_restricted_for_user")

            # Step 3: Apply readonly to buttons
            for node in arch.xpath("//button[@type='object']"):
                existing = node.get('readonly', '')
                if existing and existing != '0':
                    node.set('readonly', f"({existing}) or is_editing_restricted_for_user")
                else:
                    node.set('readonly', "is_editing_restricted_for_user")

        return arch, view


    # def write(self, vals):

    #     # keep only fields that actually have a value
    #     real_vals = {k: v for k, v in vals.items() if v}

    #     if real_vals:
    #         for move in self:
    #             # if (
    #             #         move.is_editing_restricted
    #             #         and not self.env.user.has_group('account.group_account_manager')
    #             # ):
    #             #     raise ValidationError(
    #             #         "You cannot edit this invoice as it is posted and more than 24 hours have passed since posting! Only account manager can edit this.")

    #             if move.is_editing_blocked and not self.env.user.has_group('accu_accounting_customizations.group_accounting_restriction_approval'):
    #                 raise ValidationError(
    #                     "You cannot edit this invoice as it is posted and more than 1 week has passed since posting! only Restricted Transactions Approver can edit this record")
    #     return super().write(vals)

    @api.depends('posted_before', 'state', 'journal_id', 'date', 'move_type', 'origin_payment_id')
    def _compute_name(self):
        for move in self:
            if move.state in ('waiting_approval', 'approved','rejected'):
                continue
            else:
                return super()._compute_name()


    state = fields.Selection(
        selection_add=[
            ('waiting_approval', 'Waiting for Approval'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),('posted',)
        ],
        ondelete={
            'waiting_approval': 'set default',
            'approved': 'set default',
            'rejected': 'set default',
        },
    )
    status_in_payment = fields.Selection(
        selection_add=[
            ('waiting_approval', 'Waiting for Approval'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ],
        ondelete={
            'waiting_approval': 'set null',
            'approved': 'set null',
            'rejected': 'set null',
        },
    )

    approval_line_ids = fields.One2many(
        "account.move.approval.line",
        "move_id",
        string="Approval Lines",
    )
    can_current_user_approve = fields.Boolean(compute="_compute_can_current_user_approve")

    @api.depends("state", "approval_line_ids.approver_id", "approval_line_ids.approval_status")
    def _compute_can_current_user_approve(self):
        for move in self:
            move.can_current_user_approve = bool(
                move.state == "waiting_approval"
                and move._get_current_user_approval_line()
            )

    @api.depends("date", "auto_post", "state")
    def _compute_hide_post_button(self):
        super()._compute_hide_post_button()
        for record in self:
            if record._is_approval_document() and record.state == "approved":
                record.hide_post_button = False

    def _is_approval_document(self):
        self.ensure_one()
        return self.move_type in APPROVAL_MOVE_TYPES

    def _get_current_user_approval_line(self):
        self.ensure_one()
        return self.approval_line_ids.filtered(
            lambda line: line.approver_id == self.env.user and line.approval_status == "draft"
        )[:1]

    def action_approve_request(self):
        self.ensure_one()
        approval_line = self._get_current_user_approval_line()
        if not approval_line:
            raise ValidationError(_("You are not allowed to approve this record."))

        approval_line.write({
            "approval_status": "approved",
            "rejected_reason": False,
        })
        self.state = "approved"
        return True

    def action_reject_request(self, reason):
        self.ensure_one()
        approval_line = self._get_current_user_approval_line()
        if not approval_line:
            raise ValidationError(_("You are not allowed to reject this record."))
        approval_line.write({
            "approval_status": "rejected",
            "rejected_reason": reason,
        })
        self.state = "rejected"
        return True


class AccountMoveApprovalLine(models.Model):
    _name = "account.move.approval.line"
    _description = "Approval Line"

    move_id = fields.Many2one("account.move", string="Record", required=True, ondelete="cascade")
    approver_id = fields.Many2one("res.users", string="Approver Name", required=True)
    approval_status = fields.Selection(
        [
            ("draft", "Draft"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        string="Status",
        default="draft",
        required=True,
    )
    rejected_reason = fields.Text(string="Rejected Reason")
