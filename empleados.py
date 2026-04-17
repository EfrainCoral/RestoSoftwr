import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from config_db import db

class EmpleadosFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.empleado_seleccionado = None
        
        # Título
        header_frame = tk.Frame(self, bg='#3498db', height=50)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="👥 GESTIÓN DE EMPLEADOS", 
                font=("Arial", 16, "bold"), bg='#3498db', fg='white').pack(pady=10)
        
        # Frame de filtros
        filter_frame = tk.LabelFrame(self, text="Filtros", font=("Arial", 10, "bold"))
        filter_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(filter_frame, text="Rol:").grid(row=0, column=0, padx=5, pady=5)
        self.filtro_rol = ttk.Combobox(filter_frame, values=["Todos", "admin", "vendedor", "cajero"], width=15, state='readonly')
        self.filtro_rol.set("Todos")
        self.filtro_rol.grid(row=0, column=1, padx=5, pady=5)
        self.filtro_rol.bind('<<ComboboxSelected>>', lambda e: self.cargar_empleados())
        
        tk.Label(filter_frame, text="Estado:").grid(row=0, column=2, padx=5, pady=5)
        self.filtro_estado = ttk.Combobox(filter_frame, values=["Todos", "Activos", "Inactivos"], width=15, state='readonly')
        self.filtro_estado.set("Todos")
        self.filtro_estado.grid(row=0, column=3, padx=5, pady=5)
        self.filtro_estado.bind('<<ComboboxSelected>>', lambda e: self.cargar_empleados())
        
        tk.Label(filter_frame, text="Buscar:").grid(row=0, column=4, padx=5, pady=5)
        self.buscar_entry = tk.Entry(filter_frame, width=20)
        self.buscar_entry.grid(row=0, column=5, padx=5, pady=5)
        self.buscar_entry.bind('<KeyRelease>', lambda e: self.cargar_empleados())
        
        tk.Button(filter_frame, text="🔍 Buscar", command=self.cargar_empleados,
                 bg='#3498db', fg='white', cursor='hand2').grid(row=0, column=6, padx=5, pady=5)
        
        # Treeview
        tree_frame = tk.Frame(self)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(tree_frame)
        scroll_y.pack(side='right', fill='y')
        
        columns = ("ID", "Usuario", "Nombre", "Rol", "Email", "Teléfono", "Estado")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15, yscrollcommand=scroll_y.set)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scroll_y.config(command=self.tree.yview)
        self.tree.bind('<<TreeviewSelect>>', self.on_seleccionar)
        
        # Botones
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(btn_frame, text="➕ Agregar", command=self.agregar_empleado,
                 bg='#27ae60', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="✏️ Editar", command=self.editar_empleado,
                 bg='#f39c12', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔒 Activar/Desactivar", command=self.cambiar_estado,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ Eliminar", command=self.eliminar_empleado,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="🔄 Actualizar", command=self.cargar_empleados,
                 bg='#95a5a6', fg='white', padx=20, cursor='hand2').pack(side='right', padx=5)
        
        # Estadísticas
        stats_frame = tk.Frame(self, bg='#ecf0f1', height=40)
        stats_frame.pack(fill='x', side='bottom')
        self.total_label = tk.Label(stats_frame, text="Total: 0 | Activos: 0 | Inactivos: 0", 
                                   font=("Arial", 10), bg='#ecf0f1')
        self.total_label.pack(pady=8)
        
        self.cargar_empleados()
    
    def cargar_empleados(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        try:
            query = "SELECT * FROM usuarios WHERE 1=1"
            params = []
            
            rol = self.filtro_rol.get()
            if rol != "Todos":
                query += " AND rol = %s"
                params.append(rol)
            
            estado = self.filtro_estado.get()
            if estado == "Activos":
                query += " AND activo = 1"
            elif estado == "Inactivos":
                query += " AND activo = 0"
            
            buscar = self.buscar_entry.get().strip()
            if buscar:
                query += " AND (username LIKE %s OR nombre_completo LIKE %s OR email LIKE %s)"
                like = f"%{buscar}%"
                params.extend([like, like, like])
            
            query += " ORDER BY id"
            
            empleados = db.execute_query(query, tuple(params) if params else None, fetch=True)
            
            total = len(empleados)
            activos = sum(1 for e in empleados if e.get('activo', 1) == 1)
            inactivos = total - activos
            self.total_label.config(text=f"Total: {total} | Activos: {activos} | Inactivos: {inactivos}")
            
            for emp in empleados:
                estado_texto = "✅ Activo" if emp.get('activo', 1) == 1 else "❌ Inactivo"
                self.tree.insert('', 'end', values=(
                    emp['id'],
                    emp['username'],
                    emp.get('nombre_completo', 'N/A'),
                    emp['rol'],
                    emp.get('email', 'N/A'),
                    emp.get('telefono', 'N/A'),
                    estado_texto
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar: {e}")
    
    def on_seleccionar(self, event):
        selected = self.tree.selection()
        if selected:
            self.empleado_seleccionado = self.tree.item(selected[0])['values']
    
    def agregar_empleado(self):
        ventana = tk.Toplevel(self)
        ventana.title("Agregar Empleado")
        ventana.geometry("450x550")
        ventana.resizable(False, False)
        ventana.transient(self)
        ventana.grab_set()
        
        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (450 // 2)
        y = (ventana.winfo_screenheight() // 2) - (550 // 2)
        ventana.geometry(f'450x550+{x}+{y}')
        
        frame = tk.Frame(ventana, padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        tk.Label(frame, text="REGISTRAR EMPLEADO", font=("Arial", 14, "bold"), fg='#3498db').pack(pady=(0, 20))
        
        campos = [
            ("Nombre Completo:", "nombre"),
            ("Usuario:", "username"),
            ("Contraseña:", "password"),
            ("Confirmar:", "confirm"),
            ("Email:", "email"),
            ("Teléfono:", "telefono"),
            ("Rol:", "rol")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(campos):
            tk.Label(frame, text=label, font=("Arial", 10)).grid(row=i, column=0, sticky='e', padx=10, pady=8)
            
            if key == "rol":
                entries[key] = ttk.Combobox(frame, values=["admin", "vendedor", "cajero"], width=27, state='readonly')
            elif key in ["password", "confirm"]:
                entries[key] = tk.Entry(frame, width=30, show="*")
            else:
                entries[key] = tk.Entry(frame, width=30)
            
            entries[key].grid(row=i, column=1, padx=10, pady=8)
        
        def guardar():
            nombre = entries['nombre'].get().strip()
            username = entries['username'].get().strip()
            password = entries['password'].get()
            confirm = entries['confirm'].get()
            rol = entries['rol'].get()
            
            if not all([nombre, username, password, rol]):
                messagebox.showwarning("Advertencia", "Complete campos obligatorios")
                return
            
            if password != confirm:
                messagebox.showerror("Error", "Contraseñas no coinciden")
                return
            
            try:
                db.execute_query("""
                    INSERT INTO usuarios (username, password, rol, nombre_completo, email, telefono, activo)
                    VALUES (%s, %s, %s, %s, %s, %s, 1)
                """, (username, password, rol, nombre, entries['email'].get(), entries['telefono'].get()))
                
                messagebox.showinfo("Éxito", "Empleado registrado")
                ventana.destroy()
                self.cargar_empleados()
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        btn_frame = tk.Frame(frame)
        btn_frame.grid(row=len(campos), column=0, columnspan=2, pady=20)
        tk.Button(btn_frame, text="Guardar", command=guardar, bg='#27ae60', fg='white', padx=30, cursor='hand2').pack()
    
    def editar_empleado(self):
        if not self.empleado_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un empleado")
            return
        
        ventana = tk.Toplevel(self)
        ventana.title("Editar Empleado")
        ventana.geometry("450x500")
        ventana.transient(self)
        ventana.grab_set()
        
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (450 // 2)
        y = (ventana.winfo_screenheight() // 2) - (500 // 2)
        ventana.geometry(f'450x500+{x}+{y}')
        
        frame = tk.Frame(ventana, padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        tk.Label(frame, text="EDITAR EMPLEADO", font=("Arial", 14, "bold"), fg='#f39c12').pack(pady=(0, 20))
        
        # Mostrar info actual
        info_frame = tk.LabelFrame(frame, text="Información actual", font=("Arial", 10, "bold"))
        info_frame.pack(fill='x', pady=(0, 15))
        
        valores = self.empleado_seleccionado
        tk.Label(info_frame, text=f"ID: {valores[0]} | Usuario: {valores[1]} | Rol: {valores[3]}", 
                font=("Arial", 9)).pack(pady=5)
        
        # Campos a editar
        edit_frame = tk.LabelFrame(frame, text="Editar datos", font=("Arial", 10, "bold"))
        edit_frame.pack(fill='both', expand=True)
        
        tk.Label(edit_frame, text="Nombre:").grid(row=0, column=0, padx=10, pady=8, sticky='e')
        nombre_entry = tk.Entry(edit_frame, width=30)
        nombre_entry.insert(0, valores[2] if valores[2] != 'N/A' else '')
        nombre_entry.grid(row=0, column=1, padx=10, pady=8)
        
        tk.Label(edit_frame, text="Email:").grid(row=1, column=0, padx=10, pady=8, sticky='e')
        email_entry = tk.Entry(edit_frame, width=30)
        email_entry.insert(0, valores[4] if valores[4] != 'N/A' else '')
        email_entry.grid(row=1, column=1, padx=10, pady=8)
        
        tk.Label(edit_frame, text="Teléfono:").grid(row=2, column=0, padx=10, pady=8, sticky='e')
        telefono_entry = tk.Entry(edit_frame, width=30)
        telefono_entry.insert(0, valores[5] if valores[5] != 'N/A' else '')
        telefono_entry.grid(row=2, column=1, padx=10, pady=8)
        
        tk.Label(edit_frame, text="Rol:").grid(row=3, column=0, padx=10, pady=8, sticky='e')
        rol_combo = ttk.Combobox(edit_frame, values=["admin", "vendedor", "cajero"], width=27, state='readonly')
        rol_combo.set(valores[3])
        rol_combo.grid(row=3, column=1, padx=10, pady=8)
        
        tk.Label(edit_frame, text="Nueva Contraseña:").grid(row=4, column=0, padx=10, pady=8, sticky='e')
        password_entry = tk.Entry(edit_frame, width=30, show="*")
        password_entry.grid(row=4, column=1, padx=10, pady=8)
        
        def guardar():
            try:
                updates = []
                params = []
                
                if nombre_entry.get().strip():
                    updates.append("nombre_completo = %s")
                    params.append(nombre_entry.get().strip())
                
                if email_entry.get().strip():
                    updates.append("email = %s")
                    params.append(email_entry.get().strip())
                
                if telefono_entry.get().strip():
                    updates.append("telefono = %s")
                    params.append(telefono_entry.get().strip())
                
                if rol_combo.get():
                    updates.append("rol = %s")
                    params.append(rol_combo.get())
                
                if password_entry.get():
                    updates.append("password = %s")
                    params.append(password_entry.get())
                
                if updates:
                    query = f"UPDATE usuarios SET {', '.join(updates)} WHERE id = %s"
                    params.append(valores[0])
                    db.execute_query(query, tuple(params))
                    messagebox.showinfo("Éxito", "Empleado actualizado")
                    ventana.destroy()
                    self.cargar_empleados()
                else:
                    messagebox.showwarning("Advertencia", "No hay cambios")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        btn_frame = tk.Frame(edit_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        tk.Button(btn_frame, text="Guardar Cambios", command=guardar, bg='#27ae60', fg='white', padx=20, cursor='hand2').pack()
    
    def cambiar_estado(self):
        if not self.empleado_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un empleado")
            return
        
        estado_actual = self.empleado_seleccionado[6]
        nuevo = "desactivar" if "Activo" in estado_actual else "activar"
        
        if messagebox.askyesno("Confirmar", f"¿{nuevo} este empleado?"):
            try:
                activo = 0 if "Activo" in estado_actual else 1
                db.execute_query("UPDATE usuarios SET activo = %s WHERE id = %s", (activo, self.empleado_seleccionado[0]))
                self.cargar_empleados()
                self.empleado_seleccionado = None
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def eliminar_empleado(self):
        if not self.empleado_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un empleado")
            return
        
        nombre = self.empleado_seleccionado[2]
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {nombre}?"):
            try:
                db.execute_query("DELETE FROM usuarios WHERE id = %s", (self.empleado_seleccionado[0],))
                self.cargar_empleados()
                self.empleado_seleccionado = None
            except Exception as e:
                messagebox.showerror("Error", str(e))