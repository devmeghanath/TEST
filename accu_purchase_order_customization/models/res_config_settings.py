from odoo import fields, models, api

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

   
    purchase_approver_ids = fields.Many2many(
        'res.users', 
        string="Purchase Approvers",
        relation='res_config_purchase_approver_rel'
    )

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        # Retrieve the string from ir.config_parameter
        parameter = self.env['ir.config_parameter'].sudo().get_param('accu_purchase.purchase_approver_ids')
        if parameter:
            # Convert string "1,2,3" to list of integers [1, 2, 3]
            ids = [int(id) for id in parameter.split(',') if id.strip()]
            res.update(purchase_approver_ids=[(6, 0, ids)])
        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        # Convert list of IDs [1, 2, 3] to string "1,2,3"
        val = ",".join(map(str, self.purchase_approver_ids.ids))
        self.env['ir.config_parameter'].sudo().set_param('accu_purchase.purchase_approver_ids', val)