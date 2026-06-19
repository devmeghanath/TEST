{
    'name': 'Accu Employee Customizations',
    'version': '1.0',
    'category': 'Human Resources/Employees',
    'summary': 'Add Vasco Type to Employees and Auto-generate Barcodes',
    'description': """
        Adds Vasco Type configuration to Employees.
        Automatically generates Employee Barcode based on the selected Vasco Type.
    """,
    'depends': ['hr'],
    'data': [
        'security/ir.model.access.csv',
        'data/hr_employee_vasco_type_data.xml',
        'views/hr_employee_vasco_type_views.xml',
        'views/hr_employee_insurance_type_views.xml',
        'views/hr_employee_religion_views.xml',
        'views/hr_employee_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
