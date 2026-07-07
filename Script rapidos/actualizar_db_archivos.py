import sqlite3
from config import DB_PATH

def migrar_base_datos_para_archivos():
    print("⏳ Iniciando actualización estructural de la Base de Datos...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # =========================================================================
    # 1. ACTUALIZACIÓN A LA TABLA: configuracion_acceso
    # =========================================================================
    try:
        cursor.execute("ALTER TABLE configuracion_acceso ADD COLUMN ruta_almacenamiento TEXT DEFAULT '';")
        conn.commit()
        print("✅ Columna 'ruta_almacenamiento' añadida con éxito a 'configuracion_acceso'.")
    except sqlite3.OperationalError:
        print("ℹ️ La columna 'ruta_almacenamiento' ya existía en 'configuracion_acceso'.")

    # =========================================================================
    # 2. ACTUALIZACIÓN A LA TABLA: documentos (CORRECCIÓN CRÍTICA)
    # =========================================================================
    # Agregamos todas las columnas necesarias, incluyendo 'nombre_documento' por seguridad
    columnas_documentos = [
        ("nombre_documento", "TEXT DEFAULT ''"),
        ("id_ciclo", "INTEGER DEFAULT 0"),
        ("semestre_bloque", "TEXT DEFAULT ''"), 
        ("momento", "TEXT DEFAULT ''")          
    ]

    for columna, tipo in columnas_documentos:
        try:
            cursor.execute(f"ALTER TABLE documentos ADD COLUMN {columna} {tipo};")
            conn.commit()
            print(f"✅ Columna '{columna}' añadida con éxito a la tabla 'documentos'.")
        except sqlite3.OperationalError:
            print(f"ℹ️ La columna '{columna}' ya existía o se controló en 'documentos'.")

    conn.close()
    print("🚀 ¡Base de datos perfectamente parcheada y lista para trabajar!")

if __name__ == "__main__":
    migrar_base_datos_para_archivos()