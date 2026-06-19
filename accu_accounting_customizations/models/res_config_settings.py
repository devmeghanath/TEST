from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    accounting_approval_user_ids = fields.Many2many(
        "res.users",
        string="Approval Users",
    )

    def get_values(self):
        res = super().get_values()
        icp = self.env["ir.config_parameter"].sudo()
        user_ids = icp.get_param(
            f"accu_accounting_customizations.accounting_approval_user_ids.{self.env.company.id}",
            "",
        )
        ids_list = [int(user_id) for user_id in user_ids.split(",") if user_id]
        res.update(
            accounting_approval_user_ids=[(6, 0, ids_list)],
        )
        return res

    def set_values(self):
        super().set_values()
        icp = self.env["ir.config_parameter"].sudo()
        icp.set_param(
            f"accu_accounting_customizations.accounting_approval_user_ids.{self.env.company.id}",
            ",".join(map(str, self.accounting_approval_user_ids.ids)),
        )
