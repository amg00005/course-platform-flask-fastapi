from flask import Flask, render_template, request, redirect, url_for, session
import db
import validate
import os
import requests

template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=template_dir)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(32)  # firma la sesión
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Añadir contexto global para todas las plantillas
@app.context_processor
def inject_user_role():
    def get_user_role(user_id):
        return db.get_user_role(user_id)
    return dict(get_user_role=get_user_role)

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        passw = request.form.get("passw")

        if validate.check_mail(email) and validate.check_passw(passw):
            user = db.check_userbymail(email)
            if user and db.hash_password(passw) == user["contrasena"]:
                db.user_addlogin(user["id"])
                session["usu"] = f"{user['id']}_{user['nombre'][0]}{user['apellido'][0]}"
                return redirect(url_for("courses", login_success=True))
            return render_template("login.html", rerror=True, rerror_msg="Credenciales incorrectas")
        return render_template("login.html", rerror=True, rerror_msg="Datos inválidos")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        apellido = request.form.get("apellido")
        email = request.form.get("email")
        passw = request.form.get("passw")

        # Validaciones simples
        if not all([nombre, apellido, email, passw]):
            return render_template("signup.html", rerror=True, rerror_msg="Completa todos los campos.")

        if db.check_userbymail(email):
            return render_template("signup.html", rerror=True, rerror_msg="El email ya está registrado")

        # Registro de usuario
        db.reg_user(nombre, apellido, email, passw)
        return render_template("signup.html", success=True)

    return render_template("signup.html")


@app.route("/courses")
def courses():
    try:
        response = requests.get(f"{API_URL}/courses")
        cursos = response.json()
    except Exception as e:
        cursos = []
        print(f"Error al cargar cursos desde la API: {e}")

    # Verificar si el usuario está logueado para comprobar inscripciones
    cursos_inscritos = []
    cookie_val = session.get("usu")
    if cookie_val:
        try:
            user_id = int(cookie_val.split("_")[0])
            cursos_inscritos = db.get_cursos_inscritos_ids(user_id)
        except Exception as e:
            print(f"Error al obtener cursos inscritos: {e}")

    login_success = request.args.get("login_success", False)
    inscription_success = request.args.get("inscription_success", False)
    inscription_cancelled = request.args.get("inscription_cancelled", False)
    
    return render_template(
        "courses.html", 
        results=cursos, 
        cursos_inscritos=cursos_inscritos,
        login_success=login_success,
        inscription_success=inscription_success,
        inscription_cancelled=inscription_cancelled
    )

@app.route("/course/<int:id>")
def course_detail(id):
    try:
        response = requests.get(f"{API_URL}/courses/{id}")
        curso = response.json()
    except:
        curso = {}
    return render_template("course_detail.html", curso=curso)

@app.route("/admin")
def admin_panel():
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir acceso a roles 1 (super) y 2 (profesor)
    if user_role not in [1, 2]:
        return render_template("acceso_denegado.html")

    usuarios = db.get_users()
    profesores = db.get_profesores()
    cursos = db.get_all_cursos()
    
    # Pasar la función get_profesores_curso al contexto de la plantilla
    return render_template(
        "admin_panel.html", 
        users=usuarios, 
        profesores=profesores, 
        cursos=cursos,
        user_role=user_role,
        get_profesores_curso=db.get_profesores_curso
    )


@app.route("/inscribirse/<int:curso_id>", methods=["POST"])
def inscribirse(curso_id):
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))  # solo usuarios logueados

    try:
        user_id = int(cookie_val.split("_")[0])
        
        # Verificar si ya está inscrito
        if db.check_inscripcion(user_id, curso_id):
            return redirect(url_for("courses", error=True, error_msg="Ya estás inscrito en este curso"))
            
        # Inscribir al usuario
        success = db.inscribir_usuario_en_curso(user_id, curso_id)
        if success:
            return redirect(url_for("courses", inscription_success=True))
        else:
            return redirect(url_for("courses", error=True, error_msg="Ya estás inscrito en este curso"))
    except Exception as e:
        print(f"Error inscribiendo: {e}")
        return redirect(url_for("courses", error=True, error_msg="Error al inscribirse al curso"))

@app.route("/anular_inscripcion/<int:curso_id>", methods=["POST"])
def anular_inscripcion(curso_id):
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))  # solo usuarios logueados

    try:
        user_id = int(cookie_val.split("_")[0])
        success = db.anular_inscripcion(user_id, curso_id)
        if success:
            return redirect(url_for("perfil", inscription_cancelled=True))
        else:
            return redirect(url_for("perfil", error=True, error_msg="Error al anular la inscripción"))
    except Exception as e:
        print(f"Error anulando inscripción: {e}")
        return redirect(url_for("perfil", error=True, error_msg="Error al anular la inscripción"))


@app.route("/curso/<int:id>/usuarios")
def usuarios_en_curso(id):
    if not session.get("usu"):
        return redirect(url_for("login"))
    curso = db.get_curso(id)
    usuarios = db.get_usuarios_en_curso(id)
    return render_template("usuarios_en_curso.html", curso=curso, usuarios=usuarios)


@app.route("/logout")
def logout():
    session.pop("usu", None)
    return redirect(url_for("home"))


@app.route("/crear_curso", methods=["POST"])
def crear_curso():
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        return render_template("acceso_denegado.html")
        
    data = {
        "nombre": request.form.get("nombre"),
        "descripcion": request.form.get("descripcion"),
        "duracion": request.form.get("duracion"),
        "disponibilidad": bool(request.form.get("disponibilidad"))
    }
    try:
        requests.post(f"{API_URL}/courses", json=data)
    except Exception as e:
        print("Error al crear curso:", e)
    return redirect(url_for("admin_panel"))

@app.route("/perfil")
def perfil():
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    user_id = int(cookie_val.split("_")[0])
    user = db.get_user_by_id(user_id)
    cursos = db.get_cursos_usuario(user_id)
    
    profile_updated = request.args.get("profile_updated", False)
    inscription_cancelled = request.args.get("inscription_cancelled", False)
    
    return render_template(
        "perfil.html", 
        user=user, 
        cursos=cursos, 
        profile_updated=profile_updated,
        inscription_cancelled=inscription_cancelled
    )

@app.route("/editar_perfil", methods=["POST"])
def editar_perfil():
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))

    user_id = int(cookie_val.split("_")[0])
    nombre = request.form.get("nombre")
    apellido = request.form.get("apellido")
    email = request.form.get("email")

    try:
        db.actualizar_usuario(user_id, nombre, apellido, email)
        return redirect(url_for("perfil", profile_updated=True))
    except Exception as e:
        print(f"Error actualizando perfil: {e}")
        return redirect(url_for("perfil", error=True, error_msg="Error al actualizar el perfil"))

@app.route("/crear_profesor", methods=["POST"])
def crear_profesor():
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        return render_template("acceso_denegado.html")
    
    nombre = request.form.get("nombre")
    apellido = request.form.get("apellido")
    email = request.form.get("email")
    password = request.form.get("password")
    curso_id = request.form.get("curso_id")
    
    if not all([nombre, apellido, email, password, curso_id]):
        return redirect(url_for("admin_panel", error=True, error_msg="Todos los campos son obligatorios"))
    
    try:
        # Crear o actualizar profesor
        profesor_id = db.crear_profesor(nombre, apellido, email, password)
        
        if profesor_id:
            # Asignar profesor al curso
            db.asignar_profesor_curso(profesor_id, curso_id)
            return redirect(url_for("admin_panel", profesor_added=True))
        else:
            return redirect(url_for("admin_panel", error=True, error_msg="Error al crear el profesor"))
    except Exception as e:
        print(f"Error creando profesor: {e}")
        return redirect(url_for("admin_panel", error=True, error_msg="Error al crear el profesor"))

@app.route("/asignar_profesor", methods=["POST"])
def asignar_profesor():
    cookie_val = session.get("usu")
    if not cookie_val:
        return redirect(url_for("login"))
        
    # Verificar el rol del usuario
    user_id = int(cookie_val.split("_")[0])
    user_role = db.get_user_role(user_id)
    
    # Solo permitir a roles 1 y 2
    if user_role not in [1, 2]:
        return render_template("acceso_denegado.html")
    
    profesor_id = request.form.get("profesor_id")
    curso_id = request.form.get("curso_id")
    
    if not all([profesor_id, curso_id]):
        return redirect(url_for("admin_panel", error=True, error_msg="Seleccione profesor y curso"))
    
    try:
        # Asignar profesor al curso
        db.asignar_profesor_curso(profesor_id, curso_id)
        return redirect(url_for("admin_panel", profesor_assigned=True))
    except Exception as e:
        print(f"Error asignando profesor: {e}")
        return redirect(url_for("admin_panel", error=True, error_msg="Error al asignar el profesor"))

if __name__ == "__main__":
    db.reset_activos()
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
