from odoo import models, fields

class HrEmployeeReligion(models.Model):
    _name = 'hr.employee.religion'
    _description = 'Employee Religion'

    name = fields.Char(string='Name', required=True)
