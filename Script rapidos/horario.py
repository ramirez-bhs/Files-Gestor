import sqlite3
from config import DB_PATH

def inicializar_tabla_bloqueo():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 1. Crear la tabla usando triple comilla para que Python acepte el bloque de texto
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS configuracion_acceso (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha_limite TEXT,           
        periodo_habilitado TEXT      
    );
    """)
    
    # 2. Insertar el registro semilla si no existe
    cursor.execute("""
    INSERT INTO configuracion_acceso (id, fecha_limite, periodo_habilitado) 
    SELECT 1, '2026-07-06 15:00:00', 'Todos los Periodos'
    WHERE NOT EXISTS (SELECT 1 FROM configuracion_acceso WHERE id = 1);
    """)
    
    conn.commit()
    conn.close()

# Ejecutar la función una vez para actualizar tu base de datos
if __name__ == "__main__":
    inicializar_tabla_bloqueo()
    print("¡Tabla de configuración de acceso creada con éxito!")