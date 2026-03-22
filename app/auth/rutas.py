from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from . import auth
from ..modelos import Usuario, Estudiante, Docente
from .. import bd
from werkzeug.security import generate_password_hash, check_password_hash

# ... (rest of imports)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        usuario = Usuario.query.filter_by(email=email).first()

        if not usuario or not check_password_hash(usuario.password_hash, password):
            flash('Por favor revisa tus credenciales e intenta de nuevo.', 'peligro')
            return redirect(url_for('auth.login'))

        login_user(usuario, remember=remember)
        # Actualizar racha de estudio si es estudiante
        if usuario.rol == 'estudiante':
            from ..servicios.gamificacion_servicio import ServicioGamificacion
            ServicioGamificacion().actualizar_racha_login(usuario.id)
        return redirect(url_for('main.dashboard'))

    return render_template('auth/login.html')

@auth.route('/registro', methods=['GET', 'POST'])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        email = request.form.get('email')
        nombre = request.form.get('nombre')
        password = request.form.get('password')
        rol = request.form.get('rol') # Nota: En producción validar roles permitidos
        numero_control = request.form.get('numero_control')

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario:
            flash('El correo electrónico ya existe.', 'peligro')
            return redirect(url_for('auth.registro'))

        nuevo_usuario = Usuario(
            email=email, 
            nombre=nombre, 
            password_hash=generate_password_hash(password, method='scrypt'), 
            rol=rol,
            numero_control=numero_control
        )

        bd.session.add(nuevo_usuario)
        bd.session.commit() # Commit para generar el ID

        # Crear registro en tabla específica según rol
        if rol == 'estudiante':
            estudiante = Estudiante(id_usuario=nuevo_usuario.id)
            bd.session.add(estudiante)
        elif rol == 'docente':
            docente = Docente(id_usuario=nuevo_usuario.id, especialidad='General')
            bd.session.add(docente)
        
        bd.session.commit()

        flash('¡Registro exitoso! Ahora puedes iniciar sesión.', 'exito')
        return redirect(url_for('auth.login'))

    return render_template('auth/registro.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))
