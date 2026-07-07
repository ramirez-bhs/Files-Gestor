import customtkinter as ctk
from tkinter import messagebox

class LoginFrame(ctk.CTkFrame):
    def __init__(self, parent, on_login_success):
        super().__init__(parent, fg_color="transparent")
        self.on_login_success = on_login_success

        # Contenedor central (tarjeta de login)
        self.card = ctk.CTkFrame(self, width=320, height=380, corner_radius=15)
        self.card.place(relx=0.5, rely=0.5, anchor="center")
        self.card.pack_propagate(False)

        # Título
        self.title = ctk.CTkLabel(self.card, text="Inicio de Sesión", font=("Arial", 22, "bold"))
        self.title.pack(pady=(30, 20))

        # Input Usuario
        self.entry_user = ctk.CTkEntry(self.card, width=240, placeholder_text="Usuario")
        self.entry_user.pack(pady=10)

        # Input Contraseña
        self.entry_pass = ctk.CTkEntry(self.card, width=240, placeholder_text="Contraseña", show="*")
        self.entry_pass.pack(pady=10)

        # --- VINCULAR LA TECLA ENTER ---
        self.entry_user.bind("<Return>", self.verificar_acceso)
        self.entry_pass.bind("<Return>", self.verificar_acceso)

        # Botón Ingresar
        self.btn_login = ctk.CTkButton(self.card, width=240, text="Ingresar", font=("Arial", 14, "bold"), command=self.verificar_acceso)
        self.btn_login.pack(pady=(25, 10))

    def verificar_acceso(self, event=None):
        usuario = self.entry_user.get().strip().lower()
        contrasenia = self.entry_pass.get().strip()

        if not usuario or not contrasenia:
            messagebox.showwarning("Campos vacíos", "Por favor ingresa tus credenciales.")
            return

        # Conectar a la DB para validar con la NUEVA estructura
        import sqlite3
        from config import DB_PATH
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Consultamos las nuevas columnas descriptivas de la tabla
        cursor.execute("""
            SELECT nombre, apellidos, cargo_funcion, usuario, tipo_usuario 
            FROM usuarios 
            WHERE usuario = ? AND contrasena = ?
        """, (usuario, contrasenia))
        
        resultado = cursor.fetchone()
        conn.close()

        if resultado:
            # Empaquetamos la fila en un diccionario estructurado y limpio
            usuario_dict = {
                "nombre": resultado[0],
                "apellidos": resultado[1],
                "cargo_funcion": resultado[2],
                "usuario": resultado[3],
                "rol": resultado[4] # Mapeamos tipo_usuario a 'rol' para mantener compatibilidad
            }
            
            # Pasamos el diccionario completo al manejador principal
            self.on_logout = None # Referencia lógica si se requiere
            self.on_login_success(usuario_dict)
        else:
            messagebox.showerror("Error de acceso", "Usuario o contraseña incorrectos")