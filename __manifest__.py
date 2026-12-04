# -*- coding: utf-8 -*-
{
    'name': "Autoescuela",
    'summary': "Gestión de autoescuelas, profesores, alumnos y exámenes",
    'description': "Aplicación para gestionar autoescuelas, sus profesores, alumnos y exámenes de conducir.",
    'author': "zchen y Edicxon",
    'category': 'Services',
    'version': '0.1',
    'depends': ['base'],
        'data': [
        'security/autoescuela_security.xml',
        'security/ir.model.access.csv',
        'data/autoescuela_sequence.xml',
        'views/autoescuela_autoescuela_view.xml',
        'views/autoescuela_profesor_view.xml',
        'views/autoescuela_alumno_view.xml',
        'views/autoescuela_examen_view.xml',
        'views/autoescuela_menus.xml',
    ],
    'application': True,
    'installable': True,
}
