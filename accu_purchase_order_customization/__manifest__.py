{
    'name': 'Accu Purchase Order Customization',
    'version': '1.0',
    'category': 'Purchase',
    'depends': ['purchase', 'mail', 'accu_accounting_customizations'],
    'author': 'Accurates',
    'data': [
        'security/ir.model.access.csv',
        'wizard/purchase_reject_wizard_views.xml',
        'views/res_config_settings_views.xml',
        'views/purchase_order_views.xml',
        'data/mail_template_data.xml',
        'report/purchase.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
}