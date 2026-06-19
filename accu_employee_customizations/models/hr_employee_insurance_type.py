from odoo import models, fields

class HrEmployeeInsuranceType(models.Model):
    _name = 'hr.employee.insurance.type'
    _description = 'Employee Insurance Type'

    name = fields.Char(string='Name', required=True)
