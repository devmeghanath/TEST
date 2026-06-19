from odoo import models, fields, api, _
from datetime import datetime, timedelta
from odoo.exceptions import ValidationError

class AccuOvertimeApproval(models.Model):
    _name = 'accu.overtime.approval'
    _description = 'Overtime Approval'

    name = fields.Char(default='New')
    employee_id = fields.Many2one('hr.employee', required=True, domain="[('employee_timesheet_type', '=', 'normal')]")
    date_from = fields.Date(required=True)
    date_to = fields.Date(required=True)
    overtime_date = fields.Date(string="Overtime Applied Date", required=True)

    line_ids = fields.One2many('accu.overtime.line', 'approval_id')

    state = fields.Selection([
        ('draft', 'Draft'),
        ('processed', 'Processed'),
        ('approved', 'Approved')
    ], default='draft')

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        today = fields.Date.today()
        start = today.replace(day=1)
        res.update({'date_from': start, 'date_to': today})
        return res

    def action_process(self):
        self.line_ids.unlink()

        timesheets = self.env['account.analytic.line'].search([
            ('employee_id', '=', self.employee_id.id),
            ('date', '>=', self.date_from),
            ('date', '<=', self.date_to),
            ('holiday_id', '=', False),
        ])

        calendar = self.employee_id.resource_calendar_id
        normal_hours_per_day = calendar.hours_per_day if calendar else 8

        grouped = {}
        for ts in timesheets:
            grouped.setdefault(ts.date, 0)
            grouped[ts.date] += ts.unit_amount

        for date, total_hours in grouped.items():
            normal = min(total_hours, normal_hours_per_day)
            overtime = max(total_hours - normal_hours_per_day, 0)

            self.env['accu.overtime.line'].create({
                'approval_id': self.id,
                'date': date,
                'total_hours': total_hours,
                'normal_hours': normal,
                'overtime_hours': overtime,
            })

        self.state = 'processed'


    def action_approve(self):
        if not getattr(self, 'overtime_date', False):
            raise ValidationError(_("Please set the overtime applied date before final approval."))

        WorkEntry = self.env['hr.work.entry']

        for line in self.line_ids:

            # NORMAL HOURS
            if line.normal_hours:
                existing = WorkEntry.search([
                    ('employee_id', '=', self.employee_id.id),
                    ('date', '=', line.date),
                    ('work_entry_type_id', '=', self.env.ref(
                        'hr_work_entry.work_entry_type_attendance'
                    ).id),
                ], limit=1)

                vals = {
                    'name': f'Attendance {line.date}',
                    'employee_id': self.employee_id.id,
                    'date': line.date,
                    'duration': line.normal_hours,
                    'work_entry_type_id': self.env.ref(
                        'hr_work_entry.work_entry_type_attendance'
                    ).id,
                }

                if existing:
                    existing.write(vals)
                else:
                    WorkEntry.create(vals)

                if existing:
                    existing.write(vals)
                else:
                    WorkEntry.create(vals)

        self.state = 'approved'


    @api.constrains('date_from', 'date_to')
    def _check_date(self):
        for record in self:
            if record.date_from > record.date_to:
                raise ValidationError(_("Date from must be less than or equal to date to"))
