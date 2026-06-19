from odoo import _, api, fields, models

class Employee(models.Model):
    _inherit = 'hr.employee'

    employee_timesheet_type = fields.Selection([
        ('normal', 'Normal'),
        ('third_party', 'Third Party'),
    ], string='Employee Timesheet Type', default='normal',required=True)

    l10n_sa_food_allowances = fields.Monetary(readonly=False, related="version_id.l10n_sa_food_allowances", inherited=True, groups="hr_payroll.group_hr_payroll_user")


    @api.onchange('wage')
    def _onchange_update_timesheet_hours(self):
        for rec in self:
            # allowance_total = rec.l10n_sa_housing_allowance + rec.l10n_sa_transportation_allowance + rec.l10n_sa_other_allowances + rec.l10n_sa_food_allowances
            rec.hourly_cost = (rec.wage/30)/rec.resource_calendar_id.hours_per_day




class HrVersion(models.Model):
    _inherit = 'hr.version'
    l10n_sa_food_allowances = fields.Monetary(string='Saudi Food Allowances', groups="hr_payroll.group_hr_payroll_user")


    @api.model
    def _get_whitelist_fields_from_template(self):
        rtn = super()._get_whitelist_fields_from_template() or []
        rtn.append("l10n_sa_food_allowances")
        return rtn

    
