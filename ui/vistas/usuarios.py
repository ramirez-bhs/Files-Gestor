import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from config import DB_PATH

class VistaUsuarios(ctk.CTkFrame):
    def __init__(self, parent, usuario_sesion):
        super().__init__(parent, fg_color="transparent")
        
        # Recuperamos de forma segura el identificador único de texto para la sesión
        if isinstance(usuario_sesion, dict):
            self.usuario_actual = usuario_sesion.get('usuario', '')
        else:
            self.usuario_actual = str(usuario_sesion)

        FUENTE_TITULO = ("Arial", 22, "bold")
        FUENTE_SUBTITULO = ("Arial", 18, "bold")
        FUENTE_TEXTO = ("Arial", 14)             
        FUENTE_BOTON_ACCION = ("Arial", 15, "bold")

        lbl = ctk.CTkLabel(self, text="Panel de Gestión de Usuarios (Acceso Admin)", font=FUENTE_TITULO, text_color="#ffb74d")
        lbl.pack(pady=15)

        panel_columnas = ctk.CTkFrame(self, fg_color="transparent")
        panel_columnas.pack(expand=True, fill="both", pady=10)

        # Formulario Ensanchado (width de 280 a 340 para que quepan bien los campos)
        form_frame = ctk.CTkFrame(panel_columnas, width=340)
        form_frame.pack(side="left", fill="y", padx=15, pady=10)
        form_frame.pack_propagate(False)

        ctk.CTkLabel(form_frame, text="Registrar / Modificar Perfil", font=FUENTE_SUBTITULO).pack(pady=15)
        
        # --- CAMPOS NUEVOS DE PERFIL ---
        entry_nombre = ctk.CTkEntry(form_frame, font=FUENTE_TEXTO, height=35, placeholder_text="Nombre(s)")
        entry_nombre.pack(pady=5, padx=15, fill="x")

        entry_apellidos = ctk.CTkEntry(form_frame, font=FUENTE_TEXTO, height=35, placeholder_text="Apellidos")
        entry_apellidos.pack(pady=5, padx=15, fill="x")

        entry_cargo = ctk.CTkEntry(form_frame, font=FUENTE_TEXTO, height=35, placeholder_text="Cargo o Función (Ej: Profesor)")
        entry_cargo.pack(pady=5, padx=15, fill="x")
        
        # --- CREDENCIALES DE ACCESO ---
        entry_user = ctk.CTkEntry(form_frame, font=FUENTE_TEXTO, height=35, placeholder_text="Nombre de Usuario (Login)")
        entry_user.pack(pady=5, padx=15, fill="x")

        entry_pass = ctk.CTkEntry(form_frame, font=FUENTE_TEXTO, height=35, placeholder_text="Contraseña", show="*")
        entry_pass.pack(pady=5, padx=15, fill="x")

        combo_rol = ctk.CTkComboBox(form_frame, font=FUENTE_TEXTO, height=35, values=["Admin", "Administrativo", "Director", "Profesor"])
        combo_rol.pack(pady=5, padx=15, fill="x")

        # Tabla Completa Adaptada
        tabla_frame = ctk.CTkFrame(panel_columnas)
        tabla_frame.pack(side="right", expand=True, fill="both", padx=15, pady=10)

        estilo = ttk.Style()
        estilo.configure("Treeview.Heading", font=("Arial", 12, "bold"), anchor="center")
        estilo.configure("Treeview", font=("Arial", 12), rowheight=32)

        # Mapeo completo de columnas de la BD
        columnas = ("id", "nombre", "cargo", "usuario", "rol")
        self.tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings")
        
        self.tabla.heading("id", text="ID")
        self.tabla.heading("nombre", text="Nombre Completo")
        self.tabla.heading("cargo", text="Cargo / Puesto")
        self.tabla.heading("usuario", text="Usuario")
        self.tabla.heading("rol", text="Rol de Sistema")
        
        self.tabla.column("id", width=50, anchor="center")
        self.tabla.column("nombre", width=180, anchor="w")
        self.tabla.column("cargo", width=160, anchor="w")
        self.tabla.column("usuario", width=110, anchor="center")
        self.tabla.column("rol", width=110, anchor="center")
        
        self.tabla.pack(expand=True, fill="both", padx=15, pady=15)

        def limpiar_formulario():
            entry_nombre.delete(0, 'end')
            entry_apellidos.delete(0, 'end')
            entry_cargo.delete(0, 'end')
            entry_user.delete(0, 'end')
            entry_pass.delete(0, 'end')
            combo_rol.set("Profesor")

        def cargar_usuario_seleccionado(event):
            seleccion = self.tabla.selection()
            if not seleccion:
                return
            valores = self.tabla.item(seleccion)['values']
            id_u = valores[0]

            # Consultamos los datos desglosados de la BD usando el ID
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute("SELECT nombre, apellidos, cargo_funcion, usuario, contrasena, tipo_usuario FROM usuarios WHERE id = ?", (id_u,))
            res = cursor.fetchone()
            conn.close()

            if res:
                limpiar_formulario()
                entry_nombre.insert(0, res[0])
                entry_apellidos.insert(0, res[1])
                entry_cargo.insert(0, res[2])
                entry_user.insert(0, res[3])
                entry_pass.insert(0, res[4])
                combo_rol.set(res[5])

        self.tabla.bind("<<TreeviewSelect>>", cargar_usuario_seleccionado)

        def actualizar_tabla():
            for row in self.tabla.get_children():
                self.tabla.delete(row)
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            # Mostramos un resumen limpio combinando el nombre y apellido en el Treeview
            cursor.execute("SELECT id, (nombre || ' ' || apellidos), cargo_funcion, usuario, tipo_usuario FROM usuarios")
            for u in cursor.fetchall():
                self.tabla.insert("", "end", values=u)
            conn.close()

        def guardar_usuario():
            nom = entry_nombre.get().strip()
            ape = entry_apellidos.get().strip()
            car = entry_cargo.get().strip()
            user = entry_user.get().strip().lower()
            pas = entry_pass.get().strip()
            rol = combo_rol.get()

            if not nom or not car or not user or not pas:
                messagebox.showwarning("Campos vacíos", "Por favor llena los campos obligatorios: Nombre, Cargo, Usuario y Contraseña.")
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            try:
                # Upsert adaptado a la nueva estructura relacional mapeando 'usuario' como UNIQUE
                cursor.execute("""
                    INSERT INTO usuarios (nombre, apellidos, cargo_funcion, usuario, contrasena, tipo_usuario) 
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(usuario) DO UPDATE SET 
                        nombre=excluded.nombre, 
                        apellidos=excluded.apellidos, 
                        cargo_funcion=excluded.cargo_funcion, 
                        contrasena=excluded.contrasena, 
                        tipo_usuario=excluded.tipo_usuario
                """, (nom, ape, car, user, pas, rol))
                conn.commit()
                messagebox.showinfo("Éxito", f"El perfil de '{user}' ha sido guardado/actualizado.")
                limpiar_formulario()
                actualizar_tabla()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar en el sistema: {e}")
            finally:
                conn.close()

        def eliminar_usuario():
            seleccion = self.tabla.selection()
            if not seleccion:
                messagebox.showwarning("Selección vacía", "Por favor selecciona un usuario de la tabla.")
                return
            
            valores = self.tabla.item(seleccion)['values']
            id_user = valores[0]
            name_user = valores[3] # El login de usuario ahora está en el índice 3 de los valores de tabla

            if str(name_user).lower() == str(self.usuario_actual).lower():
                messagebox.showerror("Error", "Operación cancelada: No puedes eliminar tu propio usuario en sesión.")
                return

            if messagebox.askyesno("Confirmar", f"¿Estás seguro de eliminar por completo el usuario '{name_user}'?"):
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM usuarios WHERE id = ?", (id_user,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Eliminado", "Usuario borrado exitosamente del sistema.")
                limpiar_formulario()
                actualizar_tabla()

        btn_guardar = ctk.CTkButton(form_frame, text="Guardar / Actualizar", font=FUENTE_BOTON_ACCION, height=40, fg_color="#2e7d32", hover_color="#1b5e20", command=guardar_usuario)
        btn_guardar.pack(pady=10, padx=15, fill="x")

        btn_eliminar = ctk.CTkButton(form_frame, text="Eliminar Seleccionado", font=FUENTE_BOTON_ACCION, height=40, fg_color="#c62828", hover_color="#b71c1c", command=eliminar_usuario)
        btn_eliminar.pack(pady=5, padx=15, fill="x")

        actualizar_tabla()