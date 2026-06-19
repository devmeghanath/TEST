from odoo import models, fields, api

class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    document_ids = fields.One2many('fleet.vehicle.document', 'vehicle_id', string='Documents')
    document_count = fields.Integer(compute='_compute_document_count', string='Documents Count')
    document_near_expiry = fields.Boolean(compute='_compute_document_status', search='_search_document_near_expiry')
    document_expired = fields.Boolean(compute='_compute_document_status', search='_search_document_expired')

    def _compute_document_count(self):
        for vehicle in self:
            vehicle.document_count = len(vehicle.document_ids)

    @api.depends('document_ids.state')
    def _compute_document_status(self):
        for vehicle in self:
            vehicle.document_near_expiry = any(d.state == 'near_expire' for d in vehicle.document_ids)
            vehicle.document_expired = any(d.state == 'expired' for d in vehicle.document_ids)

    def _search_document_near_expiry(self, operator, value):
        if operator == '=' and value:
            return [('document_ids.state', '=', 'near_expire')]
        return []

    def _search_document_expired(self, operator, value):
        if operator == '=' and value:
            return [('document_ids.state', '=', 'expired')]
        return []

    def action_view_documents(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("accu_fleet_document_management.action_fleet_vehicle_document")
        action['domain'] = [('vehicle_id', '=', self.id)]
        action['context'] = {'default_vehicle_id': self.id}
        return action
