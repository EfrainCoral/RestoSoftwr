import tkinter as tk
from tkinter import ttk, messagebox
from config_db import db

class MenuFrame(tk.Frame):
    def __init__(self, parent, readonly=False):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.readonly = readonly
        
        # Título
        header_frame = tk.Frame(self, bg='#3498db', height=50)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="🍽️ GESTIÓN DEL MENÚ", 
                font=("Arial", 16, "bold"), bg='#3498db', fg='white').pack(pady=10)
        
        # Notebook para pestañas
        notebook = ttk.Notebook(self)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña de Platos
        self.platos_frame = tk.Frame(notebook)
        notebook.add(self.platos_frame, text="🍽️ Platos del Menú")
        self.setup_platos_tab()
        
        # Pestaña de Recetas
        self.recetas_frame = tk.Frame(notebook)
        notebook.add(self.recetas_frame, text="📋 Recetas")
        self.setup_recetas_tab()
        
        # Cargar datos
        self.cargar_platos()
        self.cargar_recetas()
    
    def setup_platos_tab(self):
        # Formulario de registro
        form_frame = tk.LabelFrame(self.platos_frame, text="Registrar Plato", 
                                   font=("Arial", 10, "bold"), padx=10, pady=10)
        form_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.nombre_plato = tk.Entry(form_frame, width=30)
        self.nombre_plato.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Descripción:").grid(row=0, column=2, sticky='e', padx=5, pady=5)
        self.descripcion_plato = tk.Entry(form_frame, width=40)
        self.descripcion_plato.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Precio:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.precio_plato = tk.Entry(form_frame, width=15)
        self.precio_plato.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Categoría:").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        self.categoria_combo = ttk.Combobox(form_frame, values=["Entrada", "Principal", "Postre", "Bebida", "Desayuno"], width=20)
        self.categoria_combo.grid(row=1, column=3, padx=5, pady=5)
        
        if not self.readonly:
            btn_frame = tk.Frame(form_frame)
            btn_frame.grid(row=2, column=0, columnspan=4, pady=10)
            tk.Button(btn_frame, text="💾 Guardar Plato", command=self.guardar_plato,
                     bg='#27ae60', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
            tk.Button(btn_frame, text="🗑️ Limpiar", command=self.limpiar_campos_plato,
                     bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        # Lista de platos
        list_frame = tk.LabelFrame(self.platos_frame, text="Lista de Platos", 
                                   font=("Arial", 10, "bold"), padx=10, pady=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ("ID", "Nombre", "Descripción", "Precio", "Categoría", "Disponible")
        self.tree_platos = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        col_widths = [50, 150, 200, 80, 100, 80]
        for col, width in zip(columns, col_widths):
            self.tree_platos.heading(col, text=col)
            self.tree_platos.column(col, width=width)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree_platos.yview)
        self.tree_platos.configure(yscrollcommand=scrollbar.set)
        self.tree_platos.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        if not self.readonly:
            action_frame = tk.Frame(list_frame)
            action_frame.pack(fill='x', pady=10)
            tk.Button(action_frame, text="🔄 Cambiar Disponibilidad", command=self.cambiar_disponibilidad,
                     bg='#f39c12', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
            tk.Button(action_frame, text="🗑️ Eliminar Plato", command=self.eliminar_plato,
                     bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
    
    def setup_recetas_tab(self):
        # Selección de plato
        select_frame = tk.Frame(self.recetas_frame)
        select_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(select_frame, text="Seleccionar Plato:", font=("Arial", 10, "bold")).pack(side='left', padx=5)
        self.plato_receta_combo = ttk.Combobox(select_frame, width=40, state='readonly')
        self.plato_receta_combo.pack(side='left', padx=5)
        self.plato_receta_combo.bind('<<ComboboxSelected>>', self.cargar_recetas)
        
        # Panel de receta actual
        receta_frame = tk.LabelFrame(self.recetas_frame, text="Receta del Plato", 
                                     font=("Arial", 10, "bold"), padx=10, pady=10)
        receta_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns_receta = ("ID", "Producto", "Cantidad", "Unidad")
        self.tree_receta = ttk.Treeview(receta_frame, columns=columns_receta, show='headings', height=15)
        self.tree_receta.heading("ID", text="ID")
        self.tree_receta.heading("Producto", text="Producto")
        self.tree_receta.heading("Cantidad", text="Cantidad")
        self.tree_receta.heading("Unidad", text="Unidad")
        
        self.tree_receta.column("ID", width=50)
        self.tree_receta.column("Producto", width=250)
        self.tree_receta.column("Cantidad", width=100)
        self.tree_receta.column("Unidad", width=100)
        
        scroll2 = ttk.Scrollbar(receta_frame, orient=tk.VERTICAL, command=self.tree_receta.yview)
        self.tree_receta.configure(yscrollcommand=scroll2.set)
        self.tree_receta.pack(side='left', fill='both', expand=True)
        scroll2.pack(side='right', fill='y')
        
        # Mensaje informativo
        info_label = tk.Label(self.recetas_frame, 
                             text="ℹ️ Las recetas se gestionan directamente desde la base de datos.\n"
                                  "Para agregar o modificar recetas, use la tabla 'receta' en la base de datos.",
                             font=("Arial", 9), fg='#7f8c8d', justify='left')
        info_label.pack(pady=10)
    
    def cargar_platos(self):
        for row in self.tree_platos.get_children():
            self.tree_platos.delete(row)
        
        try:
            platos = db.execute_query("SELECT * FROM platos ORDER BY nombre", fetch=True)
            for p in platos:
                disponible = "Sí" if p['disponible'] else "No"
                self.tree_platos.insert('', 'end', values=(
                    p['id'], p['nombre'], 
                    (p['descripcion'][:50] + '...') if p['descripcion'] and len(p['descripcion']) > 50 else p['descripcion'],
                    f"${p['precio']:,.0f}", p['categoria'] or '', disponible
                ))
            
            # Actualizar combo de recetas
            valores = [f"{p['id']} - {p['nombre']}" for p in platos]
            self.plato_receta_combo['values'] = valores
            if valores:
                self.plato_receta_combo.set(valores[0])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar platos: {e}")
    
    def cargar_recetas(self, event=None):
        for row in self.tree_receta.get_children():
            self.tree_receta.delete(row)
        
        seleccion = self.plato_receta_combo.get()
        if not seleccion:
            return
        
        id_plato = seleccion.split(' - ')[0]
        
        try:
            query = """
                SELECT p.id, p.nombre, r.cantidad, p.unidad
                FROM receta r
                JOIN productos p ON r.id_producto = p.id
                WHERE r.id_plato = %s
            """
            recetas = db.execute_query(query, (id_plato,), fetch=True)
            for r in recetas:
                self.tree_receta.insert('', 'end', values=(r['id'], r['nombre'], r['cantidad'], r['unidad']))
            
            if not recetas:
                self.tree_receta.insert('', 'end', values=("", "No hay receta configurada", "", ""))
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def guardar_plato(self):
        nombre = self.nombre_plato.get().strip()
        descripcion = self.descripcion_plato.get().strip()
        precio = self.precio_plato.get().strip()
        categoria = self.categoria_combo.get()
        
        if not nombre or not precio:
            messagebox.showwarning("Advertencia", "Nombre y precio son obligatorios")
            return
        
        try:
            db.execute_query("INSERT INTO platos (nombre, descripcion, precio, categoria) VALUES (%s, %s, %s, %s)",
                           (nombre, descripcion, float(precio), categoria))
            messagebox.showinfo("Éxito", "Plato guardado correctamente")
            self.limpiar_campos_plato()
            self.cargar_platos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
    
    def limpiar_campos_plato(self):
        self.nombre_plato.delete(0, tk.END)
        self.descripcion_plato.delete(0, tk.END)
        self.precio_plato.delete(0, tk.END)
        self.categoria_combo.set('')
        self.nombre_plato.focus()
    
    def cambiar_disponibilidad(self):
        selected = self.tree_platos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un plato")
            return
        
        valores = self.tree_platos.item(selected[0])['values']
        nuevo_estado = valores[5] == "No"
        
        try:
            db.execute_query("UPDATE platos SET disponible = %s WHERE id = %s", (nuevo_estado, valores[0]))
            self.cargar_platos()
            messagebox.showinfo("Éxito", f"Plato {'habilitado' if nuevo_estado else 'deshabilitado'}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def eliminar_plato(self):
        selected = self.tree_platos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un plato")
            return
        
        if messagebox.askyesno("Confirmar", "¿Eliminar este plato? Se eliminarán sus recetas"):
            valores = self.tree_platos.item(selected[0])['values']
            try:
                db.execute_query("DELETE FROM platos WHERE id = %s", (valores[0],))
                self.cargar_platos()
                messagebox.showinfo("Éxito", "Plato eliminado")
            except Exception as e:
                messagebox.showerror("Error", str(e))