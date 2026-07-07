import os
import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox
from config import DB_PATH

class VistaConfiguracionPestanas(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion, callback_actualizar_menu=None):
        """
        Panel de Administración de Pestañas con Enfoque Nocturno y Minimalista.
        """
        super().__init__(parent, fg_color="#16161a")
        self.usuario_actual = usuario_sesion
        self.callback_actualizar_menu = callback_actualizar_menu 
        self.inputs_prefijos = []

        # Paleta de Colores Dark Minimalist Consistent
        self.COLOR_FONDO_CARD = "#1e1e24"
        self.COLOR_FONDO_ACCENT = "#2b2b36"
        self.COLOR_TEXTO_PRINCIPAL = "#e0e0e0"
        self.COLOR_TEXTO_MUTED = "#90a4ae"
        self.COLOR_VERDE_BOTON = "#2e7d32"
        self.COLOR_VERDE_HOVER = "#1b5e20"

        # Tipografías elegantes y legibles
        self.FUEN_TITULO = ("Arial", 20, "bold")
        self.FUEN_SUB = ("Arial", 14, "bold")
        self.FUEN_TEXTO = ("Arial", 12)
        self.FUEN_BOTON = ("Arial", 12, "bold")

        # Título Superior
        ctk.CTkLabel(
            self, 
            text="⚙️ Configuración Avanzada de Pestañas Dinámicas", 
            font=self.FUEN_TITULO, 
            text_color="#81c784"
        )
        self.pack(fill="both", expand=True)
        
        # Contenedor de Columnas Principal
        panel_columnas = ctk.CTkFrame(self, fg_color="transparent")
        panel_columnas.pack(expand=True, fill="both", padx=15, pady=5)

        # =====================================================================
        # COLUMNA IZQUIERDA: LISTADO DE PESTAÑAS EXISTENTES
        # =====================================================================
        frame_izq = ctk.CTkFrame(panel_columnas, fg_color=self.COLOR_FONDO_CARD, corner_radius=10)
        frame_izq.pack(side="left", expand=True, fill="both", padx=(5, 10), pady=10)

        ctk.CTkLabel(frame_izq, text="Estructuras Activas", font=self.FUEN_SUB, text_color=self.COLOR_TEXTO_PRINCIPAL).pack(pady=12)

        # Configuración del Treeview con Estética Oscura
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(
            "Pestanas.Treeview", 
            background="#1e1e24", 
            fieldbackground="#1e1e24", 
            foreground="#e0e0e0",
            font=("Arial", 11), 
            rowheight=28
        )
        estilo.configure(
            "Pestanas.Treeview.Heading", 
            background="#2b2b36", 
            foreground="#ffffff",
            font=("Arial", 11, "bold"),
            borderwidth=0
        )
        estilo.map("Pestanas.Treeview", background=[("selected", "#2e7d32")], foreground=[("selected", "#ffffff")])

        self.tabla_pestanas = ttk.Treeview(frame_izq, columns=("modo", "rol", "menu"), style="Pestanas.Treeview")
        self.tabla_pestanas.heading("#0", text="Categoría (ID)", anchor="w")
        self.tabla_pestanas.heading("modo", text="Logística de Archivos", anchor="w")
        self.tabla_pestanas.heading("rol", text="Acceso Mínimo", anchor="center")
        self.tabla_pestanas.heading("menu", text="Menú Ubicación", anchor="w")
        
        self.tabla_pestanas.column("#0", width=120, anchor="w")
        self.tabla_pestanas.column("modo", width=180, anchor="w")
        self.tabla_pestanas.column("rol", width=100, anchor="center")
        self.tabla_pestanas.column("menu", width=130, anchor="w")
        self.tabla_pestanas.pack(expand=True, fill="both", padx=15, pady=5)

        btn_eliminar = ctk.CTkButton(
            frame_izq, 
            text="🗑️ Eliminar Sección", 
            font=self.FUEN_BOTON, 
            fg_color="#c62828", 
            hover_color="#b71c1c",
            command=self.eliminar_pestana
        )
        btn_eliminar.pack(pady=15)

        # =====================================================================
        # COLUMNA DERECHA: CONSTRUCTOR / FORMULARIO MINIMALISTA
        # =====================================================================
        self.frame_der = ctk.CTkScrollableFrame(panel_columnas, width=380, fg_color=self.COLOR_FONDO_CARD, corner_radius=10)
        self.frame_der.pack(side="right", fill="y", padx=(10, 5), pady=10)

        ctk.CTkLabel(self.frame_der, text="Nueva Pestaña Inteligente", font=self.FUEN_SUB, text_color=self.COLOR_TEXTO_PRINCIPAL).pack(pady=10)

        # Campo: Identificador Único
        ctk.CTkLabel(self.frame_der, text="Código de Categoría:", font=self.FUEN_TEXTO, text_color=self.COLOR_TEXTO_MUTED, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.txt_categoria = ctk.CTkEntry(self.frame_der, font=self.FUEN_TEXTO, fg_color=self.COLOR_FONDO_ACCENT, border_width=1, placeholder_text="Mantiene formato y espacios")
        self.txt_categoria.pack(fill="x", padx=15, pady=5)

        # Campo: Rol Permitido
        ctk.CTkLabel(self.frame_der, text="Nivel de Acceso Autorizado:", font=self.FUEN_TEXTO, text_color=self.COLOR_TEXTO_MUTED, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.combo_rol = ctk.CTkOptionMenu(self.frame_der, values=["Docente", "Administrativo", "Director", "Admin"], font=self.FUEN_TEXTO, fg_color=self.COLOR_FONDO_ACCENT, button_color=self.COLOR_FONDO_ACCENT)
        self.combo_rol.pack(fill="x", padx=15, pady=5)
        self.combo_rol.set("Administrativo")

        # Campo Ubicación / Menú Superior
        ctk.CTkLabel(self.frame_der, text="Ubicación / Menú Superior:", font=self.FUEN_TEXTO, text_color=self.COLOR_TEXTO_MUTED, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.combo_menu_padre = ctk.CTkComboBox(self.frame_der, values=["Dirección Escolar", "Administrativo", "Académico", "Control de Acceso"], font=self.FUEN_TEXTO, fg_color=self.COLOR_FONDO_ACCENT, border_width=1)
        self.combo_menu_padre.pack(fill="x", padx=15, pady=5)
        self.combo_menu_padre.set("Dirección Escolar")

        # Campo: Regla de Estructura Logística
        ctk.CTkLabel(self.frame_der, text="Modelo de Almacenamiento:", font=self.FUEN_TEXTO, text_color=self.COLOR_TEXTO_MUTED, anchor="w").pack(fill="x", padx=15, pady=(5, 2))
        self.opciones_modo = [
            "Archivo único - final de semestre",
            "Dos archivos - Semestre A y Semestre B",
            "4 archivos - 2 Semestre A y 2 Semestre B",
            "Personalizado (Definir cantidad N)"
        ]
        self.combo_modo = ctk.CTkOptionMenu(self.frame_der, values=self.opciones_modo, font=self.FUEN_TEXTO, fg_color=self.COLOR_FONDO_ACCENT, button_color=self.COLOR_FONDO_ACCENT, command=self.detectar_cambio_logistica)
        self.combo_modo.pack(fill="x", padx=15, pady=5)

        # Control Checkbox: Subcarpeta por Nombre (SOLUCIONADO: fg_color en lugar de checkbox_color)
        self.check_subcarpeta_var = ctk.IntVar(value=1)
        self.chk_subcarpeta = ctk.CTkCheckBox(
            self.frame_der, 
            text="¿Crear subcarpeta con su nombre?", 
            variable=self.check_subcarpeta_var, 
            font=self.FUEN_TEXTO, 
            text_color=self.COLOR_TEXTO_PRINCIPAL, 
            fg_color=self.COLOR_VERDE_BOTON,
            border_color=self.COLOR_TEXTO_MUTED,
            onvalue=1, 
            offvalue=0
        )
        self.chk_subcarpeta.pack(fill="x", padx=15, pady=12)

        # --- ÁREA DINÁMICA DE PREFIJOS EN CALIENTE ---
        self.card_prefijos = ctk.CTkFrame(self.frame_der, fg_color=self.COLOR_FONDO_ACCENT, corner_radius=8)
        
        self.lbl_pre_ayuda = ctk.CTkLabel(self.card_prefijos, text="¿Cuántos archivos se manejan? (Máx. 25):", font=self.FUEN_TEXTO, text_color=self.COLOR_TEXTO_MUTED)
        self.combo_cantidad = ctk.CTkComboBox(
            self.card_prefijos, 
            values=["1", "2", "3", "4", "5", "6", "7", "8"], 
            width=80, 
            font=self.FUEN_TEXTO, 
            fg_color=self.COLOR_FONDO_CARD, 
            border_width=1,
            button_color=self.COLOR_FONDO_CARD, 
            command=self.redibujar_campos_prefijos
        )
        self.combo_cantidad.bind("<Return>", lambda event: self.redibujar_campos_prefijos(self.combo_cantidad.get()))
        
        self.contenedor_inputs = ctk.CTkFrame(self.card_prefijos, fg_color="transparent")
        self.contenedor_inputs.pack(fill="x", pady=5)

        # Botón Maestro de Guardado
        self.btn_guardar = ctk.CTkButton(
            self.frame_der, 
            text="💾 Guardar e Indexar Sección", 
            font=self.FUEN_BOTON, 
            fg_color=self.COLOR_VERDE_BOTON, 
            hover_color=self.COLOR_VERDE_HOVER, 
            command=self.guardar_pestana
        )
        self.btn_guardar.pack(fill="x", padx=15, pady=20)

        # Inicializar ocultando o mostrando según el modo por defecto
        self.detectar_cambio_logistica(self.opciones_modo[0])
        self.actualizar_tabla_local()

    def detectar_cambio_logistica(self, modo_elegido):
        """Oculta por completo la tarjeta de prefijos si el modo es estándar."""
        self.card_prefijos.pack_forget()
        self.lbl_pre_ayuda.pack_forget()
        self.combo_cantidad.pack_forget()
        
        for widget in self.contenedor_inputs.winfo_children():
            widget.destroy()
        self.inputs_prefijos.clear()

        if modo_elegido == "Personalizado (Definir cantidad N)":
            self.card_prefijos.pack(fill="x", padx=15, pady=5, before=self.btn_guardar)
            self.lbl_pre_ayuda.pack(pady=(10, 2))
            self.combo_cantidad.pack(pady=5)
            self.combo_cantidad.set("4") 
            self.redibujar_campos_prefijos("4")

    def redibujar_campos_prefijos(self, cantidad_str):
        """Renderiza dinámicamente las cajas de texto para los prefijos manuales personalizados."""
        try:
            cantidad = int(str(cantidad_str).strip())
            if cantidad < 1: cantidad = 1
            elif cantidad > 25:
                cantidad = 25
                messagebox.showwarning("Límite excedido", "El número máximo de archivos personalizados es 25.")
        except ValueError:
            cantidad = 4
            
        self.combo_cantidad.set(str(cantidad))

        for widget in self.contenedor_inputs.winfo_children():
            widget.destroy()
        self.inputs_prefijos.clear()

        for i in range(cantidad):
            lbl = ctk.CTkLabel(self.contenedor_inputs, text=f"Prefijo Archivo #{i+1}:", font=("Arial", 11), text_color=self.COLOR_TEXTO_MUTED, anchor="w")
            lbl.pack(fill="x", padx=15, pady=(4, 1))
            
            entry = ctk.CTkEntry(self.contenedor_inputs, font=self.FUEN_TEXTO, fg_color=self.COLOR_FONDO_CARD, border_width=1)
            entry.pack(fill="x", padx=15, pady=(0, 5))
            entry.insert(0, f"Momento {i+1}")
                
            self.inputs_prefijos.append(entry)

    def actualizar_tabla_local(self):
        """Lee la BD y rellena la tabla de control del lado izquierdo."""
        for item in self.tabla_pestanas.get_children():
            self.tabla_pestanas.delete(item)

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT categoria, modo_estructura, rol_permitido, menu_padre FROM configuracion_pestanas ORDER BY categoria ASC")
            filas = cursor.fetchall()
            conn.close()

            for cat, modo, rol, menu in filas:
                self.tabla_pestanas.insert("", "end", iid=cat, text=cat, values=(modo, rol, menu or "No asignado"))
        except Exception as e:
            print(f"Error cargando tabla de pestañas: {e}")

    def guardar_pestana(self):
        """Guarda respetando la nomenclatura e inyectando los datos correctos sin errores de SQL."""
        cat = self.txt_categoria.get().strip() 
        rol_perm = self.combo_rol.get()
        menu_elegido = self.combo_menu_padre.get() 
        modo_interno = self.combo_modo.get()
        subcarpeta = self.check_subcarpeta_var.get()

        if not cat:
            messagebox.showwarning("Atención", "Escribe un código o nombre identificador para la pestaña.")
            return

        # Mapeo exacto de los momentos fijos para mantener la consistencia del árbol
        if modo_interno == "Archivo único - final de semestre":
            momentos = "Final"
        elif modo_interno == "Dos archivos - Semestre A y Semestre B":
            momentos = "Semestre A,Semestre B"
        elif modo_interno == "4 archivos - 2 Semestre A y 2 Semestre B":
            momentos = "Parcial 1 Semestre A,Parcial 2 Semestre A,Parcial 1 Semestre B,Parcial 2 Semestre B"
        else:
            # Modo Personalizado
            prefijos_lista = []
            for inp in self.inputs_prefijos:
                valor = inp.get().strip()
                if valor:
                    prefijos_lista.append(valor)

            if not prefijos_lista:
                messagebox.showwarning("Atención", "Debes definir al menos un prefijo para guardar la sección personalizada.")
                return
            momentos = ",".join(prefijos_lista)

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # SOLUCIONADO: Columnas ordenadas y vinculadas perfectamente con sus variables correspondientes (6 campos)
            cursor.execute("""
                INSERT INTO configuracion_pestanas (categoria, modo_estructura, lleva_subcarpeta, rol_permitido, momentos_definidos, menu_padre)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (cat, modo_interno, subcarpeta, rol_perm, momentos, menu_elegido))
            
            conn.commit()
            conn.close()

            messagebox.showinfo("Éxito", f"Pestaña '{cat}' agregada exitosamente al menú '{menu_elegido}'.")
            
            self.txt_categoria.delete(0, "end")
            self.actualizar_tabla_local()

            if self.callback_actualizar_menu:
                self.callback_actualizar_menu()

        except sqlite3.IntegrityError:
            messagebox.showerror("Error", f"La categoría '{cat}' ya se encuentra registrada en el sistema.")
        except Exception as e:
            messagebox.showerror("Error SQL", f"No se pudo guardar:\n{e}")

    def eliminar_pestana(self):
        """Elimina físicamente la regla seleccionada en el árbol y actualiza la UI."""
        seleccion = self.tabla_pestanas.selection() 
        if not seleccion:
            messagebox.showwarning("Atención", "Por favor, selecciona una pestaña de la lista para eliminar.")
            return
            
        id_registro = seleccion[0]
        
        if messagebox.askyesno("Confirmar", f"¿Estás seguro de que deseas eliminar la pestaña '{id_registro}' de la estructura?"):
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM configuracion_pestanas WHERE categoria = ?", (id_registro,))
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Éxito", f"Pestaña '{id_registro}' removida correctamente.")
                
                self.actualizar_tabla_local()
                
                if self.callback_actualizar_menu:
                    self.callback_actualizar_menu()
            except Exception as e:
                messagebox.showerror("Error", f"Falló la eliminación: {e}")