from odoo import _, api, fields, models

class ProjectTask(models.Model):
    _inherit = 'project.task'

    employee_assignee_ids = fields.Many2many(
        'hr.employee',
        string='Employee Assignees',
    )

class Project(models.Model):
    _inherit = 'project.project'

    project_total_budget = fields.Monetary(string='Project Total Budget', required=True,default=0.0)
    project_remaining_budget = fields.Monetary(string='Project Remaining Budget', compute='_compute_project_remaining_budget')

    @api.depends('project_total_budget', 'task_ids')
    def _compute_project_remaining_budget(self):
        for project in self:
            data = self._get_profitability_items()
            project.project_remaining_budget = project.project_total_budget + data['costs']['total']['billed'] if data['costs']['total']['billed'] else project.project_total_budget
    