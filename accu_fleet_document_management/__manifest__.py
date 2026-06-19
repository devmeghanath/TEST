{
    'name': 'Fleet Document Management',
    'version': '19.0.0.0.0',
    'summary': 'Manage documents and their expiration for Fleet Vehicles',
    'author': 'Acuurates',
    'depends': ['fleet', 'mail', 'base'],
    'data': [
        'security/ir.model.access.csv',
        'data/cron.xml',
        'data/mail_template.xml',
        'views/fleet_document_views.xml',
        'views/fleet_vehicle_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
