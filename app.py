from flask import Flask, render_template, request, redirect, url_for
from database import (create_tables, insertar_vigilador, obtener_vigiladores, obtener_vigilador_por_id, actualizar_vigilador,eliminar_vigilador, insertar_servicio, obtener_servicios, obtener_servicio_por_id, actualizar_servicio, eliminar_servicio, insertar_turno,
obtener_turnos_detalle, asignar_vigilador_a_turno, eliminar_turno,)
from datetime import datetime

 

app = Flask(__name__)
app.secret_key = "clave-super-secreta-123"  # luego la cambiamos si querés

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/vigiladores", methods=["GET", "POST"])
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
def calendario_turnos():
    turnos = obtener_turnos_detalle()

    # Agrupamos los turnos por fecha, y dentro de cada fecha por franja (DIA / NOCHE)
    calendario = {}

    for t in turnos:
        fecha = t["fecha"]          # ej: '2025-11-25'
        franja = t["franja"]        # 'DIA' o 'NOCHE'

        if fecha not in calendario:
            calendario[fecha] = {"DIA": None, "NOCHE": None}

        calendario[fecha][franja] = t

    # Ordenamos las fechas (para que se vea prolijo)
    fechas_ordenadas = sorted(calendario.keys())

    return render_template(
        "calendario_turnos.html",
        calendario=calendario,
        fechas=fechas_ordenadas,
    )


@app.route("/pagos")
def vista_pagos():
    return render_template("pagos.html")

if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
