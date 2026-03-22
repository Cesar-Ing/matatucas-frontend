from . import bd
from flask_login import UserMixin
from datetime import datetime

class Usuario(UserMixin, bd.Model):
    __tablename__ = 'usuarios'
    id = bd.Column(bd.Integer, primary_key=True)
    email = bd.Column(bd.String(120), unique=True, nullable=False)
    password_hash = bd.Column(bd.String(256), nullable=False)
    nombre = bd.Column(bd.String(100), nullable=False)
    numero_control = bd.Column(bd.String(20), unique=True)
    rol = bd.Column(bd.Enum('administrador', 'docente', 'estudiante'), nullable=False)
    fecha_registro = bd.Column(bd.DateTime, default=datetime.utcnow)

    def get_id(self):
        return str(self.id)

class Estudiante(bd.Model):
    __tablename__ = 'estudiantes'
    id_usuario = bd.Column(bd.Integer, bd.ForeignKey('usuarios.id'), primary_key=True)
    puntos_totales = bd.Column(bd.Integer, default=0)
    racha_dias = bd.Column(bd.Integer, default=0)
    ultimo_login = bd.Column(bd.DateTime, nullable=True)

class Docente(bd.Model):
    __tablename__ = 'docentes'
    id_usuario = bd.Column(bd.Integer, bd.ForeignKey('usuarios.id'), primary_key=True)
    especialidad = bd.Column(bd.String(100))

class Curso(bd.Model):
    __tablename__ = 'cursos'
    id = bd.Column(bd.Integer, primary_key=True)
    titulo = bd.Column(bd.String(150), nullable=False)
    descripcion = bd.Column(bd.Text)
    nivel = bd.Column(bd.Enum('basico', 'intermedio', 'avanzado'), nullable=False)
    id_docente = bd.Column(bd.Integer, bd.ForeignKey('docentes.id_usuario'))
    fecha_creacion = bd.Column(bd.DateTime, default=datetime.utcnow)
    
    # Relaciones
    lecciones = bd.relationship('Leccion', backref='curso', lazy=True)
    inscripciones = bd.relationship('Inscripcion', backref='curso', lazy=True)

class Leccion(bd.Model):
    __tablename__ = 'lecciones'
    id = bd.Column(bd.Integer, primary_key=True)
    id_curso = bd.Column(bd.Integer, bd.ForeignKey('cursos.id'), nullable=False)
    titulo = bd.Column(bd.String(150), nullable=False)
    orden = bd.Column(bd.Integer, nullable=False)
    contenido_teoria = bd.Column(bd.Text)  # Legacy: plain text/HTML
    secciones = bd.Column(bd.JSON, nullable=True)  # New: list of section blocks
    # secciones format: [{"tipo": "teoria"|"video"|"ejercicio", ...}, ...]

    ejercicios = bd.relationship('Ejercicio', backref='leccion', lazy=True)
    videos = bd.relationship('Video', backref='leccion', lazy=True)

class Video(bd.Model):
    __tablename__ = 'videos'
    id = bd.Column(bd.Integer, primary_key=True)
    id_leccion = bd.Column(bd.Integer, bd.ForeignKey('lecciones.id'), nullable=False)
    url_youtube = bd.Column(bd.String(255), nullable=False)
    titulo = bd.Column(bd.String(150))

class Ejercicio(bd.Model):
    __tablename__ = 'ejercicios'
    id = bd.Column(bd.Integer, primary_key=True)
    id_leccion = bd.Column(bd.Integer, bd.ForeignKey('lecciones.id'), nullable=False)
    enunciado = bd.Column(bd.Text, nullable=False)
    tipo = bd.Column(bd.Enum('opcion_multiple', 'verdadero_falso', 'numerico'), nullable=False)
    opciones = bd.Column(bd.JSON) # Almacena opciones como JSON
    respuesta_correcta = bd.Column(bd.String(255), nullable=False)
    dificultad = bd.Column(bd.Integer, default=1)

class Inscripcion(bd.Model):
    __tablename__ = 'inscripciones'
    id = bd.Column(bd.Integer, primary_key=True)
    id_estudiante = bd.Column(bd.Integer, bd.ForeignKey('estudiantes.id_usuario'), nullable=False)
    id_curso = bd.Column(bd.Integer, bd.ForeignKey('cursos.id'), nullable=False)
    fecha_inscripcion = bd.Column(bd.DateTime, default=datetime.utcnow)
    progreso = bd.Column(bd.Float, default=0.0)

class Insignia(bd.Model):
    __tablename__ = 'insignias'
    id = bd.Column(bd.Integer, primary_key=True)
    nombre = bd.Column(bd.String(100), nullable=False)
    descripcion = bd.Column(bd.String(255))
    icono = bd.Column(bd.String(50)) # Clase de icono Bootstrap o URL
    criterio = bd.Column(bd.String(50)) # Identificador interno para lógica (ej: 'racha_7')
    nivel_requerido = bd.Column(bd.Integer, default=1)

class InsigniaEstudiante(bd.Model):
    __tablename__ = 'insignias_estudiantes'
    id = bd.Column(bd.Integer, primary_key=True)
    id_estudiante = bd.Column(bd.Integer, bd.ForeignKey('estudiantes.id_usuario'), nullable=False)
    id_insignia = bd.Column(bd.Integer, bd.ForeignKey('insignias.id'), nullable=False)
    fecha_obtencion = bd.Column(bd.DateTime, default=datetime.utcnow)

    # Relaciones para facilitar acceso
    insignia = bd.relationship('Insignia')
    estudiante = bd.relationship('Estudiante', backref=bd.backref('logros', lazy=True))

class LeccionCompletada(bd.Model):
    __tablename__ = 'lecciones_completadas'
    id = bd.Column(bd.Integer, primary_key=True)
    id_estudiante = bd.Column(bd.Integer, bd.ForeignKey('estudiantes.id_usuario'), nullable=False)
    id_leccion = bd.Column(bd.Integer, bd.ForeignKey('lecciones.id'), nullable=False)
    fecha_completada = bd.Column(bd.DateTime, default=datetime.utcnow)

    __table_args__ = (bd.UniqueConstraint('id_estudiante', 'id_leccion', name='unique_completion'),)
