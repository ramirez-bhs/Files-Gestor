import customtkinter as ctk
from tkinter import messagebox, filedialog, ttk
import sqlite3
import os
from config import DB_PATH
from openpyxl import Workbook, load_workbook

class VistaAlumnos(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        self.usuario_actual = usuario_sesion

        # Fuentes
        self.FUEN_TITULO = ("Arial", 22, "bold")
        self.FUEN_SUB = ("Arial", 14, "bold")
        self.FUEN_TEXTO = ("Arial", 13)

        # Título
        lbl_titulo = ctk.CTkLabel(self, text="Control y Registro de Alumnos", font=self.FUEN_TITULO, text_color="#5c6bc0")
        lbl_titulo.pack(pady=(10, 15))

        # --- PANEL SUPERIOR DE CONTEXTO ---
        # Obliga al usuario a elegir a dónde afectará la carga antes de hacer cualquier cosa
        self.frame_contexto = ctk.CTkFrame(self)
        self.frame_contexto.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(self.frame_contexto, text="Ciclo Escolar:", font=self.FUEN_TEXTO).grid(row=0, column=0, padx=10, pady=15)
        self.combo_ciclo = ctk.CTkComboBox(self.frame_contexto, font=self.FUEN_TEXTO, width=140)
        self.combo_ciclo.grid(row=0, column=1, padx=5, pady=15)

        ctk.CTkLabel(self.frame_contexto, text="Semestre:", font=self.FUEN_TEXTO).grid(row=0, column=2, padx=10, pady=15)
        self.combo_semestre = ctk.CTkComboBox(self.frame_contexto, values=["1", "2", "3", "4", "5", "6"], font=self.FUEN_TEXTO, width=120)
        self.combo_semestre.grid(row=0, column=3, padx=5, pady=15)

        ctk.CTkLabel(self.frame_contexto, text="Grupo:", font=self.FUEN_TEXTO).grid(row=0, column=4, padx=10, pady=15)
        self.combo_grupo = ctk.CTkComboBox(self.frame_contexto, font=self.FUEN_TEXTO, width=100)
        self.combo_grupo.grid(row=0, column=5, padx=5, pady=15)

        # Cargar opciones desde la Base de Datos al iniciar
        self.cargar_catalogos_contexto()

        # --- SECCIÓN INFERIOR: PESTAÑAS DE CARGA ---
        self.pestanas = ctk.CTkTabview(self, segmented_button_selected_color="#5c6bc0")
        self.pestanas.pack(expand=True, fill="both", padx=15, pady=10)

        self.tab_masiva = self.pestanas.add("Carga Masiva (Sábana Excel)")
        self.tab_individual = self.pestanas.add("Alta Individual (Formulario)")

        self.inicializar_tab_masiva()
        self.inicializar_tab_individual()

    def cargar_catalogos_contexto(self):
        """Lee los catálogos dinámicos que guardamos en la Fase 1"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Cargar Ciclos
        cursor.execute("SELECT nombre_ciclo FROM ciclos_escolares")
        ciclos = [c[0] for c in cursor.fetchall()]
        if ciclos: self.combo_ciclo.configure(values=ciclos); self.combo_ciclo.set(ciclos[-1])
        
        # Cargar Grupos
        cursor.execute("SELECT nombre_grupo FROM grupos")
        grupos = [g[0] for g in cursor.fetchall()]
        if grupos: self.combo_grupo.configure(values=grupos); self.combo_grupo.set(grupos[0])
        
        conn.close()

    # =================================================================
    # PESTAÑA A: CARGA MASIVA CON EXCEL
    # =================================================================
    def inicializar_tab_masiva(self):
        ctk.CTkLabel(self.tab_masiva, text="Pasos para cargar un grupo entero:", font=self.FUEN_SUB).pack(anchor="w", padx=20, pady=10)
        
        instrucciones = (
            "1. Selecciona arriba el Ciclo, Semestre y Grupo correspondiente.\n"
            "2. Presiona 'Descargar Plantilla' para generar un archivo Excel limpio.\n"
            "3. Llena los campos de tus alumnos en el Excel y guárdalo.\n"
            "4. Presiona 'Subir Plantilla Diligenciada' para inscribirlos de golpe."
        )
        ctk.CTkLabel(self.tab_masiva, text=instrucciones, justify="left", font=self.FUEN_TEXTO).pack(anchor="w", padx=40, pady=10)

        frame_botones = ctk.CTkFrame(self.tab_masiva, fg_color="transparent")
        frame_botones.pack(pady=30)

        btn_descargar = ctk.CTkButton(frame_botones, text="📥 Descargar Plantilla", fg_color="#37474f", hover_color="#263238", command=self.descargar_plantilla_excel)
        btn_descargar.pack(side="left", padx=20, ipady=5)

        btn_subir = ctk.CTkButton(frame_botones, text="🚀 Subir Sábana Excel", fg_color="#2e7d32", hover_color="#1b5e20", command=self.importar_saba_excel)
        btn_subir.pack(side="right", padx=20, ipady=5)

    def descargar_plantilla_excel(self):
        grupo = self.combo_grupo.get()
        semestre = self.combo_semestre.get()
        
        # Proponer un nombre dinámico según el grupo seleccionado
        nombre_propuesto = f"Plantilla_Inscripcion_{semestre}Semestre_{grupo}.xlsx"
        
        ruta = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")], initialfile=nombre_propuesto)
        if not ruta: return

        wb = Workbook()
        ws = wb.active
        ws.title = "Alumnos"
        
        # Encabezados exactos que requiere el motor SQLite
        headers = ["Matricula", "Nombre", "Apellido Paterno", "Apellido Materno", "CURP"]
        ws.append(headers)
        
        # Ajustar ancho de columnas para estética
        for col in ws.columns:
            max_len = max(len(str(cell.value or '')) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max(max_len + 5, 18)
            
        wb.save(ruta)
        messagebox.showinfo("Éxito", "Plantilla de Excel descargada. Ya puedes rellenarla con tus alumnos.")

    def importar_saba_excel(self):
        ciclo = self.combo_cycle_name = self.combo_ciclo.get()
        semestre = self.combo_semestre.get()
        grupo = self.combo_grupo.get()

        if not ciclo or not grupo:
            messagebox.showerror("Error", "Asegúrate de configurar Ciclos y Grupos antes de importar.")
            return

        ruta = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx")])
        if not ruta: return

        try:
            wb = load_workbook(ruta, data_only=True)
            ws = wb.active
            
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # Obtener los IDs internos de Ciclo y Grupo elegidos en la interfaz
            cursor.execute("SELECT id FROM ciclos_escolares WHERE nombre_ciclo = ?", (ciclo,))
            id_ciclo = cursor.fetchone()[0]
            cursor.execute("SELECT id FROM grupos WHERE nombre_grupo = ?", (grupo,))
            id_grupo = cursor.fetchone()[0]

            contador_altas = 0
            
            # Recorrer filas omitiendo el encabezado (fila 1)
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not row[0]: continue # Si la matrícula viene vacía saltamos la línea
                
                matricula, nombre, ap, am, curp = str(row[0]).strip(), str(row[1]).strip(), str(row[2]).strip(), str(row[3] or '').strip(), str(row[4] or '').strip()

                # 1. Registrar al alumno si no existe (Ficha maestra)
                cursor.execute("""
                    INSERT INTO alumnos (matricula, nombre, apellido_paterno, apellido_materno, curp) 
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(matricula) DO UPDATE SET 
                        nombre=excluded.nombre, 
                        apellido_paterno=excluded.apellido_paterno, 
                        apellido_materno=excluded.apellido_materno,
                        curp=excluded.curp
                """, (matricula, nombre, ap, am, curp))

                # 2. Inscribirlo en el Ciclo/Semestre/Grupo seleccionado
                try:
                    cursor.execute("""
                        INSERT INTO inscripciones (matricula_alumno, id_ciclo, semestre, id_grupo) 
                        VALUES (?, ?, ?, ?)
                    """, (matricula, id_ciclo, f"{semestre}° Semestre", id_grupo))
                    contador_altas += 1
                except sqlite3.IntegrityError:
                    # Si ya estaba inscrito en este ciclo, simplemente ignora la duplicación de inscripción
                    pass

            conn.commit()
            conn.close()
            messagebox.showinfo("Importación Completa", f"¡Éxito! Se han procesado e inscrito {contador_altas} alumnos en el {semestre}° Semestre Grupo '{grupo}'.")

        except Exception as e:
            messagebox.showerror("Error crítico", f"No se pudo leer el archivo Excel de manera correcta:\n{str(e)}")

    # =================================================================
    # PESTAÑA B: ALTA INDIVIDUAL CON FORMULARIO
    # =================================================================
    def inicializar_tab_individual(self):
        frame_form = ctk.CTkFrame(self.tab_individual, width=450)
        frame_form.pack(pady=15, padx=20)

        ctk.CTkLabel(frame_form, text="Matrícula:", font=self.FUEN_TEXTO).grid(row=0, column=0, padx=15, pady=10, sticky="e")
        self.ent_mat = ctk.CTkEntry(frame_form, font=self.FUEN_TEXTO, width=220)
        self.ent_mat.grid(row=0, column=1, padx=15, pady=10)

        ctk.CTkLabel(frame_form, text="Nombre(s):", font=self.FUEN_TEXTO).grid(row=1, column=0, padx=15, pady=10, sticky="e")
        self.ent_nom = ctk.CTkEntry(frame_form, font=self.FUEN_TEXTO, width=220)
        self.ent_nom.grid(row=1, column=1, padx=15, pady=10)

        ctk.CTkLabel(frame_form, text="Apellido Paterno:", font=self.FUEN_TEXTO).grid(row=2, column=0, padx=15, pady=10, sticky="e")
        self.ent_ap = ctk.CTkEntry(frame_form, font=self.FUEN_TEXTO, width=220)
        self.ent_ap.grid(row=2, column=1, padx=15, pady=10)

        ctk.CTkLabel(frame_form, text="Apellido Materno:", font=self.FUEN_TEXTO).grid(row=3, column=0, padx=15, pady=10, sticky="e")
        self.ent_am = ctk.CTkEntry(frame_form, font=self.FUEN_TEXTO, width=220)
        self.ent_am.grid(row=3, column=1, padx=15, pady=10)

        ctk.CTkLabel(frame_form, text="CURP:", font=self.FUEN_TEXTO).grid(row=4, column=0, padx=15, pady=10, sticky="e")
        self.ent_curp = ctk.CTkEntry(frame_form, font=self.FUEN_TEXTO, width=220)
        self.ent_curp.grid(row=4, column=1, padx=15, pady=10)

        btn_registrar = ctk.CTkButton(self.tab_individual, text="👤 Guardar Alumno", fg_color="#5c6bc0", hover_color="#3f51b5", command=self.guardar_alumno_individual)
        btn_registrar.pack(pady=15, ipady=3)

    def guardar_alumno_individual(self):
        mat = self.ent_mat.get().strip()
        nom = self.ent_nom.get().strip()
        ap = self.ent_ap.get().strip()
        am = self.ent_am.get().strip()
        curp = self.ent_curp.get().strip().upper()

        ciclo = self.combo_ciclo.get()
        semestre = self.combo_semestre.get()
        grupo = self.combo_grupo.get()

        if not mat or not nom or not ap:
            messagebox.showwarning("Campos Requeridos", "Matrícula, Nombre y Apellido Paterno son obligatorios.")
            return

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        try:
            # 1. Insertar o actualizar ficha técnica básica
            cursor.execute("""
                INSERT INTO alumnos (matricula, nombre, apellido_paterno, apellido_materno, curp)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(matricula) DO UPDATE SET nombre=excluded.nombre, apellido_paterno=excluded.apellido_paterno, apellido_materno=excluded.apellido_materno, curp=excluded.curp
            """, (mat, nom, ap, am, curp))

            # Obtener IDs contextuales
            cursor.execute("SELECT id FROM ciclos_escolares WHERE nombre_ciclo = ?", (ciclo,))
            id_ciclo = cursor.fetchone()[0]
            cursor.execute("SELECT id FROM grupos WHERE nombre_grupo = ?", (grupo,))
            id_grupo = cursor.fetchone()[0]

            # 2. Intentar la inscripción formal
            cursor.execute("""
                INSERT INTO inscripciones (matricula_alumno, id_ciclo, semestre, id_grupo)
                VALUES (?, ?, ?, ?)
            """, (mat, id_ciclo, f"{semestre}° Semestre", id_grupo))
            
            conn.commit()
            messagebox.showinfo("Éxito", f"Alumno {nom} inscrito de manera exitosa en {semestre}° Semestre '{grupo}'.")
            
            # Limpiar campos
            self.ent_mat.delete(0, 'end'); self.ent_nom.delete(0, 'end'); self.ent_ap.delete(0, 'end'); self.ent_am.delete(0, 'end'); self.ent_curp.delete(0, 'end')

        except sqlite3.IntegrityError:
            messagebox.showerror("Error de Inscripción", "Este alumno ya se encuentra inscrito en este ciclo escolar.")
        finally:
            conn.close()