import customtkinter as ctk
from ui.login import LoginFrame
from ui.dashboard import DashboardFrame

class AppVisual(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bachillerato Digital 134")
        
        # --- SOLUCIÓN DE MAXIMIZADO SIN ERRORES (MÉTODO ASÍNCRONO DELAY) ---
        # No usamos withdraw(). Dejamos que la app cargue y mandamos el comando al hilo inmediato.
        self.after(100, lambda: self.state('zoomed'))
        
        self.minsize(950, 600) 
        ctk.set_appearance_mode("dark")
        
        # Guardaremos el paquete completo del usuario en una sola propiedad de sesión
        self.usuario_sesion_dict = None
        self.pantalla_actual = None
        
        self.mostrar_login()

    def mostrar_login(self):
        if self.pantalla_actual:
            self.pantalla_actual.destroy()
            
        self.usuario_sesion_dict = None
        
        self.pantalla_actual = LoginFrame(self, on_login_success=self.guardar_sesion_y_entrar)
        self.pantalla_actual.pack(expand=True, fill="both")

    def guardar_sesion_y_entrar(self, usuario_dict):
        """Recibe el diccionario estructurado con los datos del perfil desde el Login"""
        self.usuario_sesion_dict = usuario_dict
        self.mostrar_dashboard()

    def mostrar_dashboard(self):
        if self.pantalla_actual:
            self.pantalla_actual.destroy()
            
        # Pasamos el paquete completo de sesión al Dashboard de forma directa
        self.pantalla_actual = DashboardFrame(
            self, 
            usuario_dict=self.usuario_sesion_dict, 
            on_logout=self.mostrar_login
        )
        self.pantalla_actual.pack(expand=True, fill="both")