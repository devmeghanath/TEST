from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    def _timesheet_postprocess_values(self, values):
        result = super()._timesheet_postprocess_values(values)

        sudo_self = self.sudo()

        if any(field in values for field in ['unit_amount', 'employee_id', 'account_id']):
            for timesheet in sudo_self:

                # Apply ONLY for normal type
                if timesheet.employee_id.employee_timesheet_type != 'normal':
                    continue

                if not timesheet.account_id.active:
                    project_plan, _other_plans = self.env['account.analytic.plan']._get_all_plans()
                    raise ValidationError(_(
                        "Timesheets must be created with at least an active analytic account defined in the plan '%(plan_name)s'.",
                        plan_name=project_plan.name
                    ))

                accounts = timesheet._get_analytic_accounts()
                companies = (
                    timesheet.company_id
                    | accounts.company_id
                    | timesheet.task_id.company_id
                    | timesheet.project_id.company_id
                )
                if len(companies) > 1:
                    raise ValidationError(_(
                        'The project, the task and the analytic accounts of the timesheet must belong to the same company.'
                    ))

                # ---- YOUR LOGIC STARTS HERE ----
                total_hours = timesheet.unit_amount
                calendar = timesheet.employee_id.resource_calendar_id
                normal_hours_per_day = calendar.hours_per_day if calendar else 8

                normal_hours = min(total_hours, normal_hours_per_day)
                overtime_hours = max(total_hours - normal_hours_per_day, 0)

                cost = timesheet._hourly_cost()

                # normal pay + 1.5x overtime
                amount = -(
                    (normal_hours * cost) +
                    (overtime_hours * cost * 1.5)
                )

                amount_converted = timesheet.employee_id.currency_id._convert(
                    amount,
                    timesheet.account_id.currency_id or timesheet.currency_id,
                    self.env.company,
                    timesheet.date
                )

                result[timesheet.id].update({
                    'amount': amount_converted,
                })
                # ---- YOUR LOGIC ENDS HERE ----

        return result