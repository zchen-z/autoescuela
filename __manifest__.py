# -*- coding: utf-8 -*-
{
    'name': "Autoescuela",
    'summary': "Gestión de autoescuelas, profesores, alumnos y exámenes",
    'description': "Aplicación para gestionar autoescuelas, sus profesores, alumnos y exámenes de conducir.",
    'author': "zchen y Edicxon",
    'category': 'Services',
    'version': '0.1',
    # 'web' es necesario porque los informes usan web.html_container y web.external_layout
    'depends': ['base', 'web'],
    'data': [
        'security/autoescuela_security.xml',
        'security/ir.model.access.csv',
        'data/autoescuela_sequence.xml',
        'views/autoescuela_autoescuela_view.xml',
        'views/autoescuela_profesor_view.xml',
        'views/autoescuela_alumno_view.xml',
        'views/autoescuela_examen_view.xml',
        'reports/autoescuela_alumno_report.xml',
        'reports/autoescuela_autoescuela_report.xml',
        'reports/autoescuela_examen_report.xml',
        'reports/autoescuela_profesor_report.xml',
        'views/autoescuela_menus.xml',
    ],
    'application': True,
    'installable': True,
}