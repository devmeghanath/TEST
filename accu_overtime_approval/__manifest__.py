{
    'name': 'Accu Overtime Approval',
    'version': '1.0',
    'author': 'Accurates',
    'summary': 'Split timesheets into normal and overtime and generate work entries',
    'category': 'Human Resources',
    'depends': ['hr', 'hr_payroll', 'hr_work_entry', 'hr_timesheet','l10n_sa_hr_payroll'],
    'data': [
        'security/ir.model.access.csv',
        'views/overtime_approval_views.xml',
        'views/employee.xml',
        'data/payroll_data.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}