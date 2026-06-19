from odoo import api, fields, models, Command, _

class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    @api.depends('employee_id', 'version_id', 'struct_id', 'date_from', 'date_to', 'struct_id')
    def _compute_input_line_ids(self):
        super()._compute_input_line_ids()
        ot_input_type = self.env.ref('accu_overtime_approval.input_type_ot', raise_if_not_found=False)
        for slip in self:
            if not slip.employee_id or not slip.date_from or not slip.date_to or not ot_input_type:
                continue
            
            overtimes = self.env['accu.overtime.approval'].search([
                ('employee_id', '=', slip.employee_id.id),
                ('state', '=', 'approved'),
                ('overtime_date', '>=', slip.date_from),
                ('overtime_date', '<=', slip.date_to)
            ])
            
            if overtimes:
                ot_hours = sum(overtimes.mapped('line_ids.overtime_hours'))
                if ot_hours > 0:
                    hourly_cost = slip.employee_id.hourly_cost or 0
                    amount = (1.5 * hourly_cost) * ot_hours
                    
                    existing_ot_lines = slip.input_line_ids.filtered(lambda l: l.input_type_id == ot_input_type)
                    if existing_ot_lines:
                        existing_ot_lines.amount = amount
                    else:
                        slip.update({'input_line_ids': [Command.create({
                            'input_type_id': ot_input_type.id,
                            'amount': amount,
                            'name': 'Approved Overtime',
                        })]})

class Payslip(models.Model):
    _inherit = 'hr.payslip'

    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True,
        index=True,
        domain="""
            [
                '|', ('company_id', '=', False), ('company_id', '=', company_id),
                '|', ('active', '=', True), ('active', '=', False),
                ('employee_timesheet_type', '=', 'normal')
            ]
        """
    )


class HrPayslipWorkedDays(models.Model):
    _inherit = 'hr.payslip.worked_days'


    @api.depends(
        'is_paid', 'number_of_hours', 'payslip_id', 'version_id.wage', 'version_id.hourly_wage', 'payslip_id.sum_worked_hours',
        'work_entry_type_id.amount_rate', 'work_entry_type_id.is_extra_hours')
    def _compute_amount(self):
         for worked_days in self:

            if worked_days.payslip_id.edited or worked_days.payslip_id.state != 'draft':
                continue

            if not worked_days.is_paid:
                worked_days.amount = 0
                continue

            hourly_cost = worked_days.employee_id.hourly_cost or 0

            # Normal entries
            worked_days.amount = (
                hourly_cost * worked_days.number_of_hours
            )
    
