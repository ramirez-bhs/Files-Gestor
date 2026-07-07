import sqlite3
from config import DB_PATH

def actualizar_columnas_menu():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Añadimos la columna. Por defecto, si no se especifica, irá a 'Dirección Escolar'
        cursor.execute("ALTER TABLE configuracion_pestanas ADD COLUMN menu_padre TEXT DEFAULT 'Dirección Escolar';")
        conn.commit()
        print("✅ Columna 'menu_padre' añadida con éxito.")
    except sqlite3.OperationalError:
        print("ℹ️ La columna ya existía.")
    conn.close()

if __name__ == "__main__":
    actualizar_columnas_menu()