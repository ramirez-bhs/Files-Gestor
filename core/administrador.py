import os
import shutil
import sqlite3
from config import STORAGE_DIR, DB_PATH

def registrar_y_mover_archivo(ruta_origen, categoria, descripcion, usuario_actual):
    extension = os.path.splitext(ruta_origen)[1]
    descripcion_limpia = descripcion.strip().replace(" ", "_").upper()
    nombre_estandar = f"{categoria.upper()}_{descripcion_limpia}{extension}"
    
    carpeta_destino = os.path.join(STORAGE_DIR, categoria.upper())
    os.makedirs(carpeta_destino, exist_ok=True)
    ruta_destino = os.path.join(carpeta_destino, nombre_estandar)
    
    # Mover archivo físico
    shutil.copy(ruta_origen, ruta_destino)
    
    # Guardar en Base de Datos y Registrar en el Historial de forma simultánea
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Insertar documento
    cursor.execute('''
        INSERT INTO documentos (nombre_original, nombre_estandar, ruta_fisica, categoria)
        VALUES (?, ?, ?, ?)
    ''', (os.path.basename(ruta_origen), nombre_estandar, ruta_destino, categoria))
    
    # NUEVO: Registrar en el Historial de Actividad
    detalles_log = f"Agregó el archivo estandarizado: {nombre_estandar}"
    cursor.execute('''
        INSERT INTO historial_actividad (usuario, accion, detalles)
        VALUES (?, 'GUARDADO', ?)
    ''', (usuario_actual, detalles_log))
    
    conn.commit()
    conn.close()
    
    return nombre_estandar