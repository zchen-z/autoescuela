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
    ],
    'application': True,
    'installable': True,
}
