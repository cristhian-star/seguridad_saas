import sqlite3

DB_NAME = "seguridad.db"


def get_connection():
    """Devuelve una conexión a la base de datos."""
    conn = sqlite3.connect(DB_NAME)
    # Esto hace que podamos acceder a las columnas por nombre: fila["nombre"]
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    """Crea las tablas necesarias si no existen."""
    conn = get_connection()
    cursor = conn.cursor()

    # Tabla de vigiladores
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vigiladores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        apellido TEXT NOT NULL,
        dni TEXT NOT NULL,
        contacto TEXT,
        objetivo_asignado TEXT
    );
    """)

    # Tabla de servicios (objetivos)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS servicios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        direccion TEXT,
        tipo_servicio TEXT,
        horario TEXT
    );
    """)

    # Tabla de turnos (pensando ya en el calendario)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS turnos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha TEXT NOT NULL,           -- formato '2025-11-25'
        franja TEXT NOT NULL,          -- 'DIA' o 'NOCHE' (12 horas cada uno)
        servicio_id INTEGER,
        vigilador_id INTEGER,
        estado TEXT DEFAULT 'DISPONIBLE',
        FOREIGN KEY(servicio_id) REFERENCES servicios(id),
        FOREIGN KEY(vigilador_id) REFERENCES vigiladores(id)
    );
    """)
        # Tabla de usuarios del sistema (para login)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        nombre TEXT,
        rol TEXT NOT NULL,           -- ADMIN o VIGILADOR
        vigilador_id INTEGER,
        FOREIGN KEY(vigilador_id) REFERENCES vigiladores(id)
    );
    """)


    conn.commit()
    conn.close()
    
def insertar_vigilador(nombre, apellido, dni, contacto, objetivo_asignado):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO vigiladores (nombre, apellido, dni, contacto, objetivo_asignado)
        VALUES (?, ?, ?, ?, ?)
    """, (nombre, apellido, dni, contacto, objetivo_asignado))
    conn.commit()
    conn.close()


def obtener_vigiladores():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vigiladores ORDER BY apellido, nombre;")
    filas = cursor.fetchall()
    conn.close()
    return filas
def obtener_vigilador_por_id(vigilador_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vigiladores WHERE id = ?;", (vigilador_id,))
    fila = cursor.fetchone()
    conn.close()
    return fila


def actualizar_vigilador(vigilador_id, nombre, apellido, dni, contacto, objetivo_asignado):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE vigiladores
        SET nombre = ?, apellido = ?, dni = ?, contacto = ?, objetivo_asignado = ?
        WHERE id = ?
    """, (nombre, apellido, dni, contacto, objetivo_asignado, vigilador_id))
    conn.commit()
    conn.close()


def eliminar_vigilador(vigilador_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM vigiladores WHERE id = ?;", (vigilador_id,))
    conn.commit()
    conn.close()

# =========================
# CRUD de SERVICIOS
# =========================

def insertar_servicio(nombre, direccion, tipo_servicio, horario):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO servicios (nombre, direccion, tipo_servicio, horario)
        VALUES (?, ?, ?, ?)
    """, (nombre, direccion, tipo_servicio, horario))
    conn.commit()
    conn.close()


def obtener_servicios():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM servicios ORDER BY nombre;")
    filas = cursor.fetchall()
    conn.close()
    return filas


def obtener_servicio_por_id(servicio_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM servicios WHERE id = ?;", (servicio_id,))
    fila = cursor.fetchone()
    conn.close()
    return fila


def actualizar_servicio(servicio_id, nombre, direccion, tipo_servicio, horario):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE servicios
        SET nombre = ?, direccion = ?, tipo_servicio = ?, horario = ?
        WHERE id = ?
    """, (nombre, direccion, tipo_servicio, horario, servicio_id))
    conn.commit()
    conn.close()


def eliminar_servicio(servicio_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM servicios WHERE id = ?;", (servicio_id,))
    conn.commit()
    conn.close()

# =========================
# CRUD de TURNOS
# =========================

def insertar_turno(fecha, franja, servicio_id, vigilador_id=None, estado="DISPONIBLE"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO turnos (fecha, franja, servicio_id, vigilador_id, estado)
        VALUES (?, ?, ?, ?, ?)
    """, (fecha, franja, servicio_id, vigilador_id, estado))
    conn.commit()
    conn.close()


def obtener_turnos_detalle():
    """
    Devuelve los turnos con info de servicio y vigilador (si tiene).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.id,
               t.fecha,
               t.franja,
               t.estado,
               s.nombre AS servicio_nombre,
               v.nombre AS vigilador_nombre,
               v.apellido AS vigilador_apellido
        FROM turnos t
        LEFT JOIN servicios s ON t.servicio_id = s.id
        LEFT JOIN vigiladores v ON t.vigilador_id = v.id
        ORDER BY t.fecha, t.franja;
    """)
    filas = cursor.fetchall()
    conn.close()
    return filas


def asignar_vigilador_a_turno(turno_id, vigilador_id, nuevo_estado="CUBIERTO"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE turnos
        SET vigilador_id = ?, estado = ?
        WHERE id = ?
    """, (vigilador_id, nuevo_estado, turno_id))
    conn.commit()
    conn.close()


def eliminar_turno(turno_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM turnos WHERE id = ?;", (turno_id,))
    conn.commit()
    conn.close()
    
# =========================
# USUARIOS (LOGIN)
# =========================

def crear_usuario(email, password_hash, nombre, rol, vigilador_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO usuarios (email, password_hash, nombre, rol, vigilador_id)
        VALUES (?, ?, ?, ?, ?)
    """, (email, password_hash, nombre, rol, vigilador_id))
    conn.commit()
    conn.close()


def obtener_usuario_por_email(email):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE email = ?;", (email,))
    fila = cursor.fetchone()
    conn.close()
    return fila
