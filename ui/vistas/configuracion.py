import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
import sqlite3
import pandas as pd  # Importante para procesar y generar archivos Excel/CSV
from config import DB_PATH

class VistaConfiguracion(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        self.usuario_actual = usuario_sesion

        # Variables de control para la edición de materias
        self.materia_id_edicion = None  # Almacena el ID cuando estamos editando

        # Fuentes estándar
        self.FUEN_TITULO = ("Arial", 22, "bold")
        self.FUEN_SUB = ("Arial", 16, "bold")
        self.FUEN_TEXTO = ("Arial", 14)
        self.FUEN_BOTON = ("Arial", 13, "bold")

        lbl_titulo = ctk.CTkLabel(self, text="Configuración del Sistema y Catálogos", font=self.FUEN_TITULO, text_color="#5c6bc0")
        lbl_titulo.pack(pady=(10, 20))

        self.pestanas = ctk.CTkTabview(self, segmented_button_selected_color="#5c6bc0", segmented_button_selected_hover_color="#3f51b5")
        self.pestanas.pack(expand=True, fill="both", padx=10, pady=10)

        self.tab_ciclos = self.pestanas.add("Ciclos Escolares")
        self.tab_grupos = self.pestanas.add("Grupos")
        self.tab_materias = self.pestanas.add("Materias")

        self.inicializar_tab_ciclos()
        self.inicializar_tab_grupos()
        self.inicializar_tab_materias()

    def inicializar_tab_ciclos(self):
        frame_form = ctk.CTkFrame(self.tab_ciclos, width=280)
        frame_form.pack(side="left", fill="y", padx=10, pady=10)
        frame_form.pack_propagate(False)
        ctk.CTkLabel(frame_form, text="Nuevo Ciclo Escolar", font=self.FUEN_SUB).pack(pady=15)
        self.ent_ciclo = ctk.CTkEntry(frame_form, placeholder_text="Ej. 2026-2027", font=self.FUEN_TEXTO)
        self.ent_ciclo.pack(pady=10, padx=15, fill="x")
        btn_guardar = ctk.CTkButton(frame_form, text="Registrar Ciclo", fg_color="#2e7d32", hover_color="#1b5e20", command=self.guardar_ciclo)
        btn_guardar.pack(pady=20, padx=15, fill="x")
        frame_tabla = ctk.CTkFrame(self.tab_ciclos)
        frame_tabla.pack(side="right", expand=True, fill="both", padx=10, pady=10)
        self.tabla_ciclos = ttk.Treeview(frame_tabla, columns=("id", "nombre"), show="headings")
        self.tabla_ciclos.heading("id", text="ID")
        self.tabla_ciclos.heading("nombre", text="Ciclo Escolar")
        self.tabla_ciclos.column("id", width=60, anchor="center")
        self.tabla_ciclos.pack(expand=True, fill="both", padx=10, pady=10)
        self.actualizar_tabla_ciclos()

    def guardar_ciclo(self):
        ciclo = self.ent_ciclo.get().strip()
        if not ciclo: return
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO ciclos_escolares (nombre_ciclo) VALUES (?)", (ciclo,))
            conn.commit()
            self.ent_ciclo.delete(0, 'end')
            self.actualizar_tabla_ciclos()
        except sqlite3.IntegrityError: messagebox.showerror("Error", "Ya existe.")
        finally: conn.close()

    def actualizar_tabla_ciclos(self):
        for row in self.tabla_ciclos.get_children(): self.tabla_ciclos.delete(row)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre_ciclo FROM ciclos_escolares")
        for c in cursor.fetchall(): self.tabla_ciclos.insert("", "end", values=c)
        conn.close()

    def inicializar_tab_grupos(self):
        frame_form = ctk.CTkFrame(self.tab_grupos, width=280)
        frame_form.pack(side="left", fill="y", padx=10, pady=10)
        frame_form.pack_propagate(False)
        ctk.CTkLabel(frame_form, text="Nuevo Grupo", font=self.FUEN_SUB).pack(pady=15)
        self.ent_grupo = ctk.CTkEntry(frame_form, placeholder_text="Ej. A, B", font=self.FUEN_TEXTO)
        self.ent_grupo.pack(pady=10, padx=15, fill="x")
        btn_guardar = ctk.CTkButton(frame_form, text="Registrar Grupo", fg_color="#2e7d32", hover_color="#1b5e20", command=self.guardar_grupo)
        btn_guardar.pack(pady=20, padx=15, fill="x")
        frame_tabla = ctk.CTkFrame(self.tab_grupos)
        frame_tabla.pack(side="right", expand=True, fill="both", padx=10, pady=10)
        self.tabla_grupos = ttk.Treeview(frame_tabla, columns=("id", "nombre"), show="headings")
        self.tabla_grupos.heading("id", text="ID")
        self.tabla_grupos.heading("nombre", text="Grupo")
        self.tabla_grupos.column("id", width=60, anchor="center")
        self.tabla_grupos.pack(expand=True, fill="both", padx=10, pady=10)
        self.actualizar_tabla_grupos()

    def guardar_grupo(self):
        grupo = self.ent_grupo.get().strip().upper()
        if not grupo: return
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO grupos (nombre_grupo) VALUES (?)", (grupo,))
            conn.commit()
            self.ent_grupo.delete(0, 'end')
            self.actualizar_tabla_grupos()
        except sqlite3.IntegrityError: messagebox.showerror("Error", "Ya existe.")
        finally: conn.close()

    def actualizar_tabla_grupos(self):
        for row in self.tabla_grupos.get_children(): self.tabla_grupos.delete(row)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre_grupo FROM grupos")
        for g in cursor.fetchall(): self.tabla_grupos.insert("", "end", values=g)
        conn.close()

    # =========================================================================
    # PESTAÑA 3: MATERIAS (CON ORDEN SPOTIFY Y HERRAMIENTAS EXCEL COMPLETAS)
    # =========================================================================
    def inicializar_tab_materias(self):
        # Formulario izquierdo de captura (Ajustamos el tamaño para que entren los nuevos botones)
        self.frame_form_mat = ctk.CTkFrame(self.tab_materias, width=280)
        self.frame_form_mat.pack(side="left", fill="y", padx=10, pady=10)
        self.frame_form_mat.pack_propagate(False)

        self.lbl_form_materia = ctk.CTkLabel(self.frame_form_mat, text="Registrar Materia", font=self.FUEN_SUB)
        self.lbl_form_materia.pack(pady=10)
        
        self.ent_materia = ctk.CTkEntry(self.frame_form_mat, placeholder_text="Nombre de la Materia", font=self.FUEN_TEXTO)
        self.ent_materia.pack(pady=5, padx=15, fill="x")

        ctk.CTkLabel(self.frame_form_mat, text="Semestre correspondiente:", font=self.FUEN_TEXTO).pack(pady=(5,0))
        self.combo_semestre = ctk.CTkComboBox(self.frame_form_mat, values=["1", "2", "3", "4", "5", "6"], font=self.FUEN_TEXTO)
        self.combo_semestre.pack(pady=5, padx=15, fill="x")

        ctk.CTkLabel(self.frame_form_mat, text="Tipo de Evaluación:", font=self.FUEN_TEXTO).pack(pady=(5,0))
        self.combo_tipo = ctk.CTkComboBox(self.frame_form_mat, values=["Numérica", "Cualitativa"], font=self.FUEN_TEXTO)
        self.combo_tipo.pack(pady=5, padx=15, fill="x")

        self.btn_guardar_materia = ctk.CTkButton(self.frame_form_mat, text="Registrar Materia", font=self.FUEN_BOTON, fg_color="#2e7d32", hover_color="#1b5e20", command=self.guardar_materia)
        self.btn_guardar_materia.pack(pady=10, padx=15, fill="x")

        self.btn_cancelar_edicion = ctk.CTkButton(self.frame_form_mat, text="Cancelar Edición", font=self.FUEN_BOTON, fg_color="#c62828", hover_color="#b71c1c", command=self.limpiar_formulario_materia)

        # --- SEPARADOR VISUAL Y HERRAMIENTAS DE EXCEL ---
        separador = ctk.CTkLabel(self.frame_form_mat, text="───────────────────", text_color="gray")
        separador.pack(pady=2)

        lbl_masivo = ctk.CTkLabel(self.frame_form_mat, text="Herramientas de Excel", font=("Arial", 12, "bold"), text_color="#1e88e5")
        lbl_masivo.pack(pady=2)

        # Botón para descargar la plantilla limpia
        btn_plantilla = ctk.CTkButton(self.frame_form_mat, text="📋 Descargar Plantilla .xlsx", font=self.FUEN_BOTON, fg_color="#78909c", hover_color="#607d8b", command=self.descargar_plantilla_materia)
        btn_plantilla.pack(pady=4, padx=15, fill="x")

        # Botón para subir la plantilla llena
        btn_masivo = ctk.CTkButton(self.frame_form_mat, text="📥 Carga Masiva (Excel/CSV)", font=self.FUEN_BOTON, fg_color="#1e88e5", hover_color="#1565c0", command=self.importar_materias_masivo)
        btn_masivo.pack(pady=4, padx=15, fill="x")

        # Contenedor central para la tabla y los controles de orden
        frame_contenido_tabla = ctk.CTkFrame(self.tab_materias)
        frame_contenido_tabla.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        # La Tabla Treeview
        self.tabla_materias = ttk.Treeview(frame_contenido_tabla, columns=("id", "nombre", "semestre", "tipo", "orden"), show="headings")
        self.tabla_materias.heading("id", text="ID")
        self.tabla_materias.heading("nombre", text="Materia")
        self.tabla_materias.heading("semestre", text="Semestre")
        self.tabla_materias.heading("tipo", text="Evaluación")
        self.tabla_materias.heading("orden", text="Posición")
        
        self.tabla_materias.column("id", width=40, anchor="center")
        self.tabla_materias.column("semestre", width=70, anchor="center")
        self.tabla_materias.column("orden", width=70, anchor="center")
        self.tabla_materias.pack(side="left", expand=True, fill="both", padx=(10, 5), pady=10)

        # PANEL DERECHO DE CONTROL (Botones estilo Reproductor Spotify)
        frame_controles_orden = ctk.CTkFrame(frame_contenido_tabla, width=60, fg_color="transparent")
        frame_controles_orden.pack(side="right", fill="y", padx=(0, 10), pady=40)

        btn_arriba = ctk.CTkButton(frame_controles_orden, text="▲\nSubir", font=("Arial", 12, "bold"), width=50, height=60, fg_color="#5c6bc0", hover_color="#3f51b5", command=lambda: self.mover_materia(-1))
        btn_arriba.pack(pady=10)

        btn_abajo = ctk.CTkButton(frame_controles_orden, text="Abajo\n▼", font=("Arial", 12, "bold"), width=50, height=60, fg_color="#5c6bc0", hover_color="#3f51b5", command=lambda: self.mover_materia(1))
        btn_abajo.pack(pady=10)

        # Evento de Doble Clic para editar materia
        self.tabla_materias.bind("<Double-1>", self.cargar_materia_a_editar)

        self.actualizar_tabla_materias()

    def guardar_materia(self):
        nombre = self.ent_materia.get().strip()
        semestre = self.combo_semestre.get()
        tipo = self.combo_tipo.get()

        if not nombre:
            messagebox.showwarning("Campo vacío", "Escribe el nombre de la materia.")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        try:
            if self.materia_id_edicion is None:
                cursor.execute("SELECT COUNT(*) FROM materias WHERE semestre = ?", (int(semestre),))
                total_actual = cursor.fetchone()[0]
                nuevo_orden = total_actual + 1

                cursor.execute("INSERT INTO materias (nombre_materia, semestre, tipo_evaluacion, orden_visual) VALUES (?, ?, ?, ?)", 
                               (nombre, int(semestre), tipo, nuevo_orden))
                messagebox.showinfo("Éxito", f"Materia '{nombre}' registrada al final de la lista.")
            else:
                cursor.execute("UPDATE materias SET nombre_materia = ?, semestre = ?, tipo_evaluacion = ? WHERE id = ?",
                               (nombre, int(semestre), tipo, self.materia_id_edicion))
                messagebox.showinfo("Actualizado", "La materia ha sido modificada con éxito.")
                
            conn.commit()
            self.limpiar_formulario_materia()
            self.actualizar_tabla_materias()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Esa materia ya está registrada en el mismo semestre.")
        finally:
            conn.close()

    # --- NUEVA FUNCIÓN PARA DESCARGAR LA PLANTILLA EXCEL ---
    def descargar_plantilla_materia(self):
        # Preguntar al usuario dónde guardar la plantilla (.xlsx)
        ruta_guardar = filedialog.asksaveasfilename(
            title="Guardar Plantilla de Materias",
            defaultextension=".xlsx",
            filetypes=[("Archivo de Excel", "*.xlsx")],
            initialfile="Plantilla_Importacion_Materias.xlsx"
        )
        if not ruta_guardar:
            return # El usuario canceló la descarga

        try:
            # Estructuramos un DataFrame vacío con las columnas exactas requeridas por la Base de Datos
            # Agregamos dos filas con datos ficticios reales para guiar al usuario
            datos_ejemplo = {
                "nombre_materia": ["Matemáticas I", "Ética y Valores I", "Taller de Lectura II"],
                "semestre": [1, 1, 2],
                "tipo_evaluacion": ["Numérica", "Cualitativa", "Numérica"],
                "orden_visual": [1, 2, 1]
            }
            df_plantilla = pd.DataFrame(datos_ejemplo)

            # Exportamos limpiamente usando pandas
            df_plantilla.to_excel(ruta_guardar, index=False)
            messagebox.showinfo("Plantilla Generada", f"La plantilla se descargó correctamente en:\n\n{ruta_guardar}\n\nNota: Puedes borrar o reemplazar los ejemplos incluidos.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar la plantilla:\n{e}")

    # --- FUNCIÓN DE IMPORTACIÓN MASIVA ---
    def importar_materias_masivo(self):
        ruta_archivo = filedialog.askopenfilename(
            title="Seleccionar listado de materias",
            filetypes=[("Archivos de Excel", "*.xlsx *.xls"), ("Archivos CSV", "*.csv")]
        )
        if not ruta_archivo:
            return

        try:
            if ruta_archivo.endswith('.csv'):
                df = pd.read_csv(ruta_archivo)
            else:
                df = pd.read_excel(ruta_archivo)

            df.columns = df.columns.str.strip()

            # Validación de columnas estructurales
            if 'nombre_materia' not in df.columns or 'semestre' not in df.columns:
                messagebox.showerror("Columnas Inválidas", "El formato requiere al menos las columnas: 'nombre_materia' y 'semestre'.")
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cargados = 0
            omitidos = 0

            for _, fila in df.iterrows():
                nombre = str(fila['nombre_materia']).strip()
                if not nombre or nombre.lower() == "nan":
                    continue # Salta filas vacías accidentales en Excel
                try:
                    semestre = int(fila['semestre'])
                    if semestre < 1 or semestre > 6: raise ValueError
                except:
                    omitidos += 1
                    continue # Salta renglones rotos

                tipo_eval = str(fila.get('tipo_evaluacion', 'Numérica')).strip()
                if tipo_eval not in ['Numérica', 'Cualitativa']:
                    tipo_eval = 'Numérica'

                try:
                    # Resolvemos la cola visual dinámicamente si no viene especificada o es 0
                    orden = int(fila.get('orden_visual', 0))
                    if orden == 0:
                        cursor.execute("SELECT COUNT(*) FROM materias WHERE semestre = ?", (semestre,))
                        orden = cursor.fetchone()[0] + 1
                except:
                    orden = 0

                try:
                    cursor.execute("""
                        INSERT INTO materias (nombre_materia, semestre, tipo_evaluacion, orden_visual)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(nombre_materia, semestre) DO UPDATE SET
                            tipo_evaluacion = excluded.tipo_evaluacion,
                            orden_visual = excluded.orden_visual
                    """, (nombre, semestre, tipo_eval, orden))
                    cargados += 1
                except:
                    omitidos += 1

            conn.commit()
            conn.close()

            messagebox.showinfo("Carga Masiva Exitosa", f"Análisis finalizado:\n\n✅ Materias insertadas/actualizadas: {cargados}\n❌ Filas omitidas: {omitidos}")
            self.actualizar_tabla_materias()

        except Exception as e:
            messagebox.showerror("Error Crítico", f"No se pudo decodificar el archivo:\n{e}")

    def cargar_materia_a_editar(self, event):
        seleccion = self.tabla_materias.selection()
        if not seleccion: return
        
        valores = self.tabla_materias.item(seleccion[0])['values']
        
        self.materia_id_edicion = valores[0]
        self.ent_materia.delete(0, 'end')
        self.ent_materia.insert(0, valores[1])
        self.combo_semestre.set(str(valores[2]))
        self.combo_tipo.set(valores[3])

        self.lbl_form_materia.configure(text="Modificando Materia ⚙️", text_color="#ffb74d")
        self.btn_guardar_materia.configure(text="Actualizar Cambios", fg_color="#e65100", hover_color="#b33600")
        self.btn_cancelar_edicion.pack(pady=5, padx=15, fill="x")

    def limpiar_formulario_materia(self):
        self.materia_id_edicion = None
        self.ent_materia.delete(0, 'end')
        self.lbl_form_materia.configure(text="Registrar Materia", text_color="white")
        self.btn_guardar_materia.configure(text="Registrar Materia", fg_color="#2e7d32", hover_color="#1b5e20")
        self.btn_cancelar_edicion.pack_forget()

    def actualizar_tabla_materias(self):
        for row in self.tabla_materias.get_children():
            self.tabla_materias.delete(row)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre_materia, semestre, tipo_evaluacion, orden_visual FROM materias ORDER BY semestre ASC, orden_visual ASC")
        for m in cursor.fetchall():
            self.tabla_materias.insert("", "end", values=m)
        conn.close()

    def mover_materia(self, direccion):
        seleccion = self.tabla_materias.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Selecciona una materia de la lista para reordenarla.")
            return

        valores_seleccionados = self.tabla_materias.item(seleccion[0])['values']
        id_actual = valores_seleccionados[0]
        semestre_actual = valores_seleccionados[2]
        orden_actual = valores_seleccionados[4]

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        if orden_actual == 0:
            cursor.execute("SELECT id FROM materias WHERE semestre = ? ORDER BY id ASC", (semestre_actual,))
            todas = cursor.fetchall()
            for indice, (id_mat,) in enumerate(todas, start=1):
                cursor.execute("UPDATE materias SET orden_visual = ? WHERE id = ?", (indice, id_mat))
            conn.commit()
            
            cursor.execute("SELECT orden_visual FROM materias WHERE id = ?", (id_actual,))
            orden_actual = cursor.fetchone()[0]

        if direccion == -1:
            cursor.execute("""SELECT id, orden_visual FROM materias 
                           WHERE semestre = ? AND orden_visual < ? 
                           ORDER BY orden_visual DESC LIMIT 1""", (semestre_actual, orden_actual))
        else:
            cursor.execute("""SELECT id, orden_visual FROM materias 
                           WHERE semestre = ? AND orden_visual > ? 
                           ORDER BY orden_visual ASC LIMIT 1""", (semestre_actual, orden_actual))
        
        vecino = cursor.fetchone()

        if vecino:
            id_vecino, orden_vecino = vecino
            cursor.execute("UPDATE materias SET orden_visual = ? WHERE id = ?", (orden_vecino, id_actual))
            cursor.execute("UPDATE materias SET orden_visual = ? WHERE id = ?", (orden_actual, id_vecino))
            conn.commit()
            self.actualizar_tabla_materias()
            
            for item in self.tabla_materias.get_children():
                if self.tabla_materias.item(item)['values'][0] == id_actual:
                    self.tabla_materias.selection_set(item)
                    self.tabla_materias.see(item)
                    break

        conn.close()