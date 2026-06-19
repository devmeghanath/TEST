from odoo import _, api, fields, models

class Employee(models.Model):
    _inherit = 'hr.employee'
    
    signature = fields.Binary(string='Signature', attachment=True)
    signature_name = fields.Char(string='Signature Name')
    