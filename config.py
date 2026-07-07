import os

# Ruta donde se guardará la aplicación y los archivos administrados
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(BASE_DIR, "Archivos_Sistema")
DB_PATH = os.path.join(BASE_DIR, "database", "gestor.db")

# Asegurar que las carpetas existan al iniciar
os.makedirs(STORAGE_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)