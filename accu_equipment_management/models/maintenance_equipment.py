from odoo import api, fields, models


class MaintenanceEquipment(models.Model):
    _inherit = 'maintenance.equipment'

    is_hr_user = fields.Boolean(string='Is HR User', compute='_compute_is_hr_user')

    @api.depends_context('uid')
    def _compute_is_hr_user(self):
        is_hr_user = self.env.user.has_group('hr.group_hr_user')
        for rec in self:
            rec.is_hr_user = is_hr_user
