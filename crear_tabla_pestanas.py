import sqlite3
from config import DB_PATH

def crear_tabla_configuracion_pestanas():
    print("⏳ Creando tabla para la gestión dinámica de pestañas...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Creamos la tabla que almacenará las reglas de juego de cada apartado
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracion_pestanas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria TEXT UNIQUE NOT NULL,       -- Ej: 'APF', 'F11', 'Evaluaciones'
            modo_estructura TEXT NOT NULL,         -- 'unico', 'distribuido_anual', 'completo_semestral', 'personalizado'
            lleva_subcarpeta INTEGER DEFAULT 1,    -- 1 = Sí, 0 = No
            momentos_definidos TEXT NOT NULL       -- Guardará los prefijos separados por comas (Ej: 'Inicio,Fin' o 'Parcial_1,Parcial_2,Final')
        );
    """)
    conn.commit()

    # Vamos a dejar registros preconfigurados para APF y F11 para que el sistema no inicie vacío
    try:
        cursor.execute("""
            INSERT OR IGNORE INTO configuracion_pestanas (categoria, modo_estructura, lleva_subcarpeta, momentos_definidos)
            VALUES 
            ('APF', 'distribuido_anual', 1, 'Inicio,Fin'),
            ('F11', 'completo_semestral', 1, 'Inicio,Fin');
        """)
        conn.commit()
        print("✅ Registros iniciales de 'APF' y 'F11' indexados con éxito.")
    except sqlite3.Error as e:
        print(f"ℹ️ Nota al insertar iniciales: {e}")

    conn.close()
    print("🚀 ¡Tabla 'configuracion_pestanas' creada y lista para la acción!")

if __name__ == "__main__":
    crear_tabla_configuracion_pestanas()
    
    import sqlite3
from config import DB_PATH

def añadir_columna_roles():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Añadimos la columna. Por defecto el rol permitido será 'Docente' (el más bajo/común)
        cursor.execute("ALTER TABLE configuracion_pestanas ADD COLUMN rol_permitido TEXT DEFAULT 'Docente';")
        conn.commit()
        print("✅ Columna 'rol_permitido' añadida con éxito.")
    except sqlite3.OperationalError:
        print("ℹ️ La columna ya existía.")
    conn.close()

if __name__ == "__main__":
    añadir_columna_roles()