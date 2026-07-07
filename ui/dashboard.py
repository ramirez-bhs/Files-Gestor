import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from config import DB_PATH

# Asegúrate de haber cargado el .ttf previamente con ctk.FontManager.load_font("ruta/al/archivo.ttf")
FUENTE_MENU = ("Arial", 15, "bold")      
FUENTE_GOOGLE_ICONS = ("Material Icons", 16) # Nombre interno de la familia tipográfica de Google

# --- IMPORTAMOS LAS SUB-VENTANAS INDEPENDIENTES ---
from ui.vistas.bienvenida import VistaBienvenida
from ui.vistas.usuarios import VistaUsuarios
from ui.vistas.configuracion import VistaConfiguracion
from ui.vistas.alumnos import VistaAlumnos
from ui.vistas.calificaciones import VistaCalificaciones
from ui.vistas.configuracion_acceso import VistaConfiguracionAcceso

# NUEVAS VISTAS DEL MOTOR DINÁMICO
from ui.vistas.vista_dinamica_archivos import VistaDinamicaArchivos
from ui.vistas.configuracion_pestanas import VistaConfiguracionPestanas

FUENTE_TITULO = ("Arial", 22, "bold")

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, usuario_dict, on_logout):
        super().__init__(parent, fg_color="transparent")

        # Guardamos los datos del diccionario de forma segura
        self.usuario_actual = usuario_dict
        self.rol_actual = usuario_dict.get('rol', 'Usuario')
        self.cargo_actual = usuario_dict.get('cargo_funcion', 'Personal')
        self.on_logout = on_logout

        # 1. MENÚ LATERAL IZQUIERDO
        self.sidebar = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color="#1e1e24")
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Logo interactivo para volver al Inicio / Bienvenida
        self.btn_logo = ctk.CTkButton(self.sidebar, text="Digital 134", font=("Arial", 22, "bold"), text_color="#ffffff", fg_color="transparent", hover=False, command=lambda: self.cambiar_subpantalla("inicio"))
        self.btn_logo.pack(pady=(35, 20))

        # Estructuras de control dinámicas
        self.menus_desplegables = {}
        self.botones_dinamicos_registrados = []
        self.marcos_dinamicos_creados = []

        # Construir marcos base fijos e inicializar la carga dinámica de la BD
        self.construir_marcos_menus_fijos()
        self.reconstruir_menu_dinamico()

        # ==========================================
        # BOTONES FIJOS INFERIORES
        # ==========================================
        self.btn_logout = ctk.CTkButton(self.sidebar, text="Cerrar Sesión", font=FUENTE_MENU, height=40, fg_color="#c62828", hover_color="#b71c1c", command=self.ejecutar_logout)
        self.btn_logout.pack(side="bottom", fill="x", padx=20, pady=(5, 20))

        self.lbl_rol = ctk.CTkLabel(self.sidebar, text=f"Sesión: {self.rol_actual}", font=("Arial", 14, "italic"), text_color="gray")
        self.lbl_rol.pack(side="bottom", pady=5)

        # 2. ÁREA CENTRAL CONTENEDORA
        self.area_central = ctk.CTkFrame(self, fg_color="transparent")
        self.area_central.pack(side="right", expand=True, fill="both", padx=30, pady=30)

        # Cargamos la pantalla de bienvenida directamente al iniciar
        self.cambiar_subpantalla("inicio")

    def construir_marcos_menus_fijos(self):
        """Inicializa los contenedores principales fijos en la barra lateral"""
        # CATEGORÍA 1: DIRECCIÓN ESCOLAR
        self.btn_cat_escolar = ctk.CTkButton(
            self.sidebar, text="Dirección Escolar  ►", font=FUENTE_MENU, 
            height=40, fg_color="transparent", anchor="w", text_color="#e0e0e0",
            command=lambda: self.toggle_menu("escolar", self.btn_cat_escolar, "Dirección Escolar")
        )
        self.btn_cat_escolar.pack(fill="x", padx=15, pady=4)
        self.sub_frame_escolar = ctk.CTkFrame(self.sidebar, fg_color="#16161a", corner_radius=6)
        self.menus_desplegables["escolar"] = (self.sub_frame_escolar, self.btn_cat_escolar, "Dirección Escolar")

        # CATEGORÍA 2: ADMINISTRATIVO
        self.btn_cat_admin = ctk.CTkButton(
            self.sidebar, text="Administrativo  ►", font=FUENTE_MENU, 
            height=40, fg_color="transparent", anchor="w", text_color="#e0e0e0",
            command=lambda: self.toggle_menu("admin", self.btn_cat_admin, "Administrativo")
        )
        self.btn_cat_admin.pack(fill="x", padx=15, pady=4)
        self.sub_frame_admin = ctk.CTkFrame(self.sidebar, fg_color="#16161a", corner_radius=6)
        self.menus_desplegables["admin"] = (self.sub_frame_admin, self.btn_cat_admin, "Administrativo")

        # CATEGORÍA 3: ACADÉMICO
        self.btn_cat_academico = ctk.CTkButton(
            self.sidebar, text="Académico  ►", font=FUENTE_MENU, 
            height=40, fg_color="transparent", anchor="w", text_color="#e0e0e0",
            command=lambda: self.toggle_menu("academico", self.btn_cat_academico, "Académico")
        )
        self.btn_cat_academico.pack(fill="x", padx=15, pady=4)
        self.sub_frame_academico = ctk.CTkFrame(self.sidebar, fg_color="#16161a", corner_radius=6)
        self.menus_desplegables["academico"] = (self.sub_frame_academico, self.btn_cat_academico, "Académico")

        # CATEGORÍA 4: CONTROL DE ACCESO
        self.btn_cat_root = ctk.CTkButton(
            self.sidebar, text="Control de Acceso  ►", font=FUENTE_MENU, 
            height=40, fg_color="transparent", anchor="w", text_color="#e0e0e0",
            command=lambda: self.toggle_menu("root", self.btn_cat_root, "Control de Acceso")
        )
        self.btn_cat_root.pack(fill="x", padx=15, pady=4)
        self.sub_frame_root = ctk.CTkFrame(self.sidebar, fg_color="#16161a", corner_radius=6)
        self.menus_desplegables["root"] = (self.sub_frame_root, self.btn_cat_root, "Control de Acceso")

    def reconstruir_menu_dinamico(self):
        """Limpia los botones dinámicos y vuelve a leer la BD renderizando en tiempo real"""
        # 1. Limpiar elementos dinámicos previos para el renderizado limpio
        for btn in self.botones_dinamicos_registrados:
            try: btn.destroy()
            except Exception: pass
        self.botones_dinamicos_registrados.clear()

        for marco in self.marcos_dinamicos_creados:
            try: marco.destroy()
            except Exception: pass
        self.marcos_dinamicos_creados.clear()

        # Limpiar referencias extras guardadas en el diccionario quitando las 4 raíces fijas
        claves_a_borrar = [k for k in self.menus_desplegables.keys() if k not in ["escolar", "admin", "academico", "root"]]
        for k in claves_a_borrar:
            self.menus_desplegables.pop(k, None)

        # 2. Desplegar sub-botones estáticos protegidos por rol de forma segura
        # Botones de la sección Administrativa
        if self.colaborador_cumple_rol(self.rol_actual, "Administrativo"):
            btn_subir = ctk.CTkButton(self.sub_frame_admin, text="Configurar año/semestre", font=("Arial", 13), height=35, fg_color="transparent", anchor="w", command=lambda: self.cambiar_subpantalla("configuracion"))
            btn_subir.pack(fill="x", padx=(15, 10), pady=2)
            self.botones_dinamicos_registrados.append(btn_subir)
            
            alumnos = ctk.CTkButton(self.sub_frame_admin, text="Carga de alumnos", font=("Arial", 13), height=35, fg_color="transparent", anchor="w", command=lambda: self.cambiar_subpantalla("alumnos"))
            alumnos.pack(fill="x", padx=(15, 10), pady=2)
            self.botones_dinamicos_registrados.append(alumnos)

            btn_config_acceso = ctk.CTkButton(self.sub_frame_admin, text="Programar acceso", font=("Arial", 13), height=35, fg_color="transparent", anchor="w", command=lambda: self.cambiar_subpantalla("config_acceso"))
            btn_config_acceso.pack(fill="x", padx=(15, 10), pady=2)
            self.botones_dinamicos_registrados.append(btn_config_acceso)

            if self.rol_actual == 'Admin':
                btn_crear_pestanas = ctk.CTkButton(self.sub_frame_admin, text="🛠️ Configurar Pestañas", font=("Arial", 13, "bold"), height=35, fg_color="transparent", text_color="#81c784", anchor="w", command=lambda: self.cambiar_subpantalla("configurar_pestanas"))
                btn_crear_pestanas.pack(fill="x", padx=(15, 10), pady=2)
                self.botones_dinamicos_registrados.append(btn_crear_pestanas)

        # Botones de la sección Académica
        btn_reportes = ctk.CTkButton(self.sub_frame_academico, text="Calificaciones", font=("Arial", 13), height=35, fg_color="transparent", anchor="w", command=lambda: self.cambiar_subpantalla("carga_notas"))
        btn_reportes.pack(fill="x", padx=(15, 10), pady=2)
        self.botones_dinamicos_registrados.append(btn_reportes)

        # Botones de la sección Control de Acceso (Solo Admin/Administrativo)
        if self.colaborador_cumple_rol(self.rol_actual, "Administrativo"):
            btn_usuarios = ctk.CTkButton(self.sub_frame_root, text="Control Usuarios", font=("Arial", 13), height=35, fg_color="transparent", text_color="#ffb74d", anchor="w", command=lambda: self.cambiar_subpantalla("usuarios"))
            btn_usuarios.pack(fill="x", padx=(15, 10), pady=2)
            self.botones_dinamicos_registrados.append(btn_usuarios)

        # 3. CARGA DINÁMICA DE APARTADOS DESDE LA BASE DE DATOS
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            # SELECCIONAMOS 'menu_padre' PARA UBICARLA DONDE CORESPONDA
            cursor.execute("SELECT categoria, rol_permitido, menu_padre FROM configuracion_pestanas")
            pestanas_configuradas = cursor.fetchall()
            conn.close()

            mapeo_menus_base = {
                "Dirección Escolar": self.sub_frame_escolar,
                "Administrativo": self.sub_frame_admin,
                "Académico": self.sub_frame_academico,
                "Control de Acceso": self.sub_frame_root
            }

            for cat, rol_req, menu_padre in pestanas_configuradas:
                if self.colaborador_cumple_rol(self.rol_actual, rol_req):
                    
                    # SI EL USUARIO ESCOGIÓ UN MENÚ COMPLETAMENTE NUEVO, LO CREAMOS SOBRE LA MARCHA:
                    if menu_padre not in mapeo_menus_base:
                        nuevo_frame_contenedor = ctk.CTkFrame(self.sidebar, fg_color="#16161a", corner_radius=6)
                        btn_raiz_nuevo = ctk.CTkButton(
                            self.sidebar, text=f"{menu_padre}  ►", font=FUENTE_MENU, 
                            height=40, fg_color="transparent", anchor="w", text_color="#e0e0e0"
                        )
                        btn_raiz_nuevo.pack(fill="x", padx=15, pady=4, before=self.btn_logout)
                        btn_raiz_nuevo.configure(command=lambda f=nuevo_frame_contenedor, b=btn_raiz_nuevo, t=menu_padre: self.toggle_menu_avanzado(f, b, t))
                        
                        self.menus_desplegables[menu_padre] = (nuevo_frame_contenedor, btn_raiz_nuevo, menu_padre)
                        mapeo_menus_base[menu_padre] = nuevo_frame_contenedor
                        
                        self.marcos_dinamicos_creados.extend([btn_raiz_nuevo, nuevo_frame_contenedor])

                    frame_destino = mapeo_menus_base[menu_padre]
                    texto_legible = cat.replace("_", " ").title() if cat != "APF" else "A.P.F."
                    
                    btn_dinamico = ctk.CTkButton(
                        frame_destino, text=texto_legible, font=("Arial", 13), height=35, 
                        fg_color="transparent", anchor="w", command=lambda c=cat: self.cambiar_subpantalla(c)
                    )
                    btn_dinamico.pack(fill="x", padx=(15, 10), pady=2)
                    self.botones_dinamicos_registrados.append(btn_dinamico)

        except Exception as e:
            print(f"Nota en actualización de menú dinámico: {e}")
        
        # Botón Reglamento Escolar fijo al final del menú Dirección Escolar
        self.btn_reglamento = ctk.CTkButton(self.sub_frame_escolar, text="Reglamento Escolar", font=("Arial", 13), height=35, fg_color="transparent", anchor="w", command=lambda: self.cambiar_subpantalla(""))
        self.btn_reglamento.pack(fill="x", padx=(15, 10), pady=2)
        self.botones_dinamicos_registrados.append(self.btn_reglamento)

    def colaborador_cumple_rol(self, rol_usuario, rol_requerido):
        """Validador jerárquico interno de accesos"""
        jerarquia = {"Docente": 1, "Administrativo": 2, "Director": 3, "Admin": 4}
        return jerarquia.get(rol_usuario, 1) >= jerarquia.get(rol_requerido, 2)

    def toggle_menu(self, menu_clave, boton_principal, texto_base):
        """Alterna el despliegue de los 4 menús fijos"""
        frame_objetivo, _, _ = self.menus_desplegables[menu_clave]
        if frame_objetivo.winfo_manager():
            frame_objetivo.pack_forget()
            boton_principal.configure(text=f"{texto_base}  ►")
        else:
            for clave, (frame, btn, txt) in self.menus_desplegables.items():
                frame.pack_forget()
                btn.configure(text=f"{txt}  ►")
            frame_objetivo.pack(after=boton_principal, fill="x", padx=15, pady=(2, 6))
            boton_principal.configure(text=f"{texto_base}  ▼")

    def toggle_menu_avanzado(self, frame_obj, btn_obj, texto_base):
        """Alterna el despliegue de categorías totalmente nuevas creadas desde la interfaz"""
        if frame_obj.winfo_manager():
            frame_obj.pack_forget()
            btn_obj.configure(text=f"{texto_base}  ►")
        else:
            for clave, (frame, btn, txt) in self.menus_desplegables.items():
                frame.pack_forget()
                btn.configure(text=f"{txt}  ►")
            frame_obj.pack(after=btn_obj, fill="x", padx=15, pady=(2, 6))
            btn_obj.configure(text=f"{texto_base}  ▼")

    def ejecutar_logout(self):
        if messagebox.askyesno("Cerrar Sesión", "¿Estás seguro de que deseas salir del sistema?"):
            self.on_logout()
            
    def cambiar_subpantalla(self, vista):
        # 1. Limpiar el área central por completo antes de inyectar la nueva vista
        for widget in self.area_central.winfo_children():
            widget.destroy()

        sub_ventana = None
        dict_usuario = {"rol": self.rol_actual, "nombre": self.usuario_actual}
        
        if vista == "inicio":
            sub_ventana = VistaBienvenida(self.area_central, self.usuario_actual)
        elif vista == "usuarios":
            sub_ventana = VistaUsuarios(self.area_central, self.usuario_actual)
        elif vista == "configuracion":
            sub_ventana = VistaConfiguracion(self.area_central, self.usuario_actual)
        elif vista == "alumnos":
            sub_ventana = VistaAlumnos(self.area_central, self.usuario_actual)
        elif vista == "carga_notas":
            sub_ventana = VistaCalificaciones(self.area_central, self.usuario_actual)
        elif vista == "config_acceso":
            sub_ventana = VistaConfiguracionAcceso(self.area_central, dict_usuario)
        elif vista == "configurar_pestanas":
            # PASAMOS LA FUNCIÓN DE INMEDIATO COMO CALLBACK PARA QUE REACCIONE AL CREAR/ELIMINAR
            sub_ventana = VistaConfiguracionPestanas(
                self.area_central, 
                dict_usuario, 
                callback_actualizar_menu=self.reconstruir_menu_dinamico
            )
            
        # =====================================================================
        # MANEJO DINÁMICO UNIVERSAL PARA EXPEDIENTES DE ARCHIVOS
        # =====================================================================
        else:
            if vista and vista.strip():
                sub_ventana = VistaDinamicaArchivos(self.area_central, dict_usuario, categoria_objetivo=vista)

        # 2. LANZAR EFECTO DE DESPLAZAMIENTO SUAVE
        if sub_ventana:
            sub_ventana.place(relx=0.5, rely=0.56, relwidth=1.0, relheight=1.0, anchor="center")
            self.animar_entrada(sub_ventana, paso=0)

    def animar_entrada(self, ventana, paso):
        cuadros_totales = 12 
        if paso > cuadros_totales:
            ventana.place(relx=0.5, rely=0.5, relwidth=1.0, relheight=1.0, anchor="center")
            return

        progreso = paso / cuadros_totales
        factor_desplazamiento = 1 - (1 - progreso) * (1 - progreso)
        
        rely_inicial = 0.56
        rely_final = 0.50
        nueva_y = rely_inicial - ((rely_inicial - rely_final) * factor_desplazamiento)
        
        try:
            ventana.place_configure(rely=nueva_y)
            self.after(7, lambda: self.animar_entrada(ventana, paso + 1))
        except Exception:
            pass