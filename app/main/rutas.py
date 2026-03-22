from flask import render_template, request
from . import main
from flask_login import login_required, current_user
from .. import bd

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/dashboard')
@login_required
def dashboard():
    from ..modelos import Curso, Inscripcion, Estudiante
    
    cursos_usuario = []
    
    if current_user.rol == 'estudiante':
        # Obtener cursos inscritos con su progreso real
        inscripciones = Inscripcion.query.filter_by(id_estudiante=current_user.id).all()
        cursos_usuario = [
            {'curso': Curso.query.get(i.id_curso), 'progreso': i.progreso}
            for i in inscripciones
            if Curso.query.get(i.id_curso)
        ]
    elif current_user.rol == 'docente' or current_user.rol == 'administrador':
        # Obtener cursos creados
        cursos_raw = Curso.query.filter_by(id_docente=current_user.id).all()
        cursos_usuario = [{'curso': c, 'progreso': None} for c in cursos_raw]
    
    return render_template('dashboard.html', nombre=current_user.nombre, cursos=cursos_usuario)

@main.route('/perfil')
@login_required
def perfil():
    from ..modelos import Estudiante, Insignia
    
    estudiante = Estudiante.query.get(current_user.id)
    
    # Si es docente/admin y no tiene perfil de estudiante, mostrar básico
    if not estudiante:
        return render_template('main/perfil.html', usuario=current_user, es_estudiante=False)

    # Obtener todas las insignias para mostrar ganadas vs pendientes
    todas_insignias = Insignia.query.order_by(Insignia.nivel_requerido).all()
    # IDs de insignias que ya tiene
    mis_insignias_ids = [l.id_insignia for l in estudiante.logros]
    
    # Calcular nivel basado en puntos (ej: cada 1000 pts es un nivel)
    nivel_actual = (estudiante.puntos_totales // 1000) + 1
    puntos_siguiente_nivel = 1000 - (estudiante.puntos_totales % 1000)

    return render_template('main/perfil.html', 
                           usuario=current_user, 
                           estudiante=estudiante, 
                           insignias=todas_insignias, 
                           mis_insignias_ids=mis_insignias_ids,
                           nivel=nivel_actual,
                           puntos_next=puntos_siguiente_nivel,
                           es_estudiante=True)

@main.route('/leaderboard')
@login_required
def leaderboard():
    from ..modelos import Estudiante, Usuario
    # Top 20 estudiantes por puntos
    top_estudiantes = (
        bd.session.query(Estudiante, Usuario)
        .join(Usuario, Estudiante.id_usuario == Usuario.id)
        .order_by(Estudiante.puntos_totales.desc())
        .limit(20)
        .all()
    )
    
    mi_posicion = None
    if current_user.rol == 'estudiante':
        todos = (
            bd.session.query(Estudiante)
            .order_by(Estudiante.puntos_totales.desc())
            .all()
        )
        for i, e in enumerate(todos):
            if e.id_usuario == current_user.id:
                mi_posicion = i + 1
                break
    
    return render_template('main/leaderboard.html',
                           top_estudiantes=top_estudiantes,
                           mi_posicion=mi_posicion)
