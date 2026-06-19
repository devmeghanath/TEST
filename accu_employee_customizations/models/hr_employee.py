from odoo import api, fields, models

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    vasco_type_id = fields.Many2one('hr.employee.vasco.type', string='Type', required=True)

    iqama_profession_id = fields.Many2one('hr.job', string='Iqama Profession')
    iqama_number = fields.Char(string='Iqama Number')
    iqama_expiry_date = fields.Date(string='Iqama Expiry Date')
    sponsor_details = fields.Char(string='Sponsor Details')
    
    insurance_type_id = fields.Many2one('hr.employee.insurance.type', string='Insurance Type')
    
    religion_id = fields.Many2one('hr.employee.religion', string='Religion')
    blood_group = fields.Selection([
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-')
    ], string='Blood Group')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('vasco_type_id') and not vals.get('barcode'):
                vasco_type = self.env['hr.employee.vasco.type'].browse(vals['vasco_type_id'])
                if vasco_type.sequence_id:
                    vals['barcode'] = vasco_type.sequence_id.next_by_id()
        return super().create(vals_list)

    def write(self, vals):
        res = super().write(vals)
        if 'vasco_type_id' in vals:
            for record in self:
                if record.vasco_type_id and record.vasco_type_id.sequence_id:
                    if not record.barcode or not record.barcode.startswith(record.vasco_type_id.code):
                        record.barcode = record.vasco_type_id.sequence_id.next_by_id()
        return res
