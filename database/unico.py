import sqlite3
from config import DB_PATH

def actualizar_tabla_materias_orden():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Añadimos la columna orden_visual a la tabla materias si no existe
        cursor.execute("ALTER TABLE materias ADD COLUMN orden_visual INTEGER DEFAULT 0;")
        conn.commit()
        print("✅ Columna 'orden_visual' añadida con éxito a la tabla de materias.")
    except sqlite3.OperationalError:
        print("ℹ️ La columna 'orden_visual' ya existía, no se realizaron cambios.")
    finally:
        conn.close()

if __name__ == "__main__":
    actualizar_tabla_materias_orden()