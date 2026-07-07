import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime
from config import DB_PATH
from tkcalendar import Calendar

import locale

class SelectorFechaHora(ctk.CTkToplevel):
    def __init__(self, parent, callback_guardar, fecha_actual_str=""):
        super().__init__(parent)
        self.title("Seleccionar Fecha y Hora")
        self.geometry("360x470")
        self.resizable(False, False)
        self.configure(fg_color="#1e1e24")
        
        self.grab_set()  
        self.callback_guardar = callback_guardar

        # --- FORZAR IDIOMA ESPAÑOL EN EL CALENDARIO ---
        try:
            locale.setlocale(locale.LC_ALL, 'es_ES.utf8') # Para Linux/macOS
        except Exception:
            try:
                locale.setlocale(locale.LC_ALL, 'es_ES') # Para Windows estándar
            except Exception:
                pass # Si el sistema no lo tiene, continúa sin romper la app

        # Extraer fecha/hora actual de respaldo
        anio, mes, dia = 2026, 7, 6  
        hora_def, min_def = "15", "00"
        
        if fecha_actual_str:
            try:
                dt = datetime.strptime(fecha_actual_str.split(".")[0], "%Y-%m-%d %H:%M:%S")
                anio, mes, dia = dt.year, dt.month, dt.day
                hora_def, min_def = f"{dt.hour:02d}", f"{dt.minute:02d}"
            except ValueError:
                try:
                    dt = datetime.strptime(fecha_actual_str, "%Y-%m-%d %H:%M")
                    anio, mes, dia = dt.year, dt.month, dt.day
                    hora_def, min_def = f"{dt.hour:02d}", f"{dt.minute:02d}"
                except ValueError:
                    pass

        # --- CONFIGURACIÓN DE ESTILOS SUBYACENTES (TTK) ---
        style = ttk.Style()
        # Forzar un tema nativo plano para que no pinte bordes blancos de Windows 3D
        style.theme_use('clam') 
        
        # Estilizar el fondo interno y las flechas de navegación del calendario superior
        style.configure('TLabel', background='#1e1e24', foreground='white')
        style.configure('TButton', background='#2b2b2b', foreground='white', borderwidth=0, focuscolor='none')
        style.map('TButton', background=[('active', '#5c6bc0')])

        # Estilo exclusivo para inyectar modo oscuro profundo a las cajas de los Spinbox
        style.configure('Dark.TSpinbox', 
                        arrowbackground='#2b2b2b', 
                        arrowcolor='white',
                        background='#2b2b2b', 
                        foreground='white',
                        fieldbackground='#2b2b2b',
                        borderwidth=0,
                        insertcolor='white') # Color del cursor parpadeante

        # 1. Calendario Altamente Estilizado
        self.cal = Calendar(
            self, 
            selectmode='day', 
            year=anio, month=mes, day=dia,
            date_pattern='yyyy-mm-dd',
            font=("Arial", 11),
            showothermonthdays=False,
            cursor="hand2",
            
            # Paleta de colores Premium a juego
            background="#1e1e24",           
            bordercolor="#1e1e24",          
            headersbackground="#1e1e24",    
            headersforeground="#5c6bc0",    
            foreground="#ffffff",           
            
            selectbackground="#5c6bc0",     
            selectforeground="#ffffff",     
            normalbackground="#2b2b2b",     
            normalforeground="#ffffff",     
            weekendbackground="#242429",    
            weekendforeground="#ffb74d",    
            othermonthbackground="#1e1e24",
            othermonthforeground="gray"
        )
        self.cal.pack(pady=(20, 10), padx=20, fill="x")

        ctk.CTkLabel(self, text="Establecer Hora de Cierre", font=("Arial", 12, "bold"), text_color="gray").pack(pady=(5, 2))

        # 2. Contenedor de Hora Estilo "Cápsula Curva"
        frame_capsula = ctk.CTkFrame(self, fg_color="#2b2b2b", height=50, corner_radius=25, border_width=1, border_color="#3d3d3d")
        frame_capsula.pack(pady=10, padx=50, fill="x")
        frame_capsula.pack_propagate(False)

        frame_tiempo = ctk.CTkFrame(frame_capsula, fg_color="transparent")
        frame_tiempo.pack(expand=True)

        # Selectores numéricos aplicando el nuevo estilo Dark corregido
        self.spin_hora = ttk.Spinbox(
            frame_tiempo, from_=0, to=23, width=3, 
            format="%02.0f", justify="center", wrap=True,
            font=("Arial", 15, "bold"), style='Dark.TSpinbox'
        )
        self.spin_hora.set(hora_def)
        self.spin_hora.pack(side="left", padx=5)

        ctk.CTkLabel(frame_tiempo, text=":", font=("Arial", 18, "bold"), text_color="#5c6bc0").pack(side="left", padx=2)

        self.spin_minuto = ttk.Spinbox(
            frame_tiempo, from_=0, to=59, width=3, 
            format="%02.0f", justify="center", wrap=True,
            font=("Arial", 15, "bold"), style='Dark.TSpinbox'
        )
        self.spin_minuto.set(min_def)
        self.spin_minuto.pack(side="left", padx=5)

        # 3. Botón de Confirmación Estilizado
        btn_aceptar = ctk.CTkButton(
            self, 
            text="🎯 Confirmar Fecha y Hora", 
            font=("Arial", 13, "bold"),
            fg_color="#5c6bc0", 
            hover_color="#3f51b5",
            height=40,
            corner_radius=8,
            command=self.enviar_seleccion
        )
        btn_aceptar.pack(pady=(20, 15), padx=40, fill="x")

    def enviar_seleccion(self):
        fecha = self.cal.get_date()  
        try:
            hora = f"{int(self.spin_hora.get()):02d}"
            minuto = f"{int(self.spin_minuto.get()):02d}"
        except ValueError:
            messagebox.showerror("Error", "Por favor ingresa valores numéricos válidos.")
            return
            
        fecha_final = f"{fecha} {hora}:{minuto}"
        self.callback_guardar(fecha_final)
        self.destroy()


class VistaConfiguracionAcceso(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        
        # Validación de Rol (Seguridad)
        if usuario_sesion.get('rol') not in ['Administrativo', 'Director', 'Admin']:
            lbl_error = ctk.CTkLabel(self, text="No tienes permisos para acceder a este módulo.", font=("Arial", 16, "bold"), text_color="red")
            lbl_error.pack(pady=50)
            return

        # Fuentes
        self.FUEN_TITULO = ("Arial", 22, "bold")
        self.FUEN_TEXTO = ("Arial", 13)

        ctk.CTkLabel(self, text="Configuración de Bloqueo de Calificaciones", font=self.FUEN_TITULO, text_color="#5c6bc0").pack(pady=20)

        # Contenedor del Formulario
        self.frame_form = ctk.CTkFrame(self, width=420)
        self.frame_form.pack(pady=10, padx=20)

        ctk.CTkLabel(self.frame_form, text="📅 Fecha límite de captura:", font=self.FUEN_TEXTO, justify="left").pack(anchor="w", padx=20, pady=(15,2))
        
        # --- SUB-CONTENEDOR HORIZONTAL PARA INPUT Y BOTÓN CALENDARIO ---
        self.frame_input_fecha = ctk.CTkFrame(self.frame_form, fg_color="transparent")
        self.frame_input_fecha.pack(fill="x", padx=20, pady=5)
        
        # Ponemos el entry en "readonly" para evitar errores manuales del usuario
        self.ent_fecha = ctk.CTkEntry(self.frame_input_fecha, font=self.FUEN_TEXTO, state="readonly", width=245)
        self.ent_fecha.pack(side="left", fill="x", expand=True)
        
        self.btn_cal = ctk.CTkButton(self.frame_input_fecha, text="📅", width=40, font=("Arial", 14), command=self.abrir_calendario)
        self.btn_cal.pack(side="right", padx=(5, 0))

        ctk.CTkLabel(self.frame_form, text="💜 Periodos de evaluación a habilitar:", font=self.FUEN_TEXTO).pack(anchor="w", padx=20, pady=(15,2))
        self.combo_periodo = ctk.CTkComboBox(self.frame_form, values=["Todos los Periodos", "1° Parcial", "2° Parcial", "3° Parcial"], width=300, font=self.FUEN_TEXTO)
        self.combo_periodo.pack(padx=20, pady=5)

        btn_guardar = ctk.CTkButton(self.frame_form, text="Guardar Configuración", fg_color="#1a73e8", hover_color="#1557b0", width=250, height=35, command=self.guardar_config)
        btn_guardar.pack(pady=25)

        self.cargar_datos_actuales()

    def abrir_calendario(self):
        fecha_actual = self.ent_fecha.get()
        # Abre el modal interactivo y le delega el retorno seguro de la información
        SelectorFechaHora(self, self.actualizar_campo_fecha, fecha_actual)

    def actualizar_campo_fecha(self, fecha_formateada):
        # Desbloquea momentáneamente para reescribir con el dato limpio del selector
        self.ent_fecha.configure(state="normal")
        self.ent_fecha.delete(0, "end")
        self.ent_fecha.insert(0, fecha_formateada)
        self.ent_fecha.configure(state="readonly")

    def cargar_datos_actuales(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT fecha_limite, periodo_habilitado FROM configuracion_acceso WHERE id = 1")
        res = cursor.fetchone()
        conn.close()
        if res:
            # Si en la BD viene con segundos (ej: 2026-07-06 15:00:00), removemos los últimos 3 caracteres para la vista
            fecha_limite = res[0]
            if len(fecha_limite) > 16:
                fecha_limite = fecha_limite[:16]
                
            self.ent_fecha.configure(state="normal")
            self.ent_fecha.delete(0, "end")
            self.ent_fecha.insert(0, fecha_limite)
            self.ent_fecha.configure(state="readonly")
            
            self.combo_periodo.set(res[1])

    def guardar_config(self):
        fecha_str = self.ent_fecha.get().strip()
        periodo = self.combo_periodo.get()

        if not fecha_str:
            messagebox.showerror("Campo Vacío", "Por favor selecciona una fecha usando el botón del calendario 📅.")
            return

        # Doble validación estricta de estructura antes de impactar en la BD
        try:
            datetime.strptime(fecha_str, "%Y-%m-%d %H:%M")
        except ValueError:
            messagebox.showerror("Error de Formato", "La fecha del campo no cumple con el formato interno. Usa el botón del calendario.")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        # Guardamos agregando los segundos estándar para concordancia con cronómetros externos
        cursor.execute("UPDATE configuracion_acceso SET fecha_limite = ?, periodo_habilitado = ? WHERE id = 1", (fecha_str + ":00", periodo))
        conn.commit()
        conn.close()

        messagebox.showinfo("Éxito", "Restricción de tiempo y periodo guardada correctamente.")