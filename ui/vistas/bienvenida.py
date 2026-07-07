import customtkinter as ctk
import sqlite3
from datetime import datetime
from config import DB_PATH

class VistaBienvenida(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        
        # --- EXTRACCIÓN DEL NOMBRE Y APELLIDOS COMPLETOS ---
        if isinstance(usuario_sesion, dict):
            nombre = usuario_sesion.get('nombre', 'Usuario')
            apellidos = usuario_sesion.get('apellidos', '')
            nombre_usuario = f"{nombre} {apellidos}".strip()
        else:
            nombre_usuario = str(usuario_sesion) # Respaldo por si es un string suelto
            
        # Mensaje de bienvenida personalizado con el nombre real de pila
        ctk.CTkLabel(self, text=f"¡Bienvenido al Sistema, {nombre_usuario}!", font=("Arial", 24, "bold"), text_color="#5c6bc0").pack(pady=30)
        
        ctk.CTkLabel(self, text="Captura de calificaciones", font=("Arial", 16, "bold")).pack(pady=(10, 5))

        # El Banner de Alerta (Semáforo Dinámico)
        self.lbl_cronometro = ctk.CTkLabel(
            self, 
            text="Calculando tiempo restante...", 
            font=("Arial", 18, "bold"), 
            fg_color="#f44336", 
            text_color="black",
            corner_radius=8,
            height=60,
            width=500
        )
        self.lbl_cronometro.pack(pady=10)

        # Iniciar el bucle del reloj regresivo
        self.actualizar_reloj_regresivo()

    def actualizar_reloj_regresivo(self):
        # 1. Obtener la fecha límite desde la Base de Datos
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT fecha_limite FROM configuracion_acceso WHERE id = 1")
        res = cursor.fetchone()
        conn.close()
        
        if not res:
            self.lbl_cronometro.configure(text="Sin límite configurado", fg_color="#37474f", text_color="white")
            return

        try:
            # Quitamos los microsegundos si existen en la cadena de la BD
            fecha_limite = datetime.strptime(res[0].split(".")[0], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            # Respaldo por si se guardó sin segundos
            fecha_limite = datetime.strptime(res[0], "%Y-%m-%d %H:%M")

        ahora = datetime.now()
        tiempo_restante = fecha_limite - ahora

        # 2. Si el tiempo ya expiró
        if tiempo_restante.total_seconds() <= 0:
            self.lbl_cronometro.configure(
                text="🔒 PLAZO VENCIDO: Captura deshabilitada", 
                fg_color="#b71c1c", # Rojo oscuro de alerta total
                text_color="white"
            )
            return

        # 3. Extraer los componentes de tiempo
        dias = tiempo_restante.days
        horas, rem = divmod(tiempo_restante.seconds, 3600)
        minutos, segundos = divmod(rem, 60)

        # --- LÓGICA DE COLORES EN SEMÁFORO ---
        if dias >= 8:
            color_fondo = "#2e7d32"  # Verde amigable (Todo bajo control)
            color_texto = "white"
        elif 3 <= dias <= 7:
            color_fondo = "#fbc02d"  # Amarillo/Dorado (Atención, el tiempo corre)
            color_texto = "black"    # Negro para que resalte y sea legible sobre amarillo
        else:
            color_fondo = "#d32f2f"  # Rojo brillante (¡Urgente, menos de 3 días!)
            color_texto = "white"

        # 4. Formatear el texto del contador
        texto_contador = f"⏳ Tiempo restante: {dias}d {horas:02d}h {minutos:02d}m {segundos:02d}s"

        # 5. Aplicar los cambios visuales dinámicamente (Corregido a text_color)
        self.lbl_cronometro.configure(
            text=texto_contador, 
            fg_color=color_fondo, 
            text_color=color_texto
        )

        # 6. Volver a llamar a la función en 1 segundo (1000 ms) para mantenerlo vivo
        self.after(1000, self.actualizar_reloj_regresivo)