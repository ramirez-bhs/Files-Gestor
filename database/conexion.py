import sqlite3
import os
from datetime import datetime, timedelta
from config import DB_PATH

def inicializar_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Activar explícitamente el soporte de llaves foráneas para mantener la integridad de los datos
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # =========================================================================
    # 1. TABLA DE DOCUMENTOS (Gestión de Archivos)
    # =========================================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_original TEXT,
            nombre_estandar TEXT,
            ruta_fisica TEXT,
            categoria TEXT,
            fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # =========================================================================
    # 2. TABLA DE USUARIOS (Con Perfil Completo y Humano)
    # =========================================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellidos TEXT NOT NULL,
            cargo_funcion TEXT NOT NULL,
            usuario TEXT UNIQUE NOT NULL,
            contrasena TEXT NOT NULL,
            tipo_usuario TEXT NOT NULL -- 'Admin', 'Administrativo', 'Director', 'Profesor'
        )
    ''')
    
    # =========================================================================
    # 3. TABLA DE HISTORIAL DE AUDITORÍA (LOGS)
    # =========================================================================
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historial_actividad (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT NOT NULL,
            accion TEXT NOT NULL, -- 'GUARDADO', 'EDITADO', 'ELIMINADO'
            detalles TEXT, 
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # =========================================================================
    # 4. TABLA DE CONFIGURACIÓN DE ACCESO / HORARIO DE BLOQUEO
    # =========================================================================
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracion_acceso (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_limite TEXT,           
            periodo_habilitado TEXT      
        );
    """)

    # =========================================================================
    # 5. CATÁLOGOS Y TABLAS OPERATIVAS (Bachillerato Dinámico)
    # =========================================================================
    
    # A. Ciclos Escolares
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ciclos_escolares (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_ciclo TEXT UNIQUE NOT NULL,
            estatus TEXT DEFAULT 'Inactivo'
        )
    """)

    # B. Grupos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grupos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_grupo TEXT UNIQUE NOT NULL
        )
    """)

    # C. Materias (Unificado con la columna de orden_visual de unico.py)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS materias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_materia TEXT NOT NULL,
            semestre INTEGER NOT NULL, -- Valores del 1 al 6
            tipo_evaluacion TEXT DEFAULT 'Numérica', -- 'Numérica' o 'Cualitativa'
            orden_visual INTEGER DEFAULT 0, -- Integrada desde unico.py
            UNIQUE(nombre_materia, semestre)
        )
    """)

    # D. Alumnos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alumnos (
            matricula TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            apellido_paterno TEXT NOT NULL,
            apellido_materno TEXT,
            curp TEXT UNIQUE,
            estatus TEXT DEFAULT 'Activo'
        )
    """)

    # E. Intermedia: Inscripciones
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inscripciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricula_alumno TEXT,
            id_ciclo INTEGER,
            semestre TEXT NOT NULL,
            id_grupo INTEGER,
            FOREIGN KEY(matricula_alumno) REFERENCES alumnos(matricula) ON DELETE CASCADE,
            FOREIGN KEY(id_ciclo) REFERENCES ciclos_escolares(id),
            FOREIGN KEY(id_grupo) REFERENCES grupos(id),
            UNIQUE(matricula_alumno, id_ciclo)
        )
    """)

    # F. Operación: Calificaciones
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
        )
    """)

    # =========================================================================
    # 6. INSERCIÓN DE DATOS SEMILLA E INICIALES
    # =========================================================================

    # Semilla A: Usuarios del Sistema
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        usuarios_iniciales = [
            ('Administrador', 'General', 'Soporte Técnico TI', 'admin', '1234', 'Admin'),
            ('Diego', 'Pérez', 'Director de Control Escolar', 'diego', 'contraseña1', 'Admin'),
            ('María', 'López', 'Coordinadora Administrativa', 'maria', 'contraseña2', 'Administrativo'),
            ('Juan', 'Gómez', 'Profesor Titular', 'juan', 'contraseña3', 'Profesor')
        ]
        cursor.executemany("""
            INSERT INTO usuarios (nombre, apellidos, cargo_funcion, usuario, contrasena, tipo_usuario) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, usuarios_iniciales)
        print("[DB] Usuarios iniciales configurados.")

    # Semilla B: Configuración de Acceso / Reloj regresivo (ID = 1 obligatorio)
    cursor.execute("SELECT COUNT(*) FROM configuracion_acceso")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO configuracion_acceso (id, fecha_limite, periodo_habilitado) 
            VALUES (1, '2026-07-30 15:00:00', 'Todos los Periodos')
        """)
        print("[DB] Registro semilla de configuración de acceso creado con éxito.")
    
    conn.commit()
    conn.close()
    print("🚀 ¡Base de Datos Maestra inicializada por completo sin pérdida de dependencias!")