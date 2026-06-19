from odoo import api, models, fields, _
from odoo.exceptions import ValidationError, UserError


class AccountMove(models.Model):
    _inherit = "account.move"

    def _get_valid_journal_types(self):
        if self.move_type in ('in_receipt', 'out_receipt'):
            return ['bank', 'cash']
        else:
            return super()._get_valid_journal_types()

    @api.depends('company_id', 'invoice_filter_type_domain', 'move_type')
    def _compute_suitable_journal_ids(self):
        for m in self:
            if m.move_type not in ('in_receipt', 'out_receipt'):
                return super()._compute_suitable_journal_ids()
            else:
                company_id = m.company_id.id or self.env.company.id
                domain = [('company_id', '=', company_id), ('type', 'in', ['bank', 'cash'])]
                m.suitable_journal_ids = self.env['account.journal'].search(domain)

    @api.constrains('journal_id', 'move_type')
    def _check_journal_move_type(self):
        for move in self:
            if move.is_purchase_document(include_receipts=False) and move.journal_id.type != 'purchase':
                raise ValidationError(_("Cannot create a purchase document in a non purchase journal"))
            if move.is_sale_document(include_receipts=False) and move.journal_id.type != 'sale':
                raise ValidationError(_("Cannot create a sale document in a non sale journal"))

    @api.model_create_multi
    def create(self, vals_list):
        moves = super().create(vals_list)
        for move in moves:
            for line in move.invoice_line_ids.filtered('vendor_or_emp_id'):
                line.partner_id = line.vendor_or_emp_id
        return moves

    def action_post(self):
        result = super().action_post()
        for move in self:
            for line in move.invoice_line_ids.filtered('vendor_or_emp_id'):
                line.partner_id = line.vendor_or_emp_id
        return result
