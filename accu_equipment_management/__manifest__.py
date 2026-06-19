{
    'name': 'Employee Equipment Integration',
    'version': '19.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Add equipment menu in employee module',
    'depends': ['hr', 'maintenance','hr_maintenance'],
    'data': [
        'security/ir.model.access.csv',
        'views/maintenance_equipment_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_department_views.xml',

    ],
    'installable': True,
    'application': False,
}