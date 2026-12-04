# -*- coding: utf-8 -*-
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _


class Autoescuela(models.Model):
    _name = 'autoescuela.autoescuela'
    _description = 'Permite definir las características de una autoescuela'

    name = fields.Char(string='Nombre', required=True)
    domicilio = fields.Char(string='Domicilio')
    localidad = fields.Char(string='Localidad')
    provincia = fields.Char(string='Provincia')
    examen_ids = fields.Many2many('autoescuela.examen', 'autoescuela_examen_rel',
                                  'autoescuela_id', 'examen_id', string='Exámenes')
    profesor_ids = fields.One2many('autoescuela.profesor', 'autoescuela_id', string='Profesores')
    alumno_ids = fields.One2many('autoescuela.alumno', 'autoescuela_id', string='Alumnos')
    contacto = fields.Char(string='Teléfono de contacto')


class Profesor(models.Model):
    _name = 'autoescuela.profesor'
    _description = 'Permite definir las características de un profesor de autoescuela'
    _sql_constraints = [
        ('dni_unique', 'UNIQUE(dni)', 'Ya existe un profesor con ese DNI.'),
    ]

    name = fields.Char(string='Nombre y apellidos', required=True)
    dni = fields.Char(string='DNI', required=True)
    coche = fields.Char(string='Coche')
    matricula = fields.Char(string='Matrícula del coche')
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela')
    incorporacion = fields.Date(string='Fecha de incorporación')
    antiguedad = fields.Integer(string='Antigüedad (años)', compute='_compute_antiguedad')
    alumno_ids = fields.One2many('autoescuela.alumno', 'profesor_id', string='Alumnos')

    @api.depends('incorporacion')
    def _compute_antiguedad(self):
        for profesor in self:
            if profesor.incorporacion:
                profesor.antiguedad = relativedelta(date.today(), profesor.incorporacion).years
            else:
                profesor.antiguedad = 0


class Alumno(models.Model):
    _name = 'autoescuela.alumno'
    _description = 'Permite definir las características de un alumno'
    _sql_constraints = [
        ('matricula_unique', 'UNIQUE(matricula)', 'Ya existe un alumno con ese número de matrícula.'),
    ]

    name = fields.Char(string='Nombre y apellidos', required=True)
    dni = fields.Char(string='DNI', required=True)
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela')
    profesor_id = fields.Many2one('autoescuela.profesor', string='Profesor')
    examen_ids = fields.One2many('autoescuela.examen', 'alumno_id', string='Exámenes')
    domicilio = fields.Char(string='Domicilio')
    matricula = fields.Char(string='Número de matrícula')


class Examen(models.Model):
    _name = 'autoescuela.examen'
    _description = 'Permite definir las características de un examen de conducir realizado o pendiente de realizar'

    name = fields.Char("Código del Examen", default=lambda self: _('Autogenerado'),
                       copy=False, readonly=True)
    fecha = fields.Date(string='Fecha del examen')
    autoescuela_ids = fields.Many2many('autoescuela.autoescuela', 'autoescuela_examen_rel',
                                       'examen_id', 'autoescuela_id', string='Autoescuelas')
    alumno_id = fields.Many2one('autoescuela.alumno', string='Alumno', required=True)
    moneda_id = fields.Many2one('res.currency', string='Moneda')
    precio = fields.Monetary(string='Precio del Examen', currency_field='moneda_id')
    clases = fields.Integer(string='Número de clases')
    carnet = fields.Char(string='Tipo de carnet', required=True,
                         help="AM = Ciclomotores (hasta 50 cc), "
                              "A1 = Motocicletas (potencia máxima 11 kW), "
                              "A2 = Motocicletas (potencia máxima 35 kW), "
                              "A = Motocicletas y triciclos de motor, "
                              "B = Automóviles (MMA hasta 3.500 kg)")
    aprobado = fields.Boolean(string='Aprobado')
    
    # se incluye la funcionalidad para generar la secuencia para el código de examen
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Autogenerado')) == _('Autogenerado'):
                vals['name'] = self.env['ir.sequence'].next_by_code('autoescuela.examen')
        return super().create(vals_list)

    # texto que se muestra en el título del formulario y en el calendario
    @api.depends('name', 'carnet')
    def _compute_display_name(self):
        for examen in self:
            examen.display_name = f"Código Examen: {examen.name} - Carnet: {examen.carnet}"
