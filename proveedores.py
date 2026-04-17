import tkinter as tk
from tkinter import ttk, messagebox
from config_db import db

class ProveedoresFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.proveedor_seleccionado = None
        
        # Título
        header_frame = tk.Frame(self, bg='#3498db', height=50)
        header_frame.pack(fill='x')
        tk.Label(header_frame, text="🏢 GESTIÓN DE PROVEEDORES", 
                font=("Arial", 16, "bold"), bg='#3498db', fg='white').pack(pady=10)
        
        # Frame de formulario
        form_frame = tk.LabelFrame(self, text="Registrar Proveedor", font=("Arial", 10, "bold"), padx=15, pady=15)
        form_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.nombre_entry = tk.Entry(form_frame, width=30)
        self.nombre_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Teléfono:").grid(row=0, column=2, sticky='e', padx=5, pady=5)
        self.telefono_entry = tk.Entry(form_frame, width=20)
        self.telefono_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Email:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.email_entry = tk.Entry(form_frame, width=30)
        self.email_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Dirección:").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        self.direccion_entry = tk.Entry(form_frame, width=30)
        self.direccion_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Contacto:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.contacto_entry = tk.Entry(form_frame, width=30)
        self.contacto_entry.grid(row=2, column=1, padx=5, pady=5)
        
        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)
        
        tk.Button(btn_frame, text="💾 Guardar Proveedor", command=self.guardar_proveedor,
                 bg='#27ae60', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ Limpiar", command=self.limpiar_campos,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        # Frame de lista
        list_frame = tk.LabelFrame(self, text="Lista de Proveedores", font=("Arial", 10, "bold"), padx=10, pady=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ("ID", "Nombre", "Teléfono", "Email", "Dirección", "Contacto")
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        col_widths = [50, 180, 100, 150, 180, 120]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        self.tree.bind('<<TreeviewSelect>>', self.on_seleccionar)
        
        # Botones de acción
        action_frame = tk.Frame(list_frame)
        action_frame.pack(fill='x', pady=10)
        
        tk.Button(action_frame, text="✏️ Editar", command=self.editar_proveedor,
                 bg='#f39c12', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(action_frame, text="🗑️ Eliminar", command=self.eliminar_proveedor,
                 bg='#e74c3c', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        tk.Button(action_frame, text="🔄 Actualizar", command=self.cargar_proveedores,
                 bg='#3498db', fg='white', padx=20, cursor='hand2').pack(side='left', padx=5)
        
        # Estadísticas
        stats_frame = tk.Frame(list_frame, bg='#ecf0f1', height=35)
        stats_frame.pack(fill='x', side='bottom')
        self.stats_label = tk.Label(stats_frame, text="Total proveedores: 0", 
                                   font=("Arial", 9), bg='#ecf0f1')
        self.stats_label.pack(pady=5)
        
        self.cargar_proveedores()
    
    def cargar_proveedores(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        try:
            proveedores = db.execute_query("SELECT * FROM proveedores ORDER BY nombre", fetch=True)
            
            total = len(proveedores)
            self.stats_label.config(text=f"Total proveedores: {total}")
            
            for prov in proveedores:
                self.tree.insert('', 'end', values=(
                    prov['id'],
                    prov['nombre'],
                    prov.get('telefono', ''),
                    prov.get('email', ''),
                    prov.get('direccion', ''),
                    prov.get('contacto_nombre', '')
                ))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar: {e}")
    
    def on_seleccionar(self, event):
        selected = self.tree.selection()
        if selected:
            self.proveedor_seleccionado = self.tree.item(selected[0])['values']
            print(f"Proveedor seleccionado: {self.proveedor_seleccionado}")  # Debug
    
    def guardar_proveedor(self):
        nombre = self.nombre_entry.get().strip()
        telefono = self.telefono_entry.get().strip()
        email = self.email_entry.get().strip()
        direccion = self.direccion_entry.get().strip()
        contacto = self.contacto_entry.get().strip()
        
        if not nombre:
            messagebox.showwarning("Advertencia", "El nombre es obligatorio")
            return
        
        try:
            db.execute_query("""
                INSERT INTO proveedores (nombre, telefono, email, direccion, contacto_nombre)
                VALUES (%s, %s, %s, %s, %s)
            """, (nombre, telefono, email, direccion, contacto))
            
            messagebox.showinfo("Éxito", "Proveedor guardado")
            self.limpiar_campos()
            self.cargar_proveedores()
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def limpiar_campos(self):
        self.nombre_entry.delete(0, tk.END)
        self.telefono_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.direccion_entry.delete(0, tk.END)
        self.contacto_entry.delete(0, tk.END)
        self.nombre_entry.focus()
    
    def editar_proveedor(self):
        """Editar proveedor seleccionado - Versión corregida"""
        if not self.proveedor_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un proveedor de la lista")
            return
        
        # Crear ventana de edición
        ventana = tk.Toplevel(self)
        ventana.title("Editar Proveedor")
        ventana.geometry("550x480")
        ventana.resizable(False, False)
        ventana.transient(self)
        ventana.grab_set()
        
        # Centrar ventana
        ventana.update_idletasks()
        x = (ventana.winfo_screenwidth() // 2) - (550 // 2)
        y = (ventana.winfo_screenheight() // 2) - (480 // 2)
        ventana.geometry(f'550x480+{x}+{y}')
        
        # Frame principal
        main_frame = tk.Frame(ventana, bg='white')
        main_frame.pack(fill='both', expand=True)
        
        # Título
        title_frame = tk.Frame(main_frame, bg='#f39c12', height=50)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="✏️ EDITAR PROVEEDOR", 
                font=("Arial", 14, "bold"), bg='#f39c12', fg='white').pack(pady=12)
        
        # Frame de contenido
        content_frame = tk.Frame(main_frame, padx=20, pady=20, bg='white')
        content_frame.pack(fill='both', expand=True)
        
        # Mostrar información actual
        valores = self.proveedor_seleccionado
        info_frame = tk.LabelFrame(content_frame, text="Información actual", 
                                   font=("Arial", 10, "bold"), bg='white', fg='#3498db')
        info_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(info_frame, text=f"ID: {valores[0]}", font=("Arial", 10), 
                bg='white').pack(anchor='w', padx=10, pady=3)
        tk.Label(info_frame, text=f"Nombre: {valores[1]}", font=("Arial", 10), 
                bg='white').pack(anchor='w', padx=10, pady=3)
        
        # Campos a editar
        edit_frame = tk.LabelFrame(content_frame, text="Editar datos", 
                                   font=("Arial", 10, "bold"), bg='white', fg='#27ae60')
        edit_frame.pack(fill='both', expand=True)
        
        # Nombre
        tk.Label(edit_frame, text="Nombre:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        nombre_entry = tk.Entry(edit_frame, width=38, font=("Arial", 10))
        nombre_entry.insert(0, valores[1])
        nombre_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Teléfono
        tk.Label(edit_frame, text="Teléfono:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        telefono_entry = tk.Entry(edit_frame, width=38, font=("Arial", 10))
        telefono_entry.insert(0, valores[2] if valores[2] else '')
        telefono_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Email
        tk.Label(edit_frame, text="Email:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=2, column=0, sticky='e', padx=10, pady=10)
        email_entry = tk.Entry(edit_frame, width=38, font=("Arial", 10))
        email_entry.insert(0, valores[3] if valores[3] else '')
        email_entry.grid(row=2, column=1, padx=10, pady=10)
        
        # Dirección
        tk.Label(edit_frame, text="Dirección:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=3, column=0, sticky='e', padx=10, pady=10)
        direccion_entry = tk.Entry(edit_frame, width=38, font=("Arial", 10))
        direccion_entry.insert(0, valores[4] if valores[4] else '')
        direccion_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Contacto
        tk.Label(edit_frame, text="Contacto:", font=("Arial", 10, "bold"), 
                bg='white').grid(row=4, column=0, sticky='e', padx=10, pady=10)
        contacto_entry = tk.Entry(edit_frame, width=38, font=("Arial", 10))
        contacto_entry.insert(0, valores[5] if valores[5] else '')
        contacto_entry.grid(row=4, column=1, padx=10, pady=10)
        
        def guardar_cambios():
            """Guardar los cambios del proveedor"""
            try:
                nombre = nombre_entry.get().strip()
                if not nombre:
                    messagebox.showwarning("Advertencia", "El nombre es obligatorio")
                    return
                
                # Actualizar en la base de datos
                db.execute_query("""
                    UPDATE proveedores 
                    SET nombre=%s, telefono=%s, email=%s, direccion=%s, contacto_nombre=%s
                    WHERE id=%s
                """, (nombre, telefono_entry.get().strip(), email_entry.get().strip(),
                     direccion_entry.get().strip(), contacto_entry.get().strip(), valores[0]))
                
                messagebox.showinfo("Éxito", "✅ Proveedor actualizado correctamente")
                ventana.destroy()
                self.cargar_proveedores()  # Recargar la lista
                self.proveedor_seleccionado = None
                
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
    
    def eliminar_proveedor(self):
        if not self.proveedor_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione un proveedor")
            return
        
        nombre = self.proveedor_seleccionado[1]
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {nombre}?"):
            try:
                db.execute_query("DELETE FROM proveedores WHERE id = %s", (self.proveedor_seleccionado[0],))
                self.cargar_proveedores()
                self.proveedor_seleccionado = None
            except Exception as e:
                messagebox.showerror("Error", str(e))