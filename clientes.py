import tkinter as tk
from tkinter import ttk, messagebox
from config_db import db

class ClientesFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.cliente_seleccionado = None
        
        # Título
        header_frame = tk.Frame(self, bg='#9b59b6', height=50)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="👥 GESTIÓN DE CLIENTES", 
                font=("Arial", 16, "bold"), bg='#9b59b6', fg='white').pack(pady=10)
        
        # Panel principal dividido
        paned = tk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Panel izquierdo - Formulario
        left_frame = tk.LabelFrame(paned, text="Registrar Cliente", font=("Arial", 10, "bold"))
        paned.add(left_frame, width=400)
        
        form_frame = tk.Frame(left_frame, padx=15, pady=15)
        form_frame.pack(fill='both', expand=True)
        
        campos = [
            ("Nombre Completo:", "nombre"),
            ("Documento:", "documento"),
            ("Teléfono:", "telefono"),
            ("Email:", "email"),
            ("Dirección:", "direccion"),
            ("Puntos Iniciales:", "puntos")
        ]
        
        self.entries = {}
        for i, (label, key) in enumerate(campos):
            tk.Label(form_frame, text=label, font=("Arial", 10)).grid(row=i, column=0, sticky='e', padx=10, pady=8)
            
            if key == "puntos":
                self.entries[key] = tk.Entry(form_frame, width=30)
                self.entries[key].insert(0, "0")
            else:
                self.entries[key] = tk.Entry(form_frame, width=30)
            
            self.entries[key].grid(row=i, column=1, padx=10, pady=8)
        
        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=len(campos), column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="💾 Guardar Cliente", command=self.guardar_cliente,
                 bg='#27ae60', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ Limpiar", command=self.limpiar_formulario,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        # Panel derecho - Lista de clientes
        right_frame = tk.LabelFrame(paned, text="Lista de Clientes", font=("Arial", 10, "bold"))
        paned.add(right_frame, width=600)
        
        # Frame de búsqueda
        search_frame = tk.Frame(right_frame)
        search_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(search_frame, text="Buscar:").pack(side='left', padx=5)
        self.buscar_entry = tk.Entry(search_frame, width=30)
        self.buscar_entry.pack(side='left', padx=5)
        self.buscar_entry.bind('<KeyRelease>', lambda e: self.cargar_clientes())
        
        tk.Button(search_frame, text="🔍 Buscar", command=self.cargar_clientes,
                 bg='#3498db', fg='white', cursor='hand2').pack(side='left', padx=5)
        
        tk.Button(search_frame, text="🏆 Top Clientes", command=self.ver_top_clientes,
                 bg='#f39c12', fg='white', cursor='hand2').pack(side='right', padx=5)
        
        # Treeview
        tree_frame = tk.Frame(right_frame)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        scroll_y = ttk.Scrollbar(tree_frame)
        scroll_y.pack(side='right', fill='y')
        
        columns = ("ID", "Nombre", "Documento", "Teléfono", "Email", "Puntos", "Estado")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15, yscrollcommand=scroll_y.set)
        
        col_widths = [50, 180, 100, 100, 150, 80, 80]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scroll_y.config(command=self.tree.yview)
        self.tree.bind('<<TreeviewSelect>>', self.on_seleccionar)
        
        # Botones de acción
        action_frame = tk.Frame(right_frame)
        action_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(action_frame, text="✏️ Editar", command=self.editar_cliente,
                 bg='#f39c12', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(action_frame, text="➕ Agregar Puntos", command=self.agregar_puntos,
                 bg='#2ecc71', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(action_frame, text="🔒 Activar/Desactivar", command=self.cambiar_estado,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(action_frame, text="🗑️ Eliminar", command=self.eliminar_cliente,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(action_frame, text="🔄 Actualizar", command=self.cargar_clientes,
                 bg='#95a5a6', fg='white', padx=20, cursor='hand2').pack(side='right', padx=5)
        
        # Estadísticas
        stats_frame = tk.Frame(right_frame, bg='#ecf0f1', height=35)
        stats_frame.pack(fill='x', side='bottom')
        self.stats_label = tk.Label(stats_frame, text="Total: 0 | Puntos totales: 0", 
                                   font=("Arial", 9), bg='#ecf0f1')
        self.stats_label.pack(pady=5)
        
        self.cargar_clientes()
    
    def cargar_clientes(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        try:
            buscar = self.buscar_entry.get().strip()
            if buscar:
                query = """SELECT * FROM clientes 
                          WHERE nombre LIKE %s OR documento LIKE %s OR telefono LIKE %s 
                          ORDER BY puntos DESC"""
                like = f"%{buscar}%"
                clientes = db.execute_query(query, (like, like, like), fetch=True)
            else:
                clientes = db.execute_query("SELECT * FROM clientes ORDER BY puntos DESC", fetch=True)
            
            total = len(clientes)
            puntos_totales = sum(c.get('puntos', 0) for c in clientes)
            self.stats_label.config(text=f"Total: {total} | Puntos totales: {puntos_totales}")
            
            for cliente in clientes:
                estado = "✅ Activo" if cliente.get('activo', 1) == 1 else "❌ Inactivo"
                self.tree.insert('', 'end', values=(
                    cliente['id'],
                    cliente['nombre'],
                    cliente.get('documento', 'N/A'),
                    cliente.get('telefono', 'N/A'),
                    cliente.get('email', 'N/A'),
                    cliente.get('puntos', 0),
                    estado
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar: {e}")
    
    def on_seleccionar(self, event):
        selected = self.tree.selection()
        if selected:
            self.cliente_seleccionado = self.tree.item(selected[0])['values']
            print(f"Cliente seleccionado: {self.cliente_seleccionado}")  # Debug
    
    def guardar_cliente(self):
        nombre = self.entries['nombre'].get().strip()
        documento = self.entries['documento'].get().strip()
        telefono = self.entries['telefono'].get().strip()
        email = self.entries['email'].get().strip()
        direccion = self.entries['direccion'].get().strip()
        puntos = self.entries['puntos'].get().strip()
        
        if not nombre:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return
        
        try:
            db.execute_query("""
                INSERT INTO clientes (nombre, documento, telefono, email, direccion, puntos, activo)
                VALUES (%s, %s, %s, %s, %s, %s, 1)
            """, (nombre, documento, telefono, email, direccion, int(puntos) if puntos else 0))
            
            messagebox.showinfo("Éxito", "Cliente registrado")
            self.limpiar_formulario()
            self.cargar_clientes()
        except Exception as e:
            if "Duplicate" in str(e):
                messagebox.showerror("Error", "Documento ya existe")
            else:
                messagebox.showerror("Error", str(e))
    
    def limpiar_formulario(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.entries['puntos'].insert(0, "0")
        self.entries['nombre'].focus()
    
    def editar_cliente(self):
        """Editar cliente seleccionado - Versión corregida"""
        if not self.cliente_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un cliente de la lista")
            return
        
        # Crear ventana de edición
        ventana = tk.Toplevel(self)
        ventana.title("Editar Cliente")
        ventana.geometry("500x500")
        ventana.resizable(False, False)
        ventana.transient(self)
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (500 // 2)
        y = (ventana.winfo_screenheight() // 2) - (500 // 2)
        ventana.geometry(f'500x500+{x}+{y}')
        
        # Frame principal
        main_frame = tk.Frame(ventana, bg='white')
        main_frame.pack(fill='both', expand=True)
        
        # Título
        title_frame = tk.Frame(main_frame, bg='#f39c12', height=50)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="✏️ EDITAR CLIENTE", 
                font=("Arial", 14, "bold"), bg='#f39c12', fg='white').pack(pady=12)
        
        # Frame de contenido
        content_frame = tk.Frame(main_frame, padx=20, pady=20, bg='white')
        content_frame.pack(fill='both', expand=True)
        
        # Mostrar información actual
        valores = self.cliente_seleccionado
        info_frame = tk.LabelFrame(content_frame, text="Información actual", 
                                   font=("Arial", 10, "bold"), bg='white', fg='#3498db')
        info_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(info_frame, text=f"ID: {valores[0]}", font=("Arial", 10), 
                bg='white').pack(anchor='w', padx=10, pady=3)
        tk.Label(info_frame, text=f"Puntos actuales: {valores[5]}", font=("Arial", 10), 
                bg='white', fg='#27ae60').pack(anchor='w', padx=10, pady=3)
        
        # Campos a editar
        edit_frame = tk.LabelFrame(content_frame, text="Editar datos", 
                                   font=("Arial", 10, "bold"), bg='white', fg='#27ae60')
        edit_frame.pack(fill='both', expand=True)
        
        # Nombre
        tk.Label(edit_frame, text="Nombre:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        nombre_entry = tk.Entry(edit_frame, width=35, font=("Arial", 10))
        nombre_entry.insert(0, valores[1] if valores[1] != 'N/A' else '')
        nombre_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Documento
        tk.Label(edit_frame, text="Documento:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        documento_entry = tk.Entry(edit_frame, width=35, font=("Arial", 10))
        documento_entry.insert(0, valores[2] if valores[2] != 'N/A' else '')
        documento_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Teléfono
        tk.Label(edit_frame, text="Teléfono:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=2, column=0, sticky='e', padx=10, pady=10)
        telefono_entry = tk.Entry(edit_frame, width=35, font=("Arial", 10))
        telefono_entry.insert(0, valores[3] if valores[3] != 'N/A' else '')
        telefono_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # Email
        tk.Label(edit_frame, text="Email:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=3, column=0, sticky='e', padx=10, pady=10)
        email_entry = tk.Entry(edit_frame, width=35, font=("Arial", 10))
        email_entry.insert(0, valores[4] if valores[4] != 'N/A' else '')
        email_entry.grid(row=3, column=1, padx=10, pady=10)
        
        def guardar_cambios():
            """Guardar los cambios del cliente"""
            try:
                # Verificar si hay cambios
                nombre = nombre_entry.get().strip()
                documento = documento_entry.get().strip()
                telefono = telefono_entry.get().strip()
                email = email_entry.get().strip()
                
                if not nombre:
                    messagebox.showwarning("Advertencia", "El nombre es obligatorio")
                    return
                
                # Actualizar en la base de datos
                db.execute_query("""
                    UPDATE clientes 
                    SET nombre=%s, documento=%s, telefono=%s, email=%s
                    WHERE id=%s
                """, (nombre, documento, telefono, email, valores[0]))
                
                messagebox.showinfo("Éxito", "✅ Cliente actualizado correctamente")
                ventana.destroy()
                self.cargar_clientes()  # Recargar la lista
                self.cliente_seleccionado = None
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar: {str(e)}")
        
        # Botones
        btn_frame = tk.Frame(content_frame, bg='white')
        btn_frame.pack(pady=20)
        
        btn_guardar = tk.Button(btn_frame, text="💾 GUARDAR CAMBIOS", command=guardar_cambios,
                               bg='#27ae60', fg='white', font=("Arial", 11, "bold"),
                               padx=25, pady=8, cursor='hand2', width=20)
        btn_guardar.pack(side='left', padx=10)
        
        btn_cancelar = tk.Button(btn_frame, text="❌ CANCELAR", command=ventana.destroy,
                                bg='#e74c3c', fg='white', font=("Arial", 11, "bold"),
                                padx=25, pady=8, cursor='hand2', width=20)
        btn_cancelar.pack(side='left', padx=10)
    
    def agregar_puntos(self):
        if not self.cliente_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un cliente")
            return
        
        ventana = tk.Toplevel(self)
        ventana.title("Agregar Puntos")
        ventana.geometry("350x250")
        ventana.resizable(False, False)
        ventana.transient(self)
        ventana.grab_set()
        
        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (350 // 2)
        y = (ventana.winfo_screenheight() // 2) - (250 // 2)
        ventana.geometry(f'350x250+{x}+{y}')
        
        frame = tk.Frame(ventana, padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        tk.Label(frame, text="AGREGAR PUNTOS", font=("Arial", 14, "bold"), fg='#f39c12').pack(pady=(0, 15))
        
        tk.Label(frame, text=f"Cliente: {self.cliente_seleccionado[1]}", font=("Arial", 10, "bold")).pack()
        tk.Label(frame, text=f"Puntos actuales: {self.cliente_seleccionado[5]}", font=("Arial", 10)).pack(pady=5)
        
        tk.Label(frame, text="Puntos a agregar:", font=("Arial", 10)).pack(pady=10)
        puntos_entry = tk.Entry(frame, width=15, font=("Arial", 11), justify='center')
        puntos_entry.pack()
        
        def aplicar():
            try:
                puntos = int(puntos_entry.get())
                if puntos <= 0:
                    messagebox.showwarning("Advertencia", "Ingrese un número positivo")
                    return
                
                nuevos = self.cliente_seleccionado[5] + puntos
                db.execute_query("UPDATE clientes SET puntos = %s WHERE id = %s", (nuevos, self.cliente_seleccionado[0]))
                messagebox.showinfo("Éxito", f"✅ Agregados {puntos} puntos\nTotal: {nuevos} puntos")
                ventana.destroy()
                self.cargar_clientes()
                self.cliente_seleccionado = None
            except ValueError:
                messagebox.showerror("Error", "Ingrese un número válido")
        
        tk.Button(frame, text="Agregar Puntos", command=aplicar, 
                 bg='#27ae60', fg='white', font=("Arial", 10, "bold"),
                 padx=20, pady=5, cursor='hand2').pack(pady=20)
    
    def cambiar_estado(self):
        if not self.cliente_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un cliente")
            return
        
        estado_actual = self.cliente_seleccionado[6]
        nuevo = "desactivar" if "Activo" in estado_actual else "activar"
        
        if messagebox.askyesno("Confirmar", f"¿{nuevo} este cliente?"):
            try:
                activo = 0 if "Activo" in estado_actual else 1
                db.execute_query("UPDATE clientes SET activo = %s WHERE id = %s", (activo, self.cliente_seleccionado[0]))
                self.cargar_clientes()
                self.cliente_seleccionado = None
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def eliminar_cliente(self):
        if not self.cliente_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un cliente")
            return
        
        nombre = self.cliente_seleccionado[1]
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {nombre}?"):
            try:
                db.execute_query("DELETE FROM clientes WHERE id = %s", (self.cliente_seleccionado[0],))
                self.cargar_clientes()
                self.cliente_seleccionado = None
            except Exception as e:
                messagebox.showerror("Error", str(e))
    
    def ver_top_clientes(self):
        ventana = tk.Toplevel(self)
        ventana.title("Top Clientes")
        ventana.geometry("600x400")
        
        # Centrar
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (600 // 2)
        y = (ventana.winfo_screenheight() // 2) - (400 // 2)
        ventana.geometry(f'600x400+{x}+{y}')
        
        tree = ttk.Treeview(ventana, columns=("Nombre", "Documento", "Puntos"), show='headings', height=15)
        tree.heading("Nombre", text="Nombre")
        tree.heading("Documento", text="Documento")
        tree.heading("Puntos", text="Puntos")
        tree.column("Nombre", width=280)
        tree.column("Documento", width=150)
        tree.column("Puntos", width=100)
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        try:
            clientes = db.execute_query("SELECT nombre, documento, puntos FROM clientes WHERE activo = 1 ORDER BY puntos DESC LIMIT 20", fetch=True)
            for c in clientes:
                tree.insert('', 'end', values=(c['nombre'], c['documento'], c['puntos']))
        except Exception as e:
            messagebox.showerror("Error", str(e))