import os
import sqlite3
import customtkinter as ctk
from tkinter import ttk, messagebox
from config import DB_PATH
from gestor_archivos import guardar_documento_institucional, abrir_ubicacion_en_explorador

class VistaDinamicaArchivos(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion, categoria_objetivo="APF"):
        """
        Pantalla Universal Autoconstruible.
        Recibe la 'categoria_objetivo' (Ej: 'APF', 'F11', 'EVALUACIONES') y se adapta sola.
        """
        super().__init__(parent, fg_color="transparent")
        
        # Guardar la sesión y extraer el identificador de usuario de forma limpia como un string simple
        self.sesion_completa = usuario_sesion
        if isinstance(usuario_sesion, dict):
            self.usuario_actual = usuario_sesion.get("usuario", "Usuario_Sistema")
        else:
            self.usuario_actual = str(usuario_sesion)
            
        self.CATEGORIA = categoria_objetivo.strip().upper()
        
        # 1. CARGAR LA CONFIGURACIÓN DINÁMICA DESDE LA BASE DE DATOS
        self.cargar_reglas_de_la_categoria()
        
        # Variables de control de selección del árbol
        self.ciclo_seleccionado_id = None
        self.ciclo_seleccionado_nombre = None
        self.semestre_seleccionado_texto = None

        # Fuentes estándar
        self.FUEN_TITULO = ("Arial", 21, "bold")
        self.FUEN_SUB = ("Arial", 15, "bold")
        self.FUEN_TEXTO = ("Arial", 12)
        self.FUEN_BOTON = ("Arial", 12, "bold")

        # Título adaptativo
        lbl_titulo = ctk.CTkLabel(
            self, 
            text=f"Expediente Digital de Control: {self.CATEGORIA}", 
            font=self.FUEN_TITULO, 
            text_color="#00796b"
        )
        lbl_titulo.pack(pady=15)

        # Contenedor Principal (Columnas)
        panel_columnas = ctk.CTkFrame(self, fg_color="transparent")
        panel_columnas.pack(expand=True, fill="both", padx=10, pady=5)

        # --- COLUMNA IZQUIERDA: ÁRBOL DE CONTROL (TREEVIEW JERÁRQUICO) ---
        frame_izquierda = ctk.CTkFrame(panel_columnas)
        frame_izquierda.pack(side="left", expand=True, fill="both", padx=(10, 5), pady=10)

        ctk.CTkLabel(frame_izquierda, text="Estructura de Ciclos y Bloques", font=self.FUEN_SUB).pack(pady=10)

        # Estilizar Treeview
        estilo = ttk.Style()
        estilo.configure("Dinamico.Treeview", font=("Arial", 11), rowheight=28)
        estilo.configure("Dinamico.Treeview.Heading", font=("Arial", 11, "bold"))

        self.tabla_arbol = ttk.Treeview(frame_izquierda, columns=("estado", "momento"), style="Dinamico.Treeview")
        self.tabla_arbol.heading("#0", text="Organización Institucional / Documentos", anchor="w")
        self.tabla_arbol.heading("estado", text="Estatus Técnico", anchor="center")
        self.tabla_arbol.heading("momento", text="Prefijo asignado", anchor="center")
        
        self.tabla_arbol.column("#0", width=340, anchor="w")
        self.tabla_arbol.column("estado", width=160, anchor="center")
        self.tabla_arbol.column("momento", width=130, anchor="center")
        self.tabla_arbol.pack(expand=True, fill="both", padx=15, pady=15)

        self.tabla_arbol.bind("<<TreeviewSelect>>", self.detectar_seleccion_nodo)

        # --- COLUMNA DERECHA: PANEL DE ACCIONES DINÁMICAS ---
        # Removido el input libre y selectores duplicados para respetar el modelo de Archivo Único
        self.frame_derecha = ctk.CTkFrame(panel_columnas, width=310)
        self.frame_derecha.pack(side="right", fill="y", padx=(5, 10), pady=10)
        self.frame_derecha.pack_propagate(False)

        ctk.CTkLabel(self.frame_derecha, text="Gestión de Entregables", font=self.FUEN_SUB).pack(pady=15)

        self.lbl_indicador_seleccion = ctk.CTkLabel(
            self.frame_derecha, 
            text="Selecciona un Semestre en la lista\npara liberar las acciones.", 
            font=self.FUEN_TEXTO, 
            text_color="gray", 
            justify="center"
        )
        self.lbl_indicador_seleccion.pack(pady=10, padx=15)

        # Contenedor interno donde inyectaremos los botones de subida en caliente
        self.contenedor_botones_dinamicos = ctk.CTkFrame(self.frame_derecha, fg_color="transparent")
        self.contenedor_botones_dinamicos.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Diccionario para controlar las referencias de los botones creados en bucle
        self.botones_creados = {}

        # Botón Fijo Universal para abrir el Explorador de Windows/OneDrive
        self.btn_abrir_carpeta = ctk.CTkButton(
            self.frame_derecha, 
            text="📂 Abrir Carpeta en Explorador", 
            font=self.FUEN_BOTON, 
            fg_color="#37474f", 
            hover_color="#263238", 
            state="disabled", 
            command=self.ejecutar_apertura_carpeta
        )
        self.btn_abrir_carpeta.pack(side="bottom", pady=20, padx=20, fill="x")

        # Cargar el árbol con los datos dinámicos
        self.actualizar_arbol_completo()

    def cargar_reglas_de_la_categoria(self):
        """Busca en la BD la fila de esta categoría para conocer sus reglas de juego."""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT modo_estructura, lleva_subcarpeta, momentos_definidos FROM configuracion_pestanas WHERE categoria = ?", 
            (self.CATEGORIA,)
        )
        fila = cursor.fetchone()
        conn.close()

        if fila:
            self.MODO = fila[0]
            self.LLEVA_SUBCARPETA = True if fila[1] == 1 else False
            self.MOMENTOS = [m.strip() for m in fila[2].split(",") if m.strip()]
        else:
            self.MODO = "Archivo único - final de semestre"
            self.LLEVA_SUBCARPETA = True
            self.MOMENTOS = ["Final"]

    def actualizar_arbol_completo(self):
        """Dibuja el árbol jerárquico adaptando las filas a los momentos de esta categoría."""
        for item in self.tabla_arbol.get_children():
            self.tabla_arbol.delete(item)

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT id, nombre_ciclo FROM ciclos_escolares ORDER BY nombre_ciclo DESC")
        ciclos = cursor.fetchall()

        for id_ciclo, nombre_ciclo in ciclos:
            nodo_ciclo = self.tabla_arbol.insert("", "end", iid=f"ciclo_{id_ciclo}", text=f"📁 Ciclo Escolar {nombre_ciclo}", values=("", ""))
            bloques_semestre = ["Semestre A", "Semestre B"]
            
            for semestre in bloques_semestre:
                id_nodo_semestre = f"sem|{id_ciclo}|{semestre}"
                nodo_semestre = self.tabla_arbol.insert(nodo_ciclo, "end", iid=id_nodo_semestre, text=f"📁 {semestre}", values=("Revisar contenido", "Bloque"))

                momentos_a_revisar = self.MOMENTOS

                # Buscar indexación en BD y verificar archivo físico real
                for mom in momentos_a_revisar:
                    cursor.execute("""
                        SELECT id, nombre_documento, ruta_fisica FROM documentos 
                        WHERE id_ciclo = ? AND semestre_bloque = ? AND categoria = ? AND momento = ?
                    """, (id_ciclo, semestre, self.CATEGORIA, mom))
                    
                    fila = cursor.fetchone()

                    if fila and os.path.exists(fila[2]):
                        nombre_doc = fila[1]
                        self.tabla_arbol.insert(nodo_semestre, "end", text=f"   📄 {nombre_doc}", values=("✅ Subido e Indexado", mom))
                    else:
                        if fila:
                            cursor.execute("DELETE FROM documentos WHERE id = ?", (fila[0],))
                            conn.commit()

                        self.tabla_arbol.insert(nodo_semestre, "end", text=f"   ❌ {self.CATEGORIA} {mom} (Pendiente)", values=("⚠️ Archivo Faltante", mom))

        conn.close()

    def detectar_seleccion_nodo(self, event):
        """Detecta la selección y construye los botones de acción en caliente según la regla."""
        seleccion = self.tabla_arbol.selection()
        if not seleccion:
            return

        id_nodo = seleccion[0]

        # Limpiar botones dinámicos anteriores de la pantalla
        for widget in self.contenedor_botones_dinamicos.winfo_children():
            widget.destroy()
        self.botones_creados.clear()

        if id_nodo.startswith("sem|"):
            partes = id_nodo.split("|")
            self.ciclo_seleccionado_id = int(partes[1])
            self.semestre_seleccionado_texto = partes[2]

            id_padre = self.tabla_arbol.parent(id_nodo)
            self.ciclo_seleccionado_nombre = self.tabla_arbol.item(id_padre)["text"].replace("📁 Ciclo Escolar ", "").strip()

            self.lbl_indicador_seleccion.configure(
                text=f"Ubicación Seleccionada:\n📌 {self.ciclo_seleccionado_nombre}\n⚡ {self.semestre_seleccionado_texto}", 
                text_color="#00796b"
            )
            
            self.btn_abrir_carpeta.configure(state="normal")

            # INYECCIÓN EN CALIENTE EXCLUSIVA DE BOTONES DE ACCIÓN AUTOMÁTICOS
            for mom in self.MOMENTOS:
                btn = ctk.CTkButton(
                    self.contenedor_botones_dinamicos,
                    text=f"📤 Seleccionar y Subir {mom}",
                    font=self.FUEN_BOTON,
                    fg_color="#2e7d32",
                    hover_color="#1b5e20",
                    command=lambda m=mom: self.ejecutar_subida(m)
                )
                btn.pack(pady=8, padx=15, fill="x")
                self.botones_creados[mom] = btn
        else:
            # Bloqueo total si no seleccionan semestre
            self.ciclo_seleccionado_id = None
            self.ciclo_seleccionado_nombre = None
            self.semestre_seleccionado_texto = None
            
            self.lbl_indicador_seleccion.configure(text="Selecciona un Semestre en la lista\npara liberar las acciones.", text_color="gray")
            self.btn_abrir_carpeta.configure(state="disabled")
        
    def ejecutar_subida(self, momento):
        """Llama al motor central pasándole de forma limpia el nombre del usuario logueado."""
        if not self.ciclo_seleccionado_id or not self.ciclo_seleccionado_nombre:
            return

        exito = guardar_documento_institucional(
            categoria=self.CATEGORIA,
            momento=momento,
            id_ciclo=self.ciclo_seleccionado_id,
            nombre_ciclo=self.ciclo_seleccionado_nombre,
            semestre_bloque=self.semestre_seleccionado_texto,
            subcarpeta_propia=self.LLEVA_SUBCARPETA,
            usuario_actual=self.usuario_actual  # Se envía de forma limpia como String al gestor de archivos
        )

        if exito:
            self.actualizar_arbol_completo()

    def ejecutar_apertura_carpeta(self):
        """Abre la carpeta del explorador en base a lo seleccionado."""
        if not self.ciclo_seleccionado_nombre or not self.semestre_seleccionado_texto:
            return

        abrir_ubicacion_en_explorador(
            id_ciclo=self.ciclo_seleccionado_id,
            nombre_ciclo=self.ciclo_seleccionado_nombre,
            semestre_bloque=self.semestre_seleccionado_texto,
            categoria=self.CATEGORIA,
            subcarpeta_propia=self.LLEVA_SUBCARPETA
        )