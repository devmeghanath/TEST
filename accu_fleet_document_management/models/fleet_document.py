from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import timedelta

class FleetDocumentType(models.Model):
    _name = 'fleet.document.type'
    _description = 'Fleet Document Type'

    name = fields.Char(string='Document Name', required=True)
    user_ids = fields.Many2many('res.users', string='Responsible Users', help="Users to notify when this document expires")

class FleetVehicleDocument(models.Model):
    _name = 'fleet.vehicle.document'
    _description = 'Fleet Vehicle Document'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'state desc, expiry_date'

    name = fields.Char(string="Document Number", required=True, tracking=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string="Vehicle", required=True, tracking=True)
    document_type_id = fields.Many2one('fleet.document.type', string="Document Type", required=True, tracking=True)
    attachment_ids = fields.Many2many('ir.attachment', string="Attachments")
    
    issue_date = fields.Date(string="Issue Date", required=True, tracking=True)
    expiry_date = fields.Date(string="Expiry Date", required=True, tracking=True)
    next_reminder = fields.Date(string="Reminder Date", compute='_compute_next_reminder', store=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('valid', 'Valid'),
        ('near_expire', 'Near Expiry'),
        ('expired', 'Expired'),
        ('closed', 'Closed')
    ], string='Status', default='draft', tracking=True)

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
    notes = fields.Text(string="Notes")

    @api.depends('expiry_date')
    def _compute_next_reminder(self):
        reminder_days = int(self.env['ir.config_parameter'].sudo().get_param('accu_fleet_document_management.reminder_before', default=15))
        for doc in self:
            if doc.expiry_date:
                doc.next_reminder = doc.expiry_date - timedelta(days=reminder_days)
            else:
                doc.next_reminder = False

    @api.constrains('issue_date', 'expiry_date')
    def _check_dates(self):
        for doc in self:
            if doc.issue_date and doc.expiry_date and doc.issue_date > doc.expiry_date:
                raise ValidationError(_("Issue Date cannot be greater than Expiry Date."))

    def action_validate(self):
        for doc in self:
            doc.state = 'valid'

    def action_close(self):
        for doc in self:
            doc.state = 'closed'

    def action_draft(self):
        for doc in self:
            doc.state = 'draft'

    @api.model
    def cron_check_document_expiry(self):
        today = fields.Date.today()
        # Check near expiry
        near_expire_docs = self.search([('state', '=', 'valid'), ('next_reminder', '<=', today), ('expiry_date', '>', today)])
        for doc in near_expire_docs:
            doc.state = 'near_expire'
            doc._send_reminder_email()

        # Check expired
        expired_docs = self.search([('state', 'in', ['valid', 'near_expire']), ('expiry_date', '<=', today)])
        for doc in expired_docs:
            doc.state = 'expired'
            doc._send_expiry_email()

    def _send_reminder_email(self):
        template = self.env.ref('accu_fleet_document_management.email_template_fleet_document_reminder', raise_if_not_found=False)
        if template:
            for doc in self:
                emails = doc.get_partner_ids()
                template.send_mail(
                    doc.id,
                    force_send=True,
                    email_values={'email_to': emails}
                )

    def _send_expiry_email(self):
        template = self.env.ref('accu_fleet_document_management.email_template_fleet_document_expired', raise_if_not_found=False)
        if template:
            for doc in self:
                emails = doc.get_partner_ids()
                template.send_mail(
                    doc.id,
                    force_send=True,
                    email_values={'email_to': emails}
                )

    def get_partner_ids(self):
        self.ensure_one()
        partners = self.document_type_id.user_ids.mapped('partner_id').filtered(lambda r: r.email)
        emails = partners.mapped('email')
        return ','.join(emails)
