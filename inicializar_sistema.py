import sqlite3
from config import DB_PATH

def crear_tablas_dinamicas():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Activar el soporte de llaves foráneas para mantener la integridad de los datos
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. TABLA DE USUARIOS (Para el Login del personal)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        rol TEXT NOT NULL
    )""")

    # 2. CATÁLOGO: Ciclos Escolares (ej. "2025-2026", "2026-2027")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ciclos_escolares (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_ciclo TEXT UNIQUE NOT NULL,
        estatus TEXT DEFAULT 'Inactivo' -- Solo un ciclo puede estar 'Activo' a la vez
    )""")

    # 3. CATÁLOGO: Grupos (ej. "A", "B", "Único")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS grupos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_grupo TEXT UNIQUE NOT NULL
    )""")

    # 4. CATÁLOGO: Materias (El núcleo del dinamismo)
    # Aquí se registra la materia vinculada al semestre correspondiente (1° al 6°)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS materias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_materia TEXT NOT NULL,
        semestre INTEGER NOT NULL, -- Valores del 1 al 6
        tipo_evaluacion TEXT DEFAULT 'Numérica', -- 'Numérica' o 'Cualitativa' (Acreditado)
        UNIQUE(nombre_materia, semestre) -- Evita duplicar la misma materia en el mismo semestre
    )""")

    # 5. ENTIDAD: Alumnos (Datos maestros e inmutables del estudiante)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alumnos (
        matricula TEXT PRIMARY KEY, -- Clave única que genera el sistema o la escuela
        nombre TEXT NOT NULL,
        apellido_paterno TEXT NOT NULL,
        apellido_materno TEXT,
        curp TEXT UNIQUE,
        estatus TEXT DEFAULT 'Activo' -- 'Activo', 'Baja', 'Egresado'
    )""")

    # 6. HISTORIAL / INTERMEDIA: Inscripciones
    # Esta tabla es la magia: une al alumno con un ciclo, un semestre y un grupo sin alterar su ficha técnica.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inscripciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula_alumno TEXT,
        id_ciclo INTEGER,
        semestre TEXT NOT NULL, -- "Primer Semestre", "Segundo Semestre", etc.
        id_grupo INTEGER,
        FOREIGN KEY(matricula_alumno) REFERENCES alumnos(matricula) ON DELETE CASCADE,
        FOREIGN KEY(id_ciclo) REFERENCES ciclos_escolares(id),
        FOREIGN KEY(id_grupo) REFERENCES grupos(id),
        UNIQUE(matricula_alumno, id_ciclo) -- Un alumno solo puede estar inscrito en un grupo por ciclo
    )""")

    # 7. OPERACIÓN: Calificaciones (Fijas por periodos de Bachillerato)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calificaciones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        matricula_alumno TEXT,
        id_materia INTEGER,
        id_ciclo INTEGER,
        parcial_1 REAL DEFAULT NULL,
        parcial_2 REAL DEFAULT NULL,
        parcial_3 REAL DEFAULT NULL,
        final_semestral REAL DEFAULT NULL,
        FOREIGN KEY(matricula_alumno) REFERENCES alumnos(matricula) ON DELETE CASCADE,
        FOREIGN KEY(id_materia) REFERENCES materias(id) ON DELETE CASCADE,
        FOREIGN KEY(id_ciclo) REFERENCES ciclos_escolares(id)
    )""")

    conn.commit()
    conn.close()
    print("🚀 ¡Estructura de datos para Bachillerato Dinámico creada con éxito en OneDrive!")

if __name__ == "__main__":
    crear_tablas_dinamicas()