from odoo import models, fields

class AccuOvertimeLine(models.Model):
    _name = 'accu.overtime.line'
    _description = 'Overtime Line'
    _order = 'date asc'

    approval_id = fields.Many2one('accu.overtime.approval')
    date = fields.Date()

    total_hours = fields.Float()
    normal_hours = fields.Float()
    overtime_hours = fields.Float()
