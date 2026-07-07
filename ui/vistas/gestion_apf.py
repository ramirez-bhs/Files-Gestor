import os
import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox
from config import DB_PATH
# Importamos las funciones del Motor Central
from gestor_archivos import guardar_documento_institucional, abrir_ubicacion_en_explorador

class VistaGestionAPF(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        self.usuario_actual = usuario_sesion
        
        # CATEGORÍA FIJA PARA ESTA PANTALLA:
        self.CATEGORIA = "APF"
        self.LLEVA_SUBCARPETA = True # Indica al motor que cree la carpeta "APF" dentro del semestre
        
        # Variables de control para recordar qué nodo de la tabla está seleccionado
        self.ciclo_seleccionado_id = None
        self.ciclo_seleccionado_nombre = None
        self.semestre_seleccionado_texto = None

        # Fuentes estándar de tu sistema
        self.FUEN_TITULO = ("Arial", 22, "bold")
        self.FUEN_SUB = ("Arial", 16, "bold")
        self.FUEN_TEXTO = ("Arial", 13)
        self.FUEN_BOTON = ("Arial", 13, "bold")

        # Título del Panel
        lbl_titulo = ctk.CTkLabel(self, text="Expediente de Archivos de A.P.F. (Asociación de Padres de Familia)", font=self.FUEN_TITULO, text_color="#26a69a")
        lbl_titulo.pack(pady=15)

        # Contenedor Principal (Columnas)
        panel_columnas = ctk.CTkFrame(self, fg_color="transparent")
        panel_columnas.pack(expand=True, fill="both", padx=10, pady=5)

        # --- COLUMNA IZQUIERDA: ÁRBOL DE CONTROL (TREEVIEW JERÁRQUICO) ---
        frame_izquierda = ctk.CTkFrame(panel_columnas)
        frame_izquierda.pack(side="left", expand=True, fill="both", padx=(10, 5), pady=10)

        ctk.CTkLabel(frame_izquierda, text="Historial de Ciclos y Semestres", font=self.FUEN_SUB).pack(pady=10)

        # Estilizar el Treeview para que se vea moderno
        estilo = ttk.Style()
        estilo.configure("Archivos.Treeview", font=("Arial", 12), rowheight=30)
        estilo.configure("Archivos.Treeview.Heading", font=("Arial", 12, "bold"))

        # Creamos una tabla jerárquica. La columna principal (#0) mostrará el árbol expandible
        self.tabla_arbol = ttk.Treeview(frame_izquierda, columns=("estado", "tipo"), style="Archivos.Treeview")
        self.tabla_arbol.heading("#0", text="Estructura Institucional / Documentos", anchor="w")
        self.tabla_arbol.heading("estado", text="Estatus del Archivo", anchor="center")
        self.tabla_arbol.heading("tipo", text="Tipo de Momento", anchor="center")
        
        self.tabla_arbol.column("#0", width=350, anchor="w")
        self.tabla_arbol.column("estado", width=180, anchor="center")
        self.tabla_arbol.column("tipo", width=120, anchor="center")
        self.tabla_arbol.pack(expand=True, fill="both", padx=15, pady=15)

        # Evento al dar clic sobre un elemento del árbol
        self.tabla_arbol.bind("<<TreeviewSelect>>", self.detectar_seleccion_nodo)

        # --- COLUMNA DERECHA: PANEL DE ACCIONES ---
        self.frame_derecha = ctk.CTkFrame(panel_columnas, width=300)
        self.frame_derecha.pack(side="right", fill="y", padx=(5, 10), pady=10)
        self.frame_derecha.pack_propagate(False)

        ctk.CTkLabel(self.frame_derecha, text="Operaciones de Archivo", font=self.FUEN_SUB).pack(pady=15)

        # Indicador visual dinámico de lo que está seleccionado
        self.lbl_indicador_seleccion = ctk.CTkLabel(self.frame_derecha, text="Selecciona un Semestre en la lista\npara habilitar las opciones.", font=self.FUEN_TEXTO, text_color="gray", justify="center")
        self.lbl_indicador_seleccion.pack(pady=10, padx=15)

        # Botones de Acción
        self.btn_subir_inicio = ctk.CTkButton(self.frame_derecha, text="📥 Subir Archivo de Inicio", font=self.FUEN_BOTON, fg_color="#00695c", hover_color="#004d40", state="disabled", command=lambda: self.ejecutar_subida("Inicio"))
        self.btn_subir_inicio.pack(pady=8, padx=20, fill="x")

        self.btn_subir_fin = ctk.CTkButton(self.frame_derecha, text="📥 Subir Archivo de Fin", font=self.FUEN_BOTON, fg_color="#00695c", hover_color="#004d40", state="disabled", command=lambda: self.ejecutar_subida("Fin"))
        self.btn_subir_fin.pack(pady=8, padx=20, fill="x")

        # Botón Estrella para ir al Explorador de Windows/OneDrive
        self.btn_abrir_carpeta = ctk.CTkButton(self.frame_derecha, text="📂 Abrir en Explorador", font=self.FUEN_BOTON, fg_color="#37474f", hover_color="#263238", state="disabled", command=self.ejecutar_apertura_carpeta)
        self.btn_abrir_carpeta.pack(pady=25, padx=20, fill="x")

        # Cargar los datos inmediatamente al construir la pantalla
        self.actualizar_arbol_completo()

    def actualizar_arbol_completo(self):
        """
        Construye el árbol jerárquico distribuyendo APF de forma inteligente:
        - Semestre A solo muestra y controla el archivo de INICIO.
        - Semestre B solo muestra y controla el archivo de FIN.
        """
        for item in self.tabla_arbol.get_children():
            self.tabla_arbol.delete(item)

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT id, nombre_cycle FROM (SELECT id, nombre_ciclo AS nombre_cycle FROM ciclos_escolares) ORDER BY nombre_cycle DESC")
        ciclos = cursor.fetchall()

        for id_ciclo, nombre_ciclo in ciclos:
            nodo_ciclo = self.tabla_arbol.insert("", "end", iid=f"ciclo_{id_ciclo}", text=f"📁 Ciclo Escolar {nombre_ciclo}", values=("", ""))

            # Definimos qué momento le corresponde a cada caja semestral en la lógica de APF
            mapeo_semestres = [
                ("Semestre A", "Inicio"),
                ("Semestre B", "Fin")
            ]
            
            for semestre, momento_esperado in mapeo_semestres:
                id_nodo_semestre = f"sem|{id_ciclo}|{semestre}"
                nodo_semestre = self.tabla_arbol.insert(nodo_ciclo, "end", iid=id_nodo_semestre, text=f"📁 {semestre}", values=("Ver archivo del periodo", "Bloque"))

                # Consultamos la BD buscando el archivo exacto asignado a este semestre
                cursor.execute("""
                    SELECT id, nombre_documento, ruta_fisica FROM documentos 
                    WHERE id_ciclo = ? AND semestre_bloque = ? AND categoria = ? AND momento = ?
                """, (id_ciclo, semestre, self.CATEGORIA, momento_esperado))
                
                fila = cursor.fetchone()

                if fila and os.path.exists(fila[2]):
                    nombre_archivo_real = fila[1]
                    self.tabla_arbol.insert(nodo_semestre, "end", text=f"   📄 {nombre_archivo_real}", values=("✅ Subido e Indexado", momento_esperado))
                else:
                    if fila:
                        cursor.execute("DELETE FROM documentos WHERE id = ?", (fila[0],))
                        conn.commit()

                    self.tabla_arbol.insert(nodo_semestre, "end", text=f"   ❌ APF_{momento_esperado} (Pendiente)", values=("⚠️ Archivo Faltante", momento_esperado))

        conn.close()

    def detectar_seleccion_nodo(self, event):
        """
        Detecta el semestre seleccionado y activa ÚNICAMENTE el botón del archivo
        que le corresponde (Semestre A -> Inicio, Semestre B -> Fin).
        """
        seleccion = self.tabla_arbol.selection()
        if not seleccion:
            return

        id_nodo = seleccion[0]

        if id_nodo.startswith("sem|"):
            partes = id_nodo.split("|")
            self.ciclo_seleccion_id = int(partes[1])
            self.semestre_seleccionado_texto = partes[2]

            id_padre = self.tabla_arbol.parent(id_nodo)
            self.ciclo_seleccion_nombre = self.tabla_arbol.item(id_padre)["text"].replace("📁 Ciclo Escolar ", "").strip()

            self.lbl_indicador_seleccion.configure(
                text=f"Trabajando en:\n📌 {self.ciclo_seleccion_nombre}\n⚡ {self.semestre_seleccionado_texto}", 
                text_color="#26a69a"
            )
            
            self.btn_abrir_carpeta.configure(state="normal")

            # --- ACTIVACIÓN DINÁMICA DE BOTONES SEGÚN EL SEMESTRE ---
            if self.semestre_seleccionado_texto == "Semestre A":
                self.btn_subir_inicio.configure(state="normal", text="📥 Subir Archivo de Inicio")
                self.btn_subir_fin.configure(state="disabled") # Bloqueado en Semestre A
            else:
                self.btn_subir_inicio.configure(state="disabled") # Bloqueado en Semestre B
                self.btn_subir_fin.configure(state="normal", text="📥 Subir Archivo de Fin")
        else:
            self.ciclo_seleccion_id = None
            self.ciclo_seleccion_nombre = None
            self.semestre_seleccionado_texto = None
            
            self.lbl_indicador_seleccion.configure(text="Selecciona un Semestre en la lista\npara habilitar las opciones.", text_color="gray")
            self.btn_subir_inicio.configure(state="disabled")
            self.btn_subir_fin.configure(state="disabled")
            self.btn_abrir_carpeta.configure(state="disabled")

    def ejecutar_subida(self, momento):
        """Llama al motor central pasándole los datos del bloque seleccionado."""
        if not self.ciclo_seleccion_id or not self.semestre_seleccionado_texto:
            return

        exito = guardar_documento_institucional(
            categoria=self.CATEGORIA,
            momento=momento,
            id_ciclo=self.ciclo_seleccion_id,
            nombre_ciclo=self.ciclo_seleccion_nombre,
            semestre_bloque=self.semestre_seleccionado_texto,
            subcarpeta_propia=self.LLEVA_SUBCARPETA
        )

        if exito:
            # Refrescamos el árbol inmediatamente para procesar los cambios
            self.actualizar_arbol_completo()

    def ejecutar_apertura_carpeta(self):
        """Llama a la función estrella para abrir la ubicación física del semestre en Windows."""
        if not self.ciclo_seleccion_nombre or not self.semestre_seleccionado_texto:
            return
            
        abrir_ubicacion_en_explorador(
            id_ciclo=self.ciclo_seleccion_id,
            nombre_ciclo=self.ciclo_seleccion_nombre,
            semestre_bloque=self.semestre_seleccionado_texto,
            categoria=self.CATEGORIA,
            subcarpeta_propia=self.LLEVA_SUBCARPETA
        )