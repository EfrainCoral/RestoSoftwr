import tkinter as tk
from tkinter import ttk, messagebox
from config_db import db

class ProductosFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        
        # Título
        title_frame = tk.Frame(self, bg='#3498db', height=50)
        title_frame.pack(fill='x')
        tk.Label(title_frame, text="Gestión de Productos (Inventario)", 
                font=("Arial", 16, "bold"), bg='#3498db', fg='white').pack(pady=10)
        
        # Frame de formulario
        form_frame = tk.LabelFrame(self, text="Registrar Producto", 
                                   font=("Arial", 10, "bold"), padx=10, pady=10)
        form_frame.pack(fill='x', padx=10, pady=10)
        
        # Campos
        tk.Label(form_frame, text="Nombre:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.nombre_entry = tk.Entry(form_frame, width=30)
        self.nombre_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Stock Inicial:").grid(row=0, column=2, sticky='e', padx=5, pady=5)
        self.stock_entry = tk.Entry(form_frame, width=10)
        self.stock_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Stock Mínimo:").grid(row=0, column=4, sticky='e', padx=5, pady=5)
        self.stock_min_entry = tk.Entry(form_frame, width=10)
        self.stock_min_entry.insert(0, "5")
        self.stock_min_entry.grid(row=0, column=5, padx=5, pady=5)
        
        tk.Label(form_frame, text="Unidad:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.unidad_combo = ttk.Combobox(form_frame, values=["kg", "g", "litros", "ml", "unidades", "paquetes"], width=15)
        self.unidad_combo.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Precio Compra:").grid(row=1, column=2, sticky='e', padx=5, pady=5)
        self.precio_entry = tk.Entry(form_frame, width=15)
        self.precio_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Proveedor:").grid(row=1, column=4, sticky='e', padx=5, pady=5)
        self.proveedor_combo = ttk.Combobox(form_frame, width=25)
        self.proveedor_combo.grid(row=1, column=5, padx=5, pady=5)
        
        # Botones
        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=6, pady=10)
        
        tk.Button(btn_frame, text="Guardar Producto", command=self.guardar_producto,
                 bg='#27ae60', fg='white', padx=20).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Limpiar", command=self.limpiar_campos,
                 bg='#e74c3c', fg='white', padx=20).pack(side='left', padx=5)
        
        # Frame de lista
        list_frame = tk.LabelFrame(self, text="Inventario de Productos", 
                                   font=("Arial", 10, "bold"), padx=10, pady=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Treeview
        columns = ("ID", "Nombre", "Stock", "Stock Mínimo", "Unidad", "Precio", "Proveedor")
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Botones de acción
        action_frame = tk.Frame(list_frame)
        action_frame.pack(fill='x', pady=10)
        
        tk.Button(action_frame, text="Actualizar Stock", command=self.actualizar_stock,
                 bg='#3498db', fg='white', padx=20).pack(side='left', padx=5)
        tk.Button(action_frame, text="Eliminar", command=self.eliminar_producto,
                 bg='#e74c3c', fg='white', padx=20).pack(side='left', padx=5)
        tk.Button(action_frame, text="Ver Bajo Stock", command=self.ver_bajo_stock,
                 bg='#f39c12', fg='white', padx=20).pack(side='left', padx=5)
        
        # Cargar datos
        self.cargar_proveedores()
        self.cargar_productos()
    
    def cargar_proveedores(self):
        try:
            query = "SELECT id, nombre FROM proveedores ORDER BY nombre"
            proveedores = db.execute_query(query, fetch=True)
            self.proveedores_list = proveedores
            self.proveedor_combo['values'] = [f"{p['nombre']}" for p in proveedores]
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar proveedores: {str(e)}")
    
    def cargar_productos(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        try:
            query = """
                SELECT p.id, p.nombre, p.stock, p.stock_minimo, p.unidad, p.precio_compra, pr.nombre
                FROM productos p
                LEFT JOIN proveedores pr ON p.id_proveedor = pr.id
                ORDER BY p.nombre
            """
            productos = db.execute_query(query, fetch=True)
            
            for prod in productos:
                tag = 'bajo_stock' if prod['stock'] <= prod['stock_minimo'] else ''
                self.tree.insert('', 'end', values=(
                    prod['id'],
                    prod['nombre'],
                    prod['stock'],
                    prod['stock_minimo'],
                    prod['unidad'],
                    f"${prod['precio_compra']:,.0f}" if prod['precio_compra'] else '',
                    prod[6] or 'Sin proveedor'
                ), tags=(tag,))
            
            self.tree.tag_configure('bajo_stock', background='#ffe6e6')
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar productos: {str(e)}")
    
    def guardar_producto(self):
        nombre = self.nombre_entry.get().strip()
        stock = self.stock_entry.get().strip()
        stock_min = self.stock_min_entry.get().strip()
        unidad = self.unidad_combo.get()
        precio = self.precio_entry.get().strip()
        proveedor_nombre = self.proveedor_combo.get()
        
        if not nombre or not stock or not unidad:
            messagebox.showwarning("Advertencia", "Nombre, stock y unidad son obligatorios")
            return
        
        id_proveedor = None
        if proveedor_nombre:
            for prov in self.proveedores_list:
                if prov['nombre'] == proveedor_nombre:
                    id_proveedor = prov['id']
                    break
        
        try:
            query = """
                INSERT INTO productos (nombre, stock, stock_minimo, unidad, precio_compra, id_proveedor)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            db.execute_query(query, (nombre, int(stock), int(stock_min), unidad, 
                                    float(precio) if precio else None, id_proveedor))
            messagebox.showinfo("Éxito", "Producto guardado correctamente")
            self.limpiar_campos()
            self.cargar_productos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
    
    def limpiar_campos(self):
        self.nombre_entry.delete(0, tk.END)
        self.stock_entry.delete(0, tk.END)
        self.stock_min_entry.delete(0, tk.END)
        self.stock_min_entry.insert(0, "5")
        self.unidad_combo.set('')
        self.precio_entry.delete(0, tk.END)
        self.proveedor_combo.set('')
        self.nombre_entry.focus()
    
    def actualizar_stock(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un producto")
            return
        
        valores = self.tree.item(selected[0])['values']
        
        update_window = tk.Toplevel(self)
        update_window.title("Actualizar Stock")
        update_window.geometry("300x200")
        update_window.resizable(False, False)
        
        tk.Label(update_window, text=f"Producto: {valores[1]}", font=("Arial", 10, "bold")).pack(pady=10)
        tk.Label(update_window, text=f"Stock actual: {valores[2]}").pack()
        
        tk.Label(update_window, text="Cantidad a agregar:").pack(pady=5)
        cantidad_entry = tk.Entry(update_window, width=15)
        cantidad_entry.pack()
        
        def aplicar_cambio():
            try:
                cantidad = int(cantidad_entry.get())
                if cantidad <= 0:
                    messagebox.showwarning("Advertencia", "La cantidad debe ser positiva")
                    return
                
                nuevo_stock = valores[2] + cantidad
                query = "UPDATE productos SET stock = %s WHERE id = %s"
                db.execute_query(query, (nuevo_stock, valores[0]))
                messagebox.showinfo("Éxito", f"Stock actualizado a {nuevo_stock}")
                update_window.destroy()
                self.cargar_productos()
            except ValueError:
                messagebox.showerror("Error", "Ingrese un número válido")
        
        tk.Button(update_window, text="Actualizar", command=aplicar_cambio,
                 bg='#27ae60', fg='white', padx=20).pack(pady=20)
    
    def eliminar_producto(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un producto")
            return
        
        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este producto?"):
            valores = self.tree.item(selected[0])['values']
            try:
                query = "DELETE FROM productos WHERE id = %s"
                db.execute_query(query, (valores[0],))
                messagebox.showinfo("Éxito", "Producto eliminado")
                self.cargar_productos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")
    
    def ver_bajo_stock(self):
        bajo_stock_window = tk.Toplevel(self)
        bajo_stock_window.title("Productos con Bajo Stock")
        bajo_stock_window.geometry("600x400")
        
        tree = ttk.Treeview(bajo_stock_window, columns=("Nombre", "Stock", "Mínimo", "Unidad"), show='headings')
        for col in ("Nombre", "Stock", "Mínimo", "Unidad"):
            tree.heading(col, text=col)
            tree.column(col, width=120)
        tree.pack(fill='both', expand=True, padx=10, pady=10)
        
        try:
            query = "SELECT nombre, stock, stock_minimo, unidad FROM productos WHERE stock <= stock_minimo"
            productos = db.execute_query(query, fetch=True)
            
            for prod in productos:
                tree.insert('', 'end', values=(prod['nombre'], prod['stock'], prod['stock_minimo'], prod['unidad']))
            
            if not productos:
                tk.Label(bajo_stock_window, text="No hay productos con bajo stock", 
                        font=("Arial", 12)).pack(pady=50)
        except Exception as e:
            messagebox.showerror("Error", str(e))