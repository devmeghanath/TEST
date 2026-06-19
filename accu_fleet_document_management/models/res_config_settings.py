from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    fleet_document_reminder_before = fields.Integer(
        string="Remind Before (Days)",
        config_parameter="accu_fleet_document_management.reminder_before",
        default=15,
        help="Number of days before expiration to send a reminder."
    )
