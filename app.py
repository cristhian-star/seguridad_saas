from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import (create_tables, insertar_vigilador, obtener_vigiladores, obtener_vigilador_por_id, actualizar_vigilador,eliminar_vigilador, insertar_servicio, obtener_servicios, obtener_servicio_por_id, actualizar_servicio, eliminar_servicio, insertar_turno,
obtener_turnos_detalle, asignar_vigilador_a_turno, eliminar_turno,
crear_usuario, obtener_usuario_por_email,)
from datetime import date, datetime
from functools import wraps
import calendar

 

app = Flask(__name__)
def login_requerido(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def admin_requerido(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if session.get("rol") != "ADMIN":
            flash("No tenés permisos para acceder a esta sección.", "error")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return wrapper


app.secret_key = "clave-super-secreta-123" # luego la cambiamos si querés

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")
        rol = request.form.get("rol")  # ADMIN o VIGILADOR

        password_hash = generate_password_hash(password)

        # Por ahora no vinculamos vigilador_id, lo dejamos en None
        try:
            crear_usuario(email, password_hash, nombre, rol)
            flash("Usuario creado correctamente. Ahora podés iniciar sesión.", "success")
            return redirect(url_for("login"))
        except Exception as e:
            flash("Error al crear usuario. ¿Ese email ya existe?", "error")
            print(e)

    return render_template("registro.html")
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        usuario = obtener_usuario_por_email(email)
        if usuario is None:
            flash("Usuario no encontrado", "error")
            return redirect(url_for("login"))

        if not check_password_hash(usuario["password_hash"], password):
            flash("Contraseña incorrecta", "error")
            return redirect(url_for("login"))

        # Login correcto
        session["user_id"] = usuario["id"]
        session["email"] = usuario["email"]
        session["nombre"] = usuario["nombre"]
        session["rol"] = usuario["rol"]

        flash(f"Bienvenido, {usuario['nombre']} ({usuario['rol']})", "success")
        return redirect(url_for("index"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "success")
    return redirect(url_for("login"))

@app.route("/")
@login_requerido
def index():
    return render_template("index.html")


@app.route("/vigiladores", methods=["GET", "POST"])
@admin_requerido
def vista_vigiladores():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        apellido = request.form.get("apellido")
        dni = request.form.get("dni")
        contacto = request.form.get("contacto")
        objetivo = request.form.get("objetivo_asignado")

        insertar_vigilador(nombre, apellido, dni, contacto, objetivo)

        # Después de guardar, redirigimos para evitar reenviar formulario al refrescar
        return redirect(url_for("vista_vigiladores"))

    # Si es GET, solo mostramos la lista
    lista_vigiladores = obtener_vigiladores()
    return render_template("vigiladores.html", vigiladores=lista_vigiladores)
@app.route("/vigiladores/editar/<int:vigilador_id>", methods=["GET", "POST"])
def editar_vigilador(vigilador_id):
    if request.method == "POST":
        nombre = request.form.get("nombre")
        apellido = request.form.get("apellido")
        dni = request.form.get("dni")
        contacto = request.form.get("contacto")
        objetivo = request.form.get("objetivo_asignado")

        actualizar_vigilador(vigilador_id, nombre, apellido, dni, contacto, objetivo)
        return redirect(url_for("vista_vigiladores"))

    vigilador = obtener_vigilador_por_id(vigilador_id)
    return render_template("editar_vigilador.html", vigilador=vigilador)
@app.route("/vigiladores/eliminar/<int:vigilador_id>", methods=["POST"])
def eliminar_vigilador_route(vigilador_id):
    eliminar_vigilador(vigilador_id)
    return redirect(url_for("vista_vigiladores"))




@app.route("/servicios", methods=["GET", "POST"])
@admin_requerido
def vista_servicios():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        direccion = request.form.get("direccion")
        tipo_servicio = request.form.get("tipo_servicio")
        horario = request.form.get("horario")

        insertar_servicio(nombre, direccion, tipo_servicio, horario)
        return redirect(url_for("vista_servicios"))

    lista_servicios = obtener_servicios()
    return render_template("servicios.html", servicios=lista_servicios)
@app.route("/servicios/editar/<int:servicio_id>", methods=["GET", "POST"])
def editar_servicio(servicio_id):
    if request.method == "POST":
        nombre = request.form.get("nombre")
        direccion = request.form.get("direccion")
        tipo_servicio = request.form.get("tipo_servicio")
        horario = request.form.get("horario")

        actualizar_servicio(servicio_id, nombre, direccion, tipo_servicio, horario)
        return redirect(url_for("vista_servicios"))

    servicio = obtener_servicio_por_id(servicio_id)
    return render_template("editar_servicio.html", servicio=servicio)

@app.route("/servicios/eliminar/<int:servicio_id>", methods=["POST"])
def eliminar_servicio_route(servicio_id):
    eliminar_servicio(servicio_id)
    return redirect(url_for("vista_servicios"))

@app.route("/turnos", methods=["GET", "POST"])
@admin_requerido
def vista_turnos():
    if request.method == "POST":
        fecha = request.form.get("fecha")
        franja = request.form.get("franja")          # "DIA" o "NOCHE"
        servicio_id = request.form.get("servicio_id")
        vigilador_id = request.form.get("vigilador_id") or None

        # Si no se selecciona vigilador, dejamos el turno como DISPONIBLE
        estado = "CUBIERTO" if vigilador_id else "DISPONIBLE"

        insertar_turno(fecha, franja, servicio_id, vigilador_id, estado)
        return redirect(url_for("vista_turnos"))

    # Para mostrar la tabla de turnos + selects
    lista_turnos = obtener_turnos_detalle()
    lista_servicios = obtener_servicios()
    lista_vigiladores = obtener_vigiladores()

    return render_template(
        "turnos.html",
        turnos=lista_turnos,
        servicios=lista_servicios,
        vigiladores=lista_vigiladores,
    )


@app.route("/turnos/asignar/<int:turno_id>", methods=["POST"])
def asignar_turno(turno_id):
    vigilador_id = request.form.get("vigilador_id")
    if vigilador_id:
        asignar_vigilador_a_turno(turno_id, vigilador_id)
    return redirect(url_for("vista_turnos"))


@app.route("/turnos/eliminar/<int:turno_id>", methods=["POST"])
def eliminar_turno_route(turno_id):
    eliminar_turno(turno_id)
    return redirect(url_for("vista_turnos"))

@app.route("/turnos/calendario")
@login_requerido
def calendario_turnos():
    # Mes y año seleccionados (si no viene nada, usar mes actual)
    hoy = date.today()
    mes = request.args.get("mes", default=hoy.month, type=int)
    anio = request.args.get("anio", default=hoy.year, type=int)

    # Traemos todos los turnos con detalle
    turnos = obtener_turnos_detalle()

    # Diccionario: día -> {"DIA": turno, "NOCHE": turno}
    turnos_mes = {}

    for t in turnos:
        if not t["fecha"]:
            continue

        dt = datetime.strptime(t["fecha"], "%Y-%m-%d")
        if dt.year == anio and dt.month == mes:
            dia = dt.day
            if dia not in turnos_mes:
                turnos_mes[dia] = {"DIA": None, "NOCHE": None}
            franja = t["franja"]  # "DIA" o "NOCHE"
            turnos_mes[dia][franja] = t

    # Estructura de semanas para el mes (como un calendario real)
    semanas = calendar.monthcalendar(anio, mes)

    # Nombre del mes en castellano
    nombres_meses = [
        "", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
        "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
    ]
    nombre_mes = nombres_meses[mes]

    return render_template(
        "calendario_turnos.html",
        semanas=semanas,
        turnos_mes=turnos_mes,
        mes=mes,
        anio=anio,
        nombre_mes=nombre_mes,
    )



@app.route("/pagos")
@login_requerido
def vista_pagos():
    return render_template("pagos.html")

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
