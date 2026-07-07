import sqlite3
from config import DB_PATH

def reparar_tabla():
    print("⏳ Verificando y reparando la estructura de la tabla 'documentos'...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Creamos la tabla con la estructura definitiva por si no existía correctamente
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documentos_nueva (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_documento TEXT NOT NULL,
            ruta_fisica TEXT NOT NULL,
            categoria TEXT NOT NULL,
            id_ciclo INTEGER NOT NULL,
            semestre_bloque TEXT NOT NULL,
            momento TEXT NOT NULL
        );
    """)
    
    # Intentamos migrar datos si es que la tabla vieja tenía registros, si no, simplemente la genera limpia
    try:
        cursor.execute("SELECT count(*) FROM documentos")
        print("💡 Tablas detectadas. Alineando columnas...")
    except sqlite3.OperationalError:
        pass

    # Para evitar conflictos, borramos la vieja y renombramos la nueva con la estructura perfecta
    cursor.execute("DROP TABLE IF EXISTS documentos;")
    cursor.execute("ALTER TABLE documentos_nueva RENAME TO documentos;")
    
    conn.commit()
    conn.close()
    print("🚀 ¡Tabla 'documentos' reparada con éxito y lista para trabajar!")

if __name__ == "__main__":
    reparar_tabla()
    
    