from odoo import _, api, fields, models

class HrWorkEntry(models.Model):
    _inherit = 'hr.work.entry'

    employee_id = fields.Many2one(
                'hr.employee',
                required=True,
                index=True,
                domain="""
                    [
                        '|', ('company_id', '=', False), ('company_id', '=', company_id),
                    ('employee_timesheet_type', '=', 'normal')
                ]
            """
        )

    
