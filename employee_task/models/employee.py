# -*- coding: utf-8 -*-
#################################################################################
#
#    Odoo, Open Source Management Solution
#    Copyright (C) 2023-Today Ascetic Business Solution <www.asceticbs.com>
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
#################################################################################

from odoo import api, fields, models, _

class Employee(models.Model):

    _inherit = "hr.employee"

    tasks = fields.Char(compute='_compute_tasks', string='Tasks')
    tasks_count = fields.Integer(compute='_compute_tasks', string='Tasks')

    def _compute_tasks(self):
        for employee in self:
            tasks = self.env['project.task'].sudo().search([('employee_assignee_ids','in',employee.id)])
            employee.tasks = "Tasks: " + str(len(tasks))
            employee.tasks_count = str(len(tasks))

    def display_employee_tasks(self):
        """Display employee tasks"""
        return {
                'name': _('Employee Tasks'),
                'view_mode': 'kanban,list,calendar,pivot,graph,form',
                'res_model': 'project.task',
                'type': 'ir.actions.act_window',
                'domain': [('employee_assignee_ids','in',self.id)],
                'context': {'group_by': 'stage_id'}
             }
