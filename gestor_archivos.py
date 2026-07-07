import os
import shutil
import sqlite3
from tkinter import filedialog, messagebox
from config import DB_PATH

def obtener_ruta_raiz_almacenamiento():
    """
    Sigue el flujo de decisión arquitectónico para encontrar dónde guardar los archivos:
    1. Busca en la Base de Datos si hay una ruta guardada (OneDrive personalizado/Red).
    2. Si no hay, busca las rutas comunes de OneDrive por defecto en Windows.
    3. Como última opción (plan de respaldo), crea y usa una carpeta local al lado del programa.
    """
    # 1. Intentar leer configuración personalizada desde la BD
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    ruta_bd = ""
    try:
        cursor.execute("SELECT ruta_almacenamiento FROM configuracion_acceso LIMIT 1")
        res = cursor.fetchone()
        if res and res[0]:
            ruta_bd = res[0].strip()
    except sqlite3.OperationalError:
        pass
    finally:
        conn.close()

    if ruta_bd and os.path.exists(ruta_bd):
        return ruta_bd

    # 2. Intentar detectar OneDrive por defecto en Windows (Personal o Institucional)
    perfil_usuario = os.environ.get("USERPROFILE", "")
    if perfil_usuario:
        posibles_onedrive = [
            os.path.join(perfil_usuario, "OneDrive", "Archivos_Institucionales"),
            os.path.join(perfil_usuario, "OneDrive - Escuela", "Archivos_Institucionales") # Ajustable a tu entorno escolar
        ]
        for ruta_onederive in posibles_onedrive:
            if os.path.exists(os.path.dirname(ruta_onederive)): # Si al menos la raíz de OneDrive existe
                if not os.path.exists(ruta_onederive):
                    os.makedirs(ruta_onederive)
                return ruta_onederive

    # 3. Plan de respaldo: Carpeta local al lado del archivo ejecutable/código
    dir_raiz_proyecto = os.path.dirname(os.path.abspath(__file__))
    ruta_local = os.path.join(dir_raiz_proyecto, "Archivos_Institucionales")
    if not os.path.exists(ruta_local):
        os.makedirs(ruta_local)
    
    return ruta_local

def guardar_documento_institucional(categoria, momento, id_ciclo, nombre_ciclo, semestre_bloque, subcarpeta_propia=False):
    """
    Motor centralizado para procesar la subida de un archivo:
    - Aplica lógica especial para APF (reparte Inicio al Semestre A y Fin al Semestre B).
    - Abre el selector de archivos de Windows.
    - Resuelve la jerarquía de directorios, renombra y guarda en BD.
    """
    # --- REGLA DE NEGOCIO ESPECIAL PARA APF ---
    if categoria == "APF":
        if momento == "Inicio":
            semestre_bloque = "Semestre A"
        elif momento == "Fin":
            semestre_bloque = "Semestre B"

    # 1. Solicitar el archivo al usuario
    ruta_origen = filedialog.askopenfilename(
        title=f"Seleccionar archivo para {categoria} ({momento})",
        filetypes=[("Todos los archivos", "*.*"), ("Documentos PDF", "*.pdf"), ("Archivos de Excel", "*.xlsx *.xls")]
    )
    if not ruta_origen:
        return False

    try:
        raiz_almacenamiento = obtener_ruta_raiz_almacenamiento()

        ciclo_limpio = nombre_ciclo.replace("/", "-").strip()
        semestre_limpio = semestre_bloque.strip()

        # 3. Construir la estructura jerárquica exacta de carpetas
        carpeta_destino = os.path.join(raiz_almacenamiento, ciclo_limpio, semestre_limpio)
        
        if subcarpeta_propia:
            carpeta_destino = os.path.join(carpeta_destino, categoria.strip())

        if not os.path.exists(carpeta_destino):
            os.makedirs(carpeta_destino)

        # 4. Estandarizar el nombre final del archivo
        _, extension = os.path.splitext(ruta_origen)
        nombre_estricto = f"{categoria}_{momento}{extension}"
        ruta_destino_completa = os.path.join(carpeta_destino, nombre_estricto)

        # 5. Copiar físicamente el archivo
        shutil.copy2(ruta_origen, ruta_destino_completa)

        # 6. Guardar o actualizar en la Base de Datos
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id FROM documentos 
            WHERE id_ciclo = ? AND semestre_bloque = ? AND categoria = ? AND momento = ?
        """, (id_ciclo, semestre_bloque, categoria, momento))
        registro_existente = cursor.fetchone()

        if registro_existente:
            cursor.execute("""
                UPDATE documentos SET ruta_fisica = ?, nombre_documento = ? 
                WHERE id = ?
            """, (ruta_destino_completa, nombre_estricto, registro_existente[0]))
        else:
            cursor.execute("""
                INSERT INTO documentos (nombre_documento, ruta_fisica, categoria, id_ciclo, semestre_bloque, momento)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nombre_estricto, ruta_destino_completa, categoria, id_ciclo, semestre_bloque, momento))

        conn.commit()
        conn.close()

        messagebox.showinfo("Éxito", f"Archivo de {categoria} ({momento}) organizado en {semestre_bloque} con éxito.")
        return True

    except Exception as e:
        messagebox.showerror("Error Crítico", f"El motor de archivos falló al procesar el documento:\n{e}")
        return False

def abrir_ubicacion_en_explorador(id_ciclo, nombre_ciclo, semestre_bloque, categoria=None, subcarpeta_propia=False):
    """Abre el explorador respetando la redirección de APF."""
    # --- REGLA DE NEGOCIO ESPECIAL PARA APF ---
    # Si abren la carpeta desde un nodo o botón de APF, redirigimos según corresponda
    if categoria == "APF":
        # Si por alguna razón viene amarrado a un momento o queremos abrir la del semestre actual seleccionado
        pass 

    try:
        raiz = obtener_ruta_raiz_almacenamiento()
        ciclo_limpio = nombre_ciclo.replace("/", "-").strip()
        semestre_limpio = semestre_bloque.strip()
        
        carpeta = os.path.join(raiz, ciclo_limpio, semestre_limpio)
        if subcarpeta_propia and categoria:
            carpeta = os.path.join(carpeta, categoria.strip())

        if not os.path.exists(carpeta):
            os.makedirs(carpeta)

        os.startfile(os.path.normpath(carpeta))
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo abrir la carpeta en el explorador:\n{e}")