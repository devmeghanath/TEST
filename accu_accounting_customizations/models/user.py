from odoo import _, api, fields, models

class ResUsers(models.Model):
    _inherit = 'res.users'
    
    signature_user = fields.Binary(string='Signature', attachment=True)
    signature_name = fields.Char(string='Signature Name')
    
