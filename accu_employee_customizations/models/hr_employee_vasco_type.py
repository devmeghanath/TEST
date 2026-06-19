from odoo import api, fields, models

class HrEmployeeVascoType(models.Model):
    _name = 'hr.employee.vasco.type'
    _description = 'Employee Vasco Type'
    _order = 'sequence, id'

    name = fields.Char(string='Name', required=True)
    code = fields.Char(string='Code', required=True)
    sequence = fields.Integer(string='Sequence', default=10)
    
    sequence_id = fields.Many2one(
        'ir.sequence', string='Entry Sequence', copy=False, ondelete='restrict',
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if 'code' in vals and not vals.get('sequence_id'):
                sequence = self.env['ir.sequence'].create({
                    'name': 'Sequence %s' % vals['name'],
                    'code': 'hr.employee.vasco.type.%s' % vals['code'],
                    'prefix': vals['code'],
                    'padding': 0,
                    'company_id': False,
                })
                vals['sequence_id'] = sequence.id
        return super().create(vals_list)

    def write(self, vals):
        res = super().write(vals)
        if 'code' in vals:
            for record in self:
                if record.sequence_id:
                    record.sequence_id.write({
                        'prefix': record.code,
                        'code': 'hr.employee.vasco.type.%s' % record.code,
                    })
        return res

    def unlink(self):
        sequences = self.mapped('sequence_id')
        res = super().unlink()
        sequences.unlink()
        return res
