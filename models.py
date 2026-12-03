from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

# Instancia única de SQLAlchemy para todo el proyecto
db = SQLAlchemy()

# Tabla intermedia: permite que un docente de área tenga varios grados asignados
usuario_grados_area = db.Table(
    'usuario_grados_area',
    db.Column('usuario_id', db.Integer, db.ForeignKey('usuario.id', ondelete='CASCADE'), primary_key=True),
    db.Column('grado', db.String(50), primary_key=True)
)


# Modelo para los usuarios (Docentes titulares, Docentes de área y Oficina)
class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuario'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    # Roles: 'docente' (titular, un solo grado), 'area' (varios grados), 'oficina' (todos los grados)
    rol = db.Column(db.String(20), nullable=False)
    grado_asignado = db.Column(db.String(50), nullable=True)  # Grado fijo para maestra titular


class Estudiante(db.Model):
    __tablename__ = 'estudiantes'

    id = db.Column(db.Integer, primary_key=True)
    id_estudiante = db.Column(db.String(50), nullable=True)
    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)
    grado = db.Column(db.String(50), nullable=False)
    numero_orden = db.Column(db.String(10), nullable=True)

    calificaciones_rubrica = db.relationship(
        'RubricaCalificacion',
        backref='estudiante',
        cascade='all, delete-orphan',
        lazy=True
    )


class Planificacion(db.Model):
    __tablename__ = 'planificaciones_diarias'

    id = db.Column(db.Integer, primary_key=True)
    docente = db.Column(db.String(100), nullable=False)
    area = db.Column(db.String(100), nullable=False)
    grado_seccion = db.Column(db.String(50), nullable=False)
    fecha = db.Column(db.String(20), nullable=True)
    estrategias = db.Column(db.Text, nullable=True)
    intencion_pedagogica = db.Column(db.Text, nullable=True)
    indicador_logro = db.Column(db.Text, nullable=True)
    competencia_especifica = db.Column(db.Text, nullable=True)
    actividad_inicio = db.Column(db.Text, nullable=True)
    actividad_desarrollo = db.Column(db.Text, nullable=True)
    actividad_cierre = db.Column(db.Text, nullable=True)
    recursos = db.Column(db.Text, nullable=True)
    recuperacion_pedagogica = db.Column(db.Text, nullable=True)
    fecha_creacion = db.Column(db.DateTime, nullable=True)
    recursos_inicio = db.Column(db.Text, nullable=True)
    recursos_desarrollo = db.Column(db.Text, nullable=True)
    recursos_cierre = db.Column(db.Text, nullable=True)


# Modelo para la tabla notas1
class Notas1(db.Model):
    __tablename__ = 'notas1'

    id = db.Column(db.Integer, primary_key=True)
    id_estudiante = db.Column(db.String(50), unique=True, nullable=False)
    datos_formulario = db.Column(db.Text, nullable=True)


# Modelo para la tabla notas2 (Guardado eficiente en formato JSON)
class Notas2(db.Model):
    __tablename__ = 'notas2'

    id = db.Column(db.Integer, primary_key=True)
    estudiante_id = db.Column(db.Integer, db.ForeignKey('estudiantes.id'), nullable=False, unique=True)
    datos_formulario = db.Column(db.Text, nullable=True)


class Asistencia(db.Model):
    __tablename__ = 'asistencia'

    id = db.Column('identificación', db.Integer, primary_key=True)
    id_estudiante = db.Column(db.Integer, nullable=False)
    grado = db.Column(db.String(50), nullable=False)
    fecha = db.Column(db.String(20), nullable=False)
    estado = db.Column(db.String(20), nullable=False)  # 'Presente', 'Ausente', 'Tarde'


class RegistroPersonal(db.Model):
    __tablename__ = 'asistencia_personal'

    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.String(20), unique=True)

    # Campos nuevos de Contratado (usamos String porque Auxiliares puede tener "N/A")
    adm_np = db.Column(db.String(20), nullable=True)
    adm_ni = db.Column(db.String(20), nullable=True)
    aux_np = db.Column(db.String(20), nullable=True)
    aux_ni = db.Column(db.String(20), nullable=True)
    doc_np = db.Column(db.String(20), nullable=True)
    doc_ni = db.Column(db.String(20), nullable=True)

    # Presentes y ausentes
    adm_presente = db.Column(db.Integer, default=0)
    adm_ausentes = db.Column(db.String(255), nullable=True)
    aux_presente = db.Column(db.Integer, default=0)
    aux_ausentes = db.Column(db.String(255), nullable=True)
    doc_presente = db.Column(db.Integer, default=0)
    doc_ausentes = db.Column(db.String(255), nullable=True)


# --- MÓDULO DE RÚBRICAS ---

class MateriaRubrica(db.Model):
    __tablename__ = 'rubrica_materias'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)  # Ej: "MATEMÁTICA"
    color_hex = db.Column(db.String(20), nullable=False, default='#C8B6FF')
    borde_hex = db.Column(db.String(20), nullable=False, default='#7B2CBF')

    rubricas = db.relationship('RubricaEvaluacion', backref='materia', lazy=True)


class RubricaEvaluacion(db.Model):
    __tablename__ = 'rubrica_evaluaciones'

    id = db.Column(db.Integer, primary_key=True)
    grado = db.Column(db.String(50), nullable=False)
    materia_id = db.Column(db.Integer, db.ForeignKey('rubrica_materias.id'), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

    periodo = db.Column(db.String(20), nullable=False, default='P1')  # P1, P2, P3, P4
    codigo_competencia = db.Column(db.String(10), nullable=False)     # C1, C2, C3
    titulo_competencia = db.Column(db.String(255), nullable=False)
    actualizado_en = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint(
            'grado', 'materia_id', 'periodo', 'codigo_competencia',
            name='uq_rubrica_grado_mat_per_comp'
        ),
    )

    usuario = db.relationship('Usuario', backref='rubricas_creadas', lazy=True)
    indicadores = db.relationship(
        'RubricaIndicador',
        backref='rubrica',
        cascade='all, delete-orphan',
        order_by='RubricaIndicador.orden',
        lazy=True
    )


class RubricaIndicador(db.Model):
    __tablename__ = 'rubrica_indicadores'

    id = db.Column(db.Integer, primary_key=True)
    rubrica_id = db.Column(
        db.Integer,
        db.ForeignKey('rubrica_evaluaciones.id', ondelete='CASCADE'),
        nullable=False
    )

    orden = db.Column(db.Integer, nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    valor = db.Column(db.Integer, nullable=False, default=10)

    calificaciones = db.relationship(
        'RubricaCalificacion',
        backref='indicador',
        cascade='all, delete-orphan',
        lazy=True
    )


class RubricaCalificacion(db.Model):
    __tablename__ = 'rubrica_calificaciones'

    id = db.Column(db.Integer, primary_key=True)
    indicador_id = db.Column(
        db.Integer,
        db.ForeignKey('rubrica_indicadores.id', ondelete='CASCADE'),
        nullable=False
    )
    estudiante_id = db.Column(
        db.Integer,
        db.ForeignKey('estudiantes.id', ondelete='CASCADE'),
        nullable=False
    )
    puntaje = db.Column(db.Integer, nullable=True)

    __table_args__ = (
        db.UniqueConstraint('indicador_id', 'estudiante_id', name='uq_rubrica_calif_ind_est'),
    )