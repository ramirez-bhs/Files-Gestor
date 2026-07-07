# Al inicio de tu main.py o dashboard.py
import customtkinter as ctk
import os
from database.conexion import inicializar_db
from ui.ventana_principal import AppVisual

# Registramos la fuente de Google de forma interna
ruta_fuente = os.path.join("assets", "fonts", "MaterialIcons-Regular.ttf")
ctk.FontManager.load_font(ruta_fuente)

if __name__ == "__main__":
    # 1. Asegurar que la base de datos exista
    inicializar_db()
    
    # 2. Lanzar la interfaz gráfica
    app = AppVisual()
    app.mainloop()