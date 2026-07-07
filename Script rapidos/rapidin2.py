import sqlite3
from config import DB_PATH

def verificar_estructura_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Agrega la columna 'momento' si no existía en tu tabla de documentos
        cursor.execute("ALTER TABLE documentos ADD COLUMN momento TEXT;")
        conn.commit()
        print("Base de datos adaptada correctamente.")
    except sqlite3.OperationalError:
        # Si la columna ya existía, saltará este error controlado y no pasa nada
        print("La estructura de la base de datos ya es totalmente compatible.")
    finally:
        conn.close()

verificar_estructura_db()