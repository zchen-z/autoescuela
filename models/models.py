# -*- coding: utf-8 -*-
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo import models, fields, api, _


# ---------------------------------------------------------------------------
# AUTOESCUELA: datos de cada autoescuela y sus listados de exámenes,
# profesores y alumnos. El ORM crea la tabla autoescuela_autoescuela.
# ---------------------------------------------------------------------------
class Autoescuela(models.Model):
    _name = 'autoescuela.autoescuela'
    _description = 'Permite definir las características de una autoescuela'

    name = fields.Char(string='Nombre', required=True)
    domicilio = fields.Char(string='Domicilio')
    localidad = fields.Char(string='Localidad')
    provincia = fields.Char(string='Provincia')
    # Muchos a muchos con Examen: una autoescuela tiene varios exámenes y un examen
    # puede estar en varias autoescuelas. Se guarda en la tabla intermedia
    # autoescuela_examen_rel, con las columnas autoescuela_id y examen_id.
    examen_ids = fields.Many2many('autoescuela.examen', 'autoescuela_examen_rel',
                                  'autoescuela_id', 'examen_id', string='Exámenes')
    # Uno a muchos: los profesores cuyo autoescuela_id apunta a esta autoescuela
    profesor_ids = fields.One2many('autoescuela.profesor', 'autoescuela_id', string='Profesores')
    # Uno a muchos: los alumnos cuyo autoescuela_id apunta a esta autoescuela
    alumno_ids = fields.One2many('autoescuela.alumno', 'autoescuela_id', string='Alumnos')
    contacto = fields.Char(string='Teléfono de contacto')


# ---------------------------------------------------------------------------
# PROFESOR: datos del profesor, su coche, su autoescuela y sus alumnos.
# ---------------------------------------------------------------------------
class Profesor(models.Model):
    _name = 'autoescuela.profesor'
    _description = 'Permite definir las características de un profesor de autoescuela'
    # Restricción SQL: el ORM crea en PostgreSQL la restricción UNIQUE
    # autoescuela_profesor_dni_unique. Si se repite un DNI, la base de datos
    # rechaza el registro y Odoo muestra el mensaje indicado.
    _sql_constraints = [
        ('dni_unique', 'UNIQUE(dni)', 'Ya existe un profesor con ese DNI.'),
    ]

    name = fields.Char(string='Nombre y apellidos', required=True)
    dni = fields.Char(string='DNI', required=True)
    coche = fields.Char(string='Coche')
    matricula = fields.Char(string='Matrícula del coche')
    # Muchos a uno: autoescuela en la que trabaja (columna autoescuela_id)
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela')
    incorporacion = fields.Date(string='Fecha de incorporación')
    # Campo computado: no lo escribe el usuario, lo calcula _compute_antiguedad
    antiguedad = fields.Integer(string='Antigüedad (años)', compute='_compute_antiguedad')
    # Uno a muchos: los alumnos cuyo profesor_id es este profesor
    alumno_ids = fields.One2many('autoescuela.alumno', 'profesor_id', string='Alumnos')

    # Se recalcula cada vez que cambia la fecha de incorporación.
    # relativedelta(hoy, incorporacion).years da los años completos transcurridos.
    # Si no hay fecha de incorporación, la antigüedad es 0.
    @api.depends('incorporacion')
    def _compute_antiguedad(self):
        for profesor in self:
            if profesor.incorporacion:
                profesor.antiguedad = relativedelta(date.today(), profesor.incorporacion).years
            else:
                profesor.antiguedad = 0


# ---------------------------------------------------------------------------
# ALUMNO: datos del alumno, su autoescuela, su profesor y sus exámenes.
# ---------------------------------------------------------------------------
class Alumno(models.Model):
    _name = 'autoescuela.alumno'
    _description = 'Permite definir las características de un alumno'
    # Restricción SQL: crea la restricción UNIQUE autoescuela_alumno_matricula_unique.
    # Impide dos alumnos con el mismo número de matrícula.
    _sql_constraints = [
        ('matricula_unique', 'UNIQUE(matricula)', 'Ya existe un alumno con ese número de matrícula.'),
    ]

    name = fields.Char(string='Nombre y apellidos', required=True)
    dni = fields.Char(string='DNI', required=True)
    # Muchos a uno: autoescuela donde está matriculado
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela')
    # Muchos a uno: profesor que le da clase
    profesor_id = fields.Many2one('autoescuela.profesor', string='Profesor')
    # Uno a muchos: los exámenes cuyo alumno_id es este alumno
    examen_ids = fields.One2many('autoescuela.examen', 'alumno_id', string='Exámenes')
    domicilio = fields.Char(string='Domicilio')
    matricula = fields.Char(string='Número de matrícula')


# ---------------------------------------------------------------------------
# EXAMEN: exámenes hechos o pendientes de cada alumno.
# ---------------------------------------------------------------------------
class Examen(models.Model):
    _name = 'autoescuela.examen'
    _description = 'Permite definir las características de un examen de conducir realizado o pendiente de realizar'

    # Código del examen, de solo lectura. Mientras no se guarda muestra 'Autogenerado';
    # al crear el registro, create() lo cambia por el siguiente valor de la secuencia
    # de data/autoescuela_sequence.xml (SGE + 5 dígitos, p. ej. SGE00001).
    # copy=False: al duplicar un examen no se copia el código.
    name = fields.Char("Código del Examen", default=lambda self: _('Autogenerado'),
                       copy=False, readonly=True)
    fecha = fields.Date(string='Fecha del examen')
    # Lado inverso del Many2many de Autoescuela: misma tabla intermedia,
    # con las columnas en orden contrario (examen_id, autoescuela_id)
    autoescuela_ids = fields.Many2many('autoescuela.autoescuela', 'autoescuela_examen_rel',
                                       'examen_id', 'autoescuela_id', string='Autoescuelas')
    # Muchos a uno: alumno que hace el examen (obligatorio)
    alumno_id = fields.Many2one('autoescuela.alumno', string='Alumno', required=True)
    # Moneda del examen: por defecto el euro. 'base.EUR' es el id externo del euro
    # que trae Odoo; self.env.ref() devuelve ese registro de res.currency
    moneda_id = fields.Many2one('res.currency', string='Moneda',
                                default=lambda self: self.env.ref('base.EUR'))
    # Monetary: importe que se muestra con el símbolo de la moneda de moneda_id
    precio = fields.Monetary(string='Precio del Examen', currency_field='moneda_id')
    clases = fields.Integer(string='Número de clases')
    # Char con help (no Selection, como pide el enunciado): el help muestra
    # al usuario los valores recomendados al pasar el ratón por la etiqueta
    carnet = fields.Char(string='Tipo de carnet', required=True,
                         help="AM = Ciclomotores (hasta 50 cc), "
                              "A1 = Motocicletas (potencia máxima 11 kW), "
                              "A2 = Motocicletas (potencia máxima 35 kW), "
                              "A = Motocicletas y triciclos de motor, "
                              "B = Automóviles (MMA hasta 3.500 kg)")
    aprobado = fields.Boolean(string='Aprobado')

    # Se sobrescribe create() para generar el código con la secuencia.
    # @api.model_create_multi: recibe una lista de diccionarios (uno por registro).
    # Si name sigue siendo 'Autogenerado', se pide a ir.sequence el siguiente
    # número del código 'autoescuela.examen' y luego se llama al create original.
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Autogenerado')) == _('Autogenerado'):
                vals['name'] = self.env['ir.sequence'].next_by_code('autoescuela.examen')
        return super().create(vals_list)

    # Texto con el que se muestra un examen: título del formulario y calendario.
    # Formato pedido: 'Código Examen: {código} - Carnet: {tipo de carnet}'
    @api.depends('name', 'carnet')
    def _compute_display_name(self):
        for examen in self:
            examen.display_name = f"Código Examen: {examen.name} - Carnet: {examen.carnet}"