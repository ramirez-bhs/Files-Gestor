import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime
from config import DB_PATH

class VistaCalificaciones(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        self.usuario_actual = usuario_sesion

        # Fuentes
        self.FUEN_TITULO = ("Arial", 22, "bold")
        self.FUEN_SUB = ("Arial", 14, "bold")
        self.FUEN_TEXTO = ("Arial", 13)

        # Estado de tarjetas expandidas {matricula: True/False}
        self.tarjetas_estados = {}
        # Contenedores dinámicos de tarjetas
        self.tarjetas_widgets = {}

        # Título
        lbl_titulo = ctk.CTkLabel(self, text="Captura y Gestión de Calificaciones", font=self.FUEN_TITULO, text_color="#5c6bc0")
        lbl_titulo.pack(pady=(10, 15))

        # --- PANEL SUPERIOR DE FILTROS ---
        self.frame_filtros = ctk.CTkFrame(self)
        self.frame_filtros.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(self.frame_filtros, text="Ciclo Escolar:", font=self.FUEN_TEXTO).grid(row=0, column=0, padx=10, pady=15)
        self.combo_ciclo = ctk.CTkComboBox(self.frame_filtros, font=self.FUEN_TEXTO, width=140)
        self.combo_ciclo.grid(row=0, column=1, padx=5, pady=15)

        ctk.CTkLabel(self.frame_filtros, text="Semestre:", font=self.FUEN_TEXTO).grid(row=0, column=2, padx=10, pady=15)
        self.combo_semestre = ctk.CTkComboBox(self.frame_filtros, values=["1", "2", "3", "4", "5", "6"], font=self.FUEN_TEXTO, width=120)
        self.combo_semestre.grid(row=0, column=3, padx=5, pady=15)

        ctk.CTkLabel(self.frame_filtros, text="Grupo:", font=self.FUEN_TEXTO).grid(row=0, column=4, padx=10, pady=15)
        self.combo_grupo = ctk.CTkComboBox(self.frame_filtros, font=self.FUEN_TEXTO, width=100)
        self.combo_grupo.grid(row=0, column=5, padx=5, pady=15)

        btn_buscar = ctk.CTkButton(self.frame_filtros, text="🔍 Cargar Alumnos", fg_color="#5c6bc0", hover_color="#3f51b5", width=140, command=self.cargar_lista_alumnos)
        btn_buscar.grid(row=0, column=6, padx=20, pady=15)

        self.cargar_catalogos_iniciales()

        # --- ÁREA CENTRAL CLASIFICADA (SCROLLABLE) ---
        self.area_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.area_scroll.pack(expand=True, fill="both", padx=15, pady=10)

    def cargar_catalogos_iniciales(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT nombre_ciclo FROM ciclos_escolares")
        ciclos = [c[0] for c in cursor.fetchall()]
        if ciclos: self.combo_ciclo.configure(values=ciclos); self.combo_ciclo.set(ciclos[-1])
        
        cursor.execute("SELECT nombre_grupo FROM grupos")
        grupos = [g[0] for g in cursor.fetchall()]
        if grupos: self.combo_grupo.configure(values=grupos); self.combo_grupo.set(grupos[0])
        conn.close()

    def cargar_lista_alumnos(self):
        # Limpiar pantalla anterior
        for widget in self.area_scroll.winfo_children():
            widget.destroy()
        self.tarjetas_estados.clear()
        self.tarjetas_widgets.clear()

        ciclo = self.combo_ciclo.get()
        semestre = f"{self.combo_semestre.get()}° Semestre"
        grupo = self.combo_grupo.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT a.matricula, a.nombre || ' ' || a.apellido_paterno || ' ' || IFNULL(a.apellido_materno, '') 
            FROM alumnos a
            JOIN inscripciones i ON a.matricula = i.matricula_alumno
            JOIN ciclos_escolares c ON i.id_ciclo = c.id
            JOIN grupos g ON i.id_grupo = g.id
            WHERE c.nombre_ciclo = ? AND i.semestre = ? AND g.nombre_grupo = ?
            ORDER BY a.apellido_paterno ASC, a.nombre ASC
        """, (ciclo, semestre, group := grupo))
        
        alumnos = cursor.fetchall()
        conn.close()

        if not alumnos:
            lbl_vacio = ctk.CTkLabel(self.area_scroll, text="No hay alumnos inscritos en este grupo.", font=self.FUEN_SUB, text_color="gray")
            lbl_vacio.pack(pady=40)
            return

        for matricula, nombre_completo in alumnos:
            self.tarjetas_estados[matricula] = False
            self.crear_tarjeta_alumno(matricula, nombre_completo)

    def crear_tarjeta_alumno(self, matricula, nombre_completo):
        frame_tarjeta = ctk.CTkFrame(self.area_scroll, fg_color="#2b2b2b", border_width=1, border_color="#3d3d3d")
        frame_tarjeta.pack(fill="x", padx=10, pady=6)

        frame_encabezado = ctk.CTkFrame(frame_tarjeta, fg_color="transparent", cursor="hand2")
        frame_encabezado.pack(fill="x", padx=10, pady=5)

        lbl_nombre = ctk.CTkLabel(frame_encabezado, text=nombre_completo, font=self.FUEN_SUB, text_color="#e0e0e0")
        lbl_nombre.pack(side="left", padx=10, pady=8)

        lbl_mat = ctk.CTkLabel(frame_encabezado, text=f"Matrícula: {matricula}", font=self.FUEN_TEXTO, text_color="gray")
        lbl_mat.pack(side="right", padx=20)

        frame_desplegable = ctk.CTkFrame(frame_tarjeta, fg_color="#212121")
        self.tarjetas_widgets[matricula] = frame_desplegable

        frame_encabezado.bind("<Button-1>", lambda e, m=matricula: self.conmutar_tarjeta(m))
        lbl_nombre.bind("<Button-1>", lambda e, m=matricula: self.conmutar_tarjeta(m))

    def conmutar_tarjeta(self, matricula):
        if self.tarjetas_estados[matricula]:
            self.tarjetas_widgets[matricula].pack_forget()
            self.tarjetas_estados[matricula] = False
        else:
            self.construir_rejilla_notas(matricula, self.tarjetas_widgets[matricula])
            self.tarjetas_widgets[matricula].pack(fill="x", padx=10, pady=(0, 10))
            self.tarjetas_estados[matricula] = True

    def construir_rejilla_notas(self, matricula, contenedor):
        for w in contenedor.winfo_children(): w.destroy()

        semestre_num = int(self.combo_semestre.get())
        ciclo = self.combo_ciclo.get()

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Obtener materias configuradas
        cursor.execute("SELECT id, nombre_materia, tipo_evaluacion FROM materias WHERE semestre = ? ORDER BY orden_visual ASC", (semestre_num,))
        materias = cursor.fetchall()

        # --- CONSULTA DE RESTRICCIÓN (CANDADO DE TIEMPO) ---
        cursor.execute("SELECT fecha_limite, periodo_habilitado FROM configuracion_acceso WHERE id = 1")
        limite_db, periodo_db = cursor.fetchone()
        tiempo_expirado = datetime.now() > datetime.strptime(limite_db, "%Y-%m-%d %H:%M:%S")

        # Configuración del grid dinámico
        contenedor.grid_columnconfigure(0, weight=3, uniform="notas")
        contenedor.grid_columnconfigure(1, weight=1, uniform="notas")
        contenedor.grid_columnconfigure(2, weight=1, uniform="notas")
        contenedor.grid_columnconfigure(3, weight=1, uniform="notas")
        contenedor.grid_columnconfigure(4, weight=1, uniform="notas")

        headers = ["Asignatura / Materia", "1° Parcial", "2° Parcial", "3° Parcial", "Semestral"]
        for col_idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(contenedor, text=text, font=("Arial", 12, "bold"), text_color="#5c6bc0")
            if col_idx == 0:
                # Si col_idx == 0 se alinea a la izquierda ("w"), de lo contrario se queda centrado automáticamente
                lbl.grid(row=0, column=col_idx, padx=10, pady=5, sticky="w" if col_idx==0 else "")
            else:
                lbl.grid(row=0, column=col_idx, padx=10, pady=10, sticky="nsew")

        inputs_alumno = {}

        for row_idx, (id_materia, nombre_mat, tipo_eval) in enumerate(materias, start=1):
            lbl_mat = ctk.CTkLabel(contenedor, text=nombre_mat, font=self.FUEN_TEXTO, text_color="white", anchor="w")
            lbl_mat.grid(row=row_idx, column=0, padx=(40, 10), pady=6, sticky="ew")

            cursor.execute("""
                SELECT parcial_1, parcial_2, parcial_3, final_semestral FROM calificaciones 
                WHERE matricula_alumno = ? AND id_materia = ? AND id_ciclo = (SELECT id FROM ciclos_escolares WHERE nombre_ciclo = ?)
            """, (matricula, id_materia, ciclo))
            notas_existentes = cursor.fetchone()
            if not notas_existentes: notas_existentes = (None, None, None, None)

            inputs_alumno[id_materia] = []

            for col_p in range(1, 5):
                valor_inicial = "" if notas_existentes[col_p-1] is None else str(notas_existentes[col_p-1])
                
                frame_celda = ctk.CTkFrame(contenedor, fg_color="transparent")
                frame_celda.grid(row=row_idx, column=col_p, sticky="nsew")

                # Evaluar regla de negocio para deshabilitar la captura
                bloquear_campo = False
                if tiempo_expirado:
                    bloquear_campo = True
                elif periodo_db != "Todos los Periodos":
                    if periodo_db == "1° Parcial" and col_p != 1: bloquear_campo = True
                    elif periodo_db == "2° Parcial" and col_p != 2: bloquear_campo = True
                    elif periodo_db == "3° Parcial" and col_p != 3: bloquear_campo = True

                if tipo_eval == "Numérica" or col_p == 4:
                    ent_nota = ctk.CTkEntry(frame_celda, width=75, height=28, font=self.FUEN_TEXTO, justify="center")
                    ent_nota.insert(0, valor_inicial)
                    if bloquear_campo or col_p == 4: 
                        # Pintar texto de color verde si está aprobado, rojo si reprobó
                        color_texto = "gray"
                        if col_p == 4 and valor_inicial:
                            try: color_texto = "#4caf50" if float(valor_inicial) >= 6 else "#f44336"
                            except ValueError: pass
                        ent_nota.configure(state="readonly", fg_color="#2b2b2b", text_color=color_texto) 
                    ent_nota.pack(expand=True, pady=4)
                    inputs_alumno[id_materia].append(ent_nota)
                else:
                    combo_cual = ctk.CTkComboBox(frame_celda, values=["", "Acreditado", "No acreditado"], width=110, height=28, font=("Arial", 11), justify="center")
                    combo_cual.set(valor_inicial)
                    if bloquear_campo:
                        combo_cual.configure(state="disabled")
                    combo_cual.pack(expand=True, pady=4)
                    inputs_alumno[id_materia].append(combo_cual)

        conn.close()

        # Botón para guardar las notas (Se oculta o inhabilita si el tiempo expiró)
        btn_guardar_notas = ctk.CTkButton(contenedor, text="💾 Guardar Calificaciones", font=("Arial", 13, "bold"), fg_color="#2e7d32", hover_color="#1b5e20", width=220, height=35,
                                          command=lambda: self.guardar_notas_bd(matricula, inputs_alumno))
        if tiempo_expirado:
            btn_guardar_notas.configure(state="disabled", text="🔒 Captura Cerrada", fg_color="#37474f")
        btn_guardar_notas.grid(row=len(materias)+1, column=0, columnspan=5, pady=(15, 5))

    def guardar_notas_bd(self, matricula, inputs_alumno):
        ciclo = self.combo_ciclo.get()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM ciclos_escolares WHERE nombre_ciclo = ?", (ciclo,))
        id_ciclo = cursor.fetchone()[0]

        try:
            for id_materia, lista_widgets in inputs_alumno.items():
                p1 = lista_widgets[0].get().strip()
                p2 = lista_widgets[1].get().strip()
                p3 = lista_widgets[2].get().strip()

                promedio = None
                try:
                    v1 = float(p1) if p1 else None
                    v2 = float(p2) if p2 else None
                    v3 = float(p3) if p3 else None
                    
                    if v1 is not None and v2 is not None and v3 is not None:
                        promedio = round((v1 + v2 + v3) / 3, 1)
                except ValueError:
                    # Lógica cualitativa con palabras completas ignorando mayúsculas/minúsculas
                    if p1.upper() == "ACREDITADO" and p2.upper() == "ACREDITADO" and p3.upper() == "ACREDITADO": 
                        promedio = "Acreditado"
                    elif p1 or p2 or p3: 
                        promedio = "No acreditado"

                cursor.execute("SELECT id FROM calificaciones WHERE matricula_alumno = ? AND id_materia = ? AND id_ciclo = ?", (matricula, id_materia, id_ciclo))
                existe = cursor.fetchone()

                if existe:
                    cursor.execute("""
                        UPDATE calificaciones SET parcial_1=?, parcial_2=?, parcial_3=?, final_semestral=? 
                        WHERE matricula_alumno=? AND id_materia=? AND id_ciclo=?
                    """, (p1 if p1 else None, p2 if p2 else None, p3 if p3 else None, promedio, matricula, id_materia, id_ciclo))
                else:
                    cursor.execute("""
                        INSERT INTO calificaciones (matricula_alumno, id_materia, id_ciclo, parcial_1, parcial_2, parcial_3, final_semestral)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (matricula, id_materia, id_ciclo, p1 if p1 else None, p2 if p2 else None, p3 if p3 else None, promedio))

            conn.commit()
            messagebox.showinfo("Éxito", "Calificaciones guardadas y promedio actualizado correctamente.")
            self.construir_rejilla_notas(matricula, self.tarjetas_widgets[matricula])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron salvar los datos: {str(e)}")
        finally:
            conn.close()