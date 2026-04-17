import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from config_db import db
from utils import generar_factura, validar_stock_productos, descontar_stock

class VentasFrame(tk.Frame):
    def __init__(self, parent, user_id, username):
        super().__init__(parent)
        self.pack(fill='both', expand=True)
        self.user_id = user_id
        self.username = username
        self.carrito = []
        
        # Título
        header_frame = tk.Frame(self, bg='#27ae60', height=50)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="💰 PUNTO DE VENTA 💰", 
                font=("Arial", 18, "bold"), bg='#27ae60', fg='white').pack(pady=10)
        
        # Panel superior - Mesa y Cliente (más compacto)
        top_frame = tk.Frame(self, bg='#ecf0f1', relief='raised', bd=2, height=60)
        top_frame.pack(fill='x', padx=10, pady=5)
        top_frame.pack_propagate(False)
        
        mesa_frame = tk.Frame(top_frame, bg='#ecf0f1')
        mesa_frame.pack(side='left', padx=15, pady=8)
        tk.Label(mesa_frame, text="🪑 Mesa:", font=("Arial", 10, "bold"), bg='#ecf0f1').pack(side='left', padx=5)
        self.mesa_combo = ttk.Combobox(mesa_frame, width=12, state='readonly')
        self.mesa_combo.pack(side='left', padx=5)
        
        cliente_frame = tk.Frame(top_frame, bg='#ecf0f1')
        cliente_frame.pack(side='left', padx=15, pady=8)
        tk.Label(cliente_frame, text="👤 Cliente:", font=("Arial", 10, "bold"), bg='#ecf0f1').pack(side='left', padx=5)
        self.cliente_combo = ttk.Combobox(cliente_frame, width=20, state='readonly')
        self.cliente_combo.pack(side='left', padx=5)
        tk.Button(cliente_frame, text="➕", command=self.abrir_registro_cliente,
                 bg='#3498db', fg='white', cursor='hand2', width=3).pack(side='left', padx=5)
        
        vendedor_frame = tk.Frame(top_frame, bg='#ecf0f1')
        vendedor_frame.pack(side='right', padx=15, pady=8)
        tk.Label(vendedor_frame, text=f"👨‍💼 {self.username}", font=("Arial", 9, "bold"), bg='#ecf0f1', fg='#27ae60').pack()
        
        # Panel principal dividido
        paned = tk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill='both', expand=True, padx=10, pady=5)
        
        # ========== PANEL IZQUIERDO - PRODUCTOS ==========
        left_panel = tk.LabelFrame(paned, text="📋 PRODUCTOS", font=("Arial", 11, "bold"), fg='#3498db')
        paned.add(left_panel, width=420)
        
        # Filtro
        filter_frame = tk.Frame(left_panel)
        filter_frame.pack(fill='x', padx=8, pady=5)
        tk.Label(filter_frame, text="Filtrar:", font=("Arial", 9)).pack(side='left')
        self.filtro_var = tk.StringVar(value="Todos")
        filtro_combo = ttk.Combobox(filter_frame, textvariable=self.filtro_var, 
                                   values=["Todos", "Entrada", "Principal", "Postre", "Bebida", "Desayuno"],
                                   width=12, state='readonly')
        filtro_combo.pack(side='left', padx=5)
        filtro_combo.bind('<<ComboboxSelected>>', self.filtrar_platos)
        
        # Treeview productos con altura reducida
        prod_frame = tk.Frame(left_panel)
        prod_frame.pack(fill='both', expand=True, padx=8, pady=5)
        
        scroll_y = ttk.Scrollbar(prod_frame)
        scroll_y.pack(side='right', fill='y')
        
        self.platos_tree = ttk.Treeview(prod_frame, columns=("ID", "Producto", "Precio"), 
                                        show='headings', height=10,  # Altura reducida de 12 a 10
                                        yscrollcommand=scroll_y.set)
        self.platos_tree.heading("ID", text="ID")
        self.platos_tree.heading("Producto", text="Producto")
        self.platos_tree.heading("Precio", text="Precio")
        self.platos_tree.column("ID", width=40, anchor='center')
        self.platos_tree.column("Producto", width=220)
        self.platos_tree.column("Precio", width=80, anchor='center')
        self.platos_tree.pack(side='left', fill='both', expand=True)
        scroll_y.config(command=self.platos_tree.yview)
        
        # Cantidad y botón agregar
        qty_frame = tk.Frame(left_panel)
        qty_frame.pack(fill='x', padx=8, pady=5)
        
        tk.Label(qty_frame, text="Cant:", font=("Arial", 10, "bold")).pack(side='left', padx=5)
        self.cantidad_var = tk.IntVar(value=1)
        tk.Spinbox(qty_frame, from_=1, to=20, textvariable=self.cantidad_var, 
                  width=5, font=("Arial", 10)).pack(side='left', padx=5)
        
        btn_agregar = tk.Button(qty_frame, text="➕ AGREGAR", 
                               command=self.agregar_al_carrito,
                               bg='#3498db', fg='white', font=("Arial", 9, "bold"), 
                               padx=15, pady=3, cursor='hand2')
        btn_agregar.pack(side='left', padx=10)
        
        # ========== PANEL DERECHO - CARRITO ==========
        right_panel = tk.LabelFrame(paned, text="🛒 CARRITO", font=("Arial", 11, "bold"), fg='#e67e22')
        paned.add(right_panel, width=500)
        
        # Resumen
        resumen_frame = tk.Frame(right_panel, bg='#ecf0f1', relief='sunken', bd=1)
        resumen_frame.pack(fill='x', pady=(0, 5))
        
        tk.Label(resumen_frame, text="Resumen", font=("Arial", 9, "bold"),
                bg='#ecf0f1').pack(side='left', padx=10, pady=5)
        self.total_items_label = tk.Label(resumen_frame, text="Items: 0", 
                                         font=("Arial", 9), bg='#ecf0f1')
        self.total_items_label.pack(side='left', padx=10, pady=5)
        
        # Treeview carrito con altura reducida
        carrito_frame = tk.Frame(right_panel)
        carrito_frame.pack(fill='both', expand=True)
        
        scroll_y2 = ttk.Scrollbar(carrito_frame)
        scroll_y2.pack(side='right', fill='y')
        
        columns_carrito = ("ID", "Producto", "Cant", "Precio", "Subtotal")
        self.carrito_tree = ttk.Treeview(carrito_frame, columns=columns_carrito, 
                                         show='headings', height=6,  # Altura reducida
                                         yscrollcommand=scroll_y2.set)
        self.carrito_tree.heading("ID", text="ID")
        self.carrito_tree.heading("Producto", text="Producto")
        self.carrito_tree.heading("Cant", text="Cant")
        self.carrito_tree.heading("Precio", text="Precio")
        self.carrito_tree.heading("Subtotal", text="Subtotal")
        
        self.carrito_tree.column("ID", width=40, anchor='center')
        self.carrito_tree.column("Producto", width=200)
        self.carrito_tree.column("Cant", width=50, anchor='center')
        self.carrito_tree.column("Precio", width=80, anchor='center')
        self.carrito_tree.column("Subtotal", width=90, anchor='center')
        self.carrito_tree.pack(side='left', fill='both', expand=True)
        scroll_y2.config(command=self.carrito_tree.yview)
        
        # Total
        total_frame = tk.Frame(right_panel, bg='#2c3e50', relief='raised', bd=1)
        total_frame.pack(fill='x', pady=5)
        
        tk.Label(total_frame, text="TOTAL:", font=("Arial", 14, "bold"), 
                bg='#2c3e50', fg='white').pack(side='left', padx=15, pady=8)
        self.total_label = tk.Label(total_frame, text="$0", font=("Arial", 16, "bold"), 
                                   fg='#27ae60', bg='#2c3e50')
        self.total_label.pack(side='right', padx=15, pady=8)
        
        # Botones de acción
        btn_frame = tk.Frame(right_panel)
        btn_frame.pack(fill='x', pady=5)
        
        tk.Button(btn_frame, text="🗑️ Eliminar", command=self.eliminar_del_carrito,
                 bg='#e74c3c', fg='white', font=("Arial", 9, "bold"), 
                 padx=15, pady=3, cursor='hand2').pack(side='left', padx=5, expand=True, fill='x')
        tk.Button(btn_frame, text="🧹 Vaciar", command=self.vaciar_carrito,
                 bg='#95a5a6', fg='white', font=("Arial", 9, "bold"), 
                 padx=15, pady=3, cursor='hand2').pack(side='left', padx=5, expand=True, fill='x')
        
        # Método de pago
        pago_frame = tk.Frame(right_panel)
        pago_frame.pack(fill='x', pady=5)
        
        tk.Label(pago_frame, text="Método de Pago:", font=("Arial", 10, "bold")).pack(side='left', padx=5)
        self.metodo_pago_var = tk.StringVar(value="efectivo")
        metodo_combo = ttk.Combobox(pago_frame, textvariable=self.metodo_pago_var, 
                                    values=["efectivo", "tarjeta débito", "tarjeta crédito", "transferencia"], 
                                    width=16, state='readonly')
        metodo_combo.pack(side='left', padx=5)
        
        # ========== BOTÓN FINALIZAR VENTA - MÁS COMPACTO Y VISIBLE ==========
        btn_finalizar = tk.Button(right_panel, 
                                 text="✅ FINALIZAR VENTA ✅", 
                                 command=self.finalizar_venta,
                                 bg='#27ae60', 
                                 fg='white', 
                                 font=("Arial", 12, "bold"), 
                                 padx=20, 
                                 pady=8,
                                 cursor='hand2',
                                 relief='raised',
                                 bd=2)
        btn_finalizar.pack(fill='x', pady=8, padx=10)
        # ==================================================================
        
        # Cargar datos
        self.cargar_mesas()
        self.cargar_clientes()
        self.cargar_platos()
    
    def cargar_mesas(self):
        try:
            mesas = db.execute_query("SELECT id, numero_mesa FROM mesas WHERE estado = 'disponible' AND activo = 1 ORDER BY numero_mesa", fetch=True)
            valores = [str(m['numero_mesa']) for m in mesas]
            self.mesa_combo['values'] = valores
            if valores:
                self.mesa_combo.set(valores[0])
        except Exception as e:
            print(f"Error cargando mesas: {e}")
    
    def cargar_clientes(self):
        try:
            clientes = db.execute_query("SELECT id, nombre FROM clientes WHERE activo = 1 ORDER BY nombre", fetch=True)
            valores = [c['nombre'] for c in clientes]
            self.cliente_combo['values'] = valores
        except Exception as e:
            print(f"Error cargando clientes: {e}")
    
    def abrir_registro_cliente(self):
        temp_window = tk.Toplevel(self)
        temp_window.title("Registrar Cliente")
        temp_window.geometry("500x550")
        temp_window.transient(self)
        temp_window.grab_set()
        
        from clientes import ClientesFrame
        temp_frame = ClientesFrame(temp_window)
        temp_frame.pack(fill='both', expand=True)
        
        def on_destroy():
            self.cargar_clientes()
            temp_window.destroy()
        
        temp_window.protocol("WM_DELETE_WINDOW", on_destroy)
    
    def cargar_platos(self, filtro="Todos"):
        for row in self.platos_tree.get_children():
            self.platos_tree.delete(row)
        
        try:
            if filtro == "Todos":
                platos = db.execute_query("SELECT id, nombre, precio FROM platos WHERE disponible = 1 ORDER BY nombre", fetch=True)
            else:
                platos = db.execute_query("SELECT id, nombre, precio FROM platos WHERE disponible = 1 AND categoria = %s ORDER BY nombre", (filtro,), fetch=True)
            
            for p in platos:
                self.platos_tree.insert('', 'end', values=(p['id'], p['nombre'], f"${p['precio']:,.0f}"))
            
            if not platos:
                self.platos_tree.insert('', 'end', values=("", "No hay platos disponibles", ""))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar: {e}")
    
    def filtrar_platos(self, event):
        self.cargar_platos(self.filtro_var.get())
    
    def agregar_al_carrito(self):
        selected = self.platos_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un producto")
            return
        
        valores = self.platos_tree.item(selected[0])['values']
        if not valores[1] or valores[1] == "No hay platos disponibles":
            return
            
        id_plato = valores[0]
        nombre = valores[1]
        precio = float(valores[2].replace('$', '').replace(',', ''))
        cantidad = self.cantidad_var.get()
        
        stock_ok, mensaje = validar_stock_productos(id_plato, cantidad)
        if not stock_ok:
            messagebox.showerror("Stock Insuficiente", mensaje)
            return
        
        for i, item in enumerate(self.carrito):
            if item['id'] == id_plato:
                nueva_cantidad = item['cantidad'] + cantidad
                nuevo_subtotal = item['precio'] * nueva_cantidad
                self.carrito[i]['cantidad'] = nueva_cantidad
                self.carrito[i]['subtotal'] = nuevo_subtotal
                items = self.carrito_tree.get_children()
                if i < len(items):
                    self.carrito_tree.item(items[i], values=(
                        id_plato, nombre, nueva_cantidad, 
                        f"${item['precio']:,.0f}", f"${nuevo_subtotal:,.0f}"
                    ))
                self.actualizar_total()
                return
        
        subtotal = precio * cantidad
        self.carrito.append({'id': id_plato, 'nombre': nombre, 'cantidad': cantidad, 'precio': precio, 'subtotal': subtotal})
        self.carrito_tree.insert('', 'end', values=(id_plato, nombre, cantidad, f"${precio:,.0f}", f"${subtotal:,.0f}"))
        self.actualizar_total()
        self.platos_tree.selection_remove(selected)
        self.cantidad_var.set(1)
    
    def eliminar_del_carrito(self):
        selected = self.carrito_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un item")
            return
        
        index = self.carrito_tree.index(selected[0])
        del self.carrito[index]
        self.carrito_tree.delete(selected[0])
        self.actualizar_total()
    
    def vaciar_carrito(self):
        if self.carrito and messagebox.askyesno("Confirmar", "¿Vaciar carrito?"):
            self.carrito.clear()
            for row in self.carrito_tree.get_children():
                self.carrito_tree.delete(row)
            self.actualizar_total()
    
    def actualizar_total(self):
        total = sum(item['subtotal'] for item in self.carrito)
        cantidad_items = sum(item['cantidad'] for item in self.carrito)
        self.total_label.config(text=f"${total:,.0f}")
        self.total_items_label.config(text=f"Items: {cantidad_items}")
    
    def finalizar_venta(self):
        if not self.carrito:
            messagebox.showwarning("Advertencia", "Carrito vacío")
            return
        
        if not self.mesa_combo.get():
            messagebox.showwarning("Advertencia", "Seleccione una mesa")
            return
        
        total = sum(item['subtotal'] for item in self.carrito)
        mesa_numero = self.mesa_combo.get()
        cliente_nombre = self.cliente_combo.get()
        
        mesa = db.execute_query("SELECT id FROM mesas WHERE numero_mesa = %s", (mesa_numero,), fetch=True)
        id_mesa = mesa[0]['id'] if mesa else None
        
        id_cliente = None
        if cliente_nombre:
            cliente = db.execute_query("SELECT id FROM clientes WHERE nombre = %s", (cliente_nombre,), fetch=True)
            id_cliente = cliente[0]['id'] if cliente else None
        
        if not messagebox.askyesno("Confirmar Venta", 
                                   f"Confirmar venta:\n\nMesa: {mesa_numero}\nCliente: {cliente_nombre or 'Consumidor final'}\nTotal: ${total:,.0f}\nMétodo: {self.metodo_pago_var.get()}"):
            return
        
        try:
            id_venta = db.execute_query("INSERT INTO ventas (total, metodo_pago, id_usuario, id_mesa, id_cliente) VALUES (%s, %s, %s, %s, %s)",
                                       (total, self.metodo_pago_var.get(), self.user_id, id_mesa, id_cliente))
            
            for item in self.carrito:
                db.execute_query("INSERT INTO detalle_venta (id_venta, id_plato, cantidad, precio_unitario, subtotal) VALUES (%s, %s, %s, %s, %s)",
                               (id_venta, item['id'], item['cantidad'], item['precio'], item['subtotal']))
                descontar_stock(item['id'], item['cantidad'])
            
            if id_mesa:
                db.execute_query("UPDATE mesas SET estado = 'ocupada' WHERE id = %s", (id_mesa,))
            
            if id_cliente:
                puntos = int(total / 1000)
                db.execute_query("UPDATE clientes SET puntos = puntos + %s WHERE id = %s", (puntos, id_cliente))
            
            datos_venta = {'vendedor': self.username, 'metodo_pago': self.metodo_pago_var.get(), 'mesa': mesa_numero, 'cliente': cliente_nombre or 'Consumidor final'}
            items_factura = [{'plato': item['nombre'], 'cantidad': item['cantidad'], 'precio': item['precio'], 'subtotal': item['subtotal']} for item in self.carrito]
            generar_factura(id_venta, datos_venta, items_factura, total)
            
            self.vaciar_carrito()
            self.cargar_mesas()
            messagebox.showinfo("Éxito", f"✅ Venta #{id_venta}\nTotal: ${total:,.0f}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo completar: {e}")