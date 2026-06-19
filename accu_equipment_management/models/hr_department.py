from odoo import models, fields, api


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    equipment_ids = fields.One2many('maintenance.equipment','department_id', string='Equipment', help="Equipment assigned to this Department")
    equipment_count = fields.Integer(string='Equipment Count', compute='_compute_equipment_count')
    is_hr_user = fields.Boolean(string='Is HR User', compute='_compute_is_hr_user')

    @api.depends_context('uid')
    def _compute_is_hr_user(self):
        is_hr_user = self.env.user.has_group('hr.group_hr_user')
        for rec in self:
            rec.is_hr_user = is_hr_user

    @api.depends('equipment_ids')
    def _compute_equipment_count(self):
        for department in self:
            department.equipment_count = len(department.equipment_ids)
